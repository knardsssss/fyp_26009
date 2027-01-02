"""Assemble and validate the temporary Case A dataset offline."""

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator


RETRIEVAL_DIR = Path(__file__).resolve().parents[1]
SHARED_DIR = RETRIEVAL_DIR.parent / "shared"
ID_FIELDS = {
    "entities": "entity_id",
    "documents": "document_id",
    "passages": "passage_id",
    "relationships": "relationship_id",
}
CLAIM_FIELDS = ("subject_id", "type", "object_id", "status")


class DatasetValidationError(ValueError):
    """A dataset field violates the exchange contract."""


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise DatasetValidationError(f"{path}: {error}") from error


def _index_records(records, collection, id_field):
    index = {}
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get(id_field), str):
            raise DatasetValidationError(f"Invalid {collection}.{id_field}")
        record_id = record[id_field]
        if record_id in index:
            raise DatasetValidationError(f"{collection}.{id_field} {record_id!r} is duplicated")
        index[record_id] = record
    return index


def _validate_schema(dataset):
    # Pin the reviewed draft for this fixture until shared/ adopts v0.2.
    schema = _read_json(RETRIEVAL_DIR / "data/graph_schema_v02.json")
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    error = next(validator.iter_errors(dataset), None)
    if error is None:
        return

    path = list(error.absolute_path)
    location = error.json_path
    if path and path[0] in ID_FIELDS:
        collection = path[0]
        id_field = ID_FIELDS[collection]
        if len(path) == 1 and error.validator == "uniqueItems":
            _index_records(error.instance, collection, id_field)
        if len(path) >= 2 and isinstance(path[1], int):
            record = dataset[collection][path[1]]
            if isinstance(record, dict) and id_field in record:
                location += f" ({id_field} {record[id_field]!r})"
    if path and path[0] == "relationships" and error.validator == "oneOf":
        claim = error.instance
        raise DatasetValidationError(
            f"{location}: status {claim.get('status')!r} is invalid for type {claim.get('type')!r}"
        )
    raise DatasetValidationError(f"{location}: {error.message}")


def validate_dataset(dataset):
    """Raise DatasetValidationError for an invalid exchange object."""
    _validate_schema(dataset)
    indexes = {
        collection: _index_records(dataset[collection], collection, id_field)
        for collection, id_field in ID_FIELDS.items()
    }
    rules = _read_json(SHARED_DIR / "schema/relationship_types.json")

    for passage_id, passage in indexes["passages"].items():
        document_id = passage["document_id"]
        if document_id not in indexes["documents"]:
            raise DatasetValidationError(f"Passage {passage_id!r}.document_id {document_id!r} is unknown")

    seen_claims = {}
    for claim_id, claim in indexes["relationships"].items():
        location = f"Relationship {claim_id!r}"
        relationship_type = claim["type"]
        if relationship_type not in rules:
            raise DatasetValidationError(f"{location}.type {relationship_type!r} has no type rule")
        rule = rules[relationship_type]
        if claim["status"] not in rule["statuses"]:
            raise DatasetValidationError(
                f"{location}.status expected one of {rule['statuses']!r}, got {claim['status']!r}"
            )
        for endpoint in ("subject", "object"):
            field = f"{endpoint}_id"
            entity_id = claim[field]
            entity = indexes["entities"].get(entity_id)
            if entity is None:
                raise DatasetValidationError(f"{location}.{field} {entity_id!r} is unknown")
            expected_kind = rule[f"{endpoint}_kind"]
            if entity["kind"] != expected_kind:
                raise DatasetValidationError(
                    f"{location}.{field} {entity_id!r} expected kind {expected_kind!r}, "
                    f"got {entity['kind']!r}"
                )
        for passage_id in claim["evidence_passage_ids"]:
            if passage_id not in indexes["passages"]:
                raise DatasetValidationError(f"{location}.evidence_passage_ids contains unknown {passage_id!r}")

        key = tuple(claim[field] for field in CLAIM_FIELDS)
        if key in seen_claims:
            raise DatasetValidationError(
                f"{location}.relationship_id duplicates claim {seen_claims[key]!r} "
                "on subject_id, type, object_id and status"
            )
        seen_claims[key] = claim_id


HORIZONS = {"2024-09-08": {"D1"}, "2024-09-09": {"D1", "D2"}}


def prepare_snapshot(dataset, cutoff):
    """Prepare a fixture before loading. Never filter citations at query time."""
    if cutoff not in HORIZONS:
        raise DatasetValidationError(f"No prepared dataset for {cutoff}")
    validate_dataset(dataset)
    documents = [d for d in dataset["documents"] if d["published_on"] <= cutoff]
    ids = {d["document_id"] for d in documents}
    if ids != HORIZONS[cutoff]:
        raise DatasetValidationError(f"Wrong source coverage for {cutoff}: {ids}")
    passages = [p for p in dataset["passages"] if p["document_id"] in ids]
    available = {p["passage_id"] for p in passages}
    claims = []
    for claim in dataset["relationships"]:
        support = [pid for pid in claim["evidence_passage_ids"] if pid in available]
        if support:
            claims.append(dict(claim, evidence_passage_ids=support))
    if not claims:
        raise DatasetValidationError(f"No supported claims for {cutoff}")
    entities = dataset["entities"]
    if cutoff == "2024-09-08":
        endpoints = {r[field] for r in claims for field in ("subject_id", "object_id")}
        entities = [e for e in entities if e["entity_id"] in endpoints]
    return dict(entities=entities, relationships=claims, documents=documents, passages=passages)


def load_dataset(cutoff="2024-09-09"):
    """Read the local inputs and return the validated four-array exchange object."""
    manifest = _read_json(SHARED_DIR / "documents/manifest.json")
    if not isinstance(manifest, dict):
        raise DatasetValidationError("Document manifest must be an object")
    for field in ("documents", "passage_targets"):
        if not isinstance(manifest.get(field), list):
            raise DatasetValidationError(f"Document manifest.{field} must be an array")
    dataset = {
        "entities": _read_json(SHARED_DIR / "aliases/entity_aliases.json"),
        "documents": manifest["documents"],
        "passages": _read_json(RETRIEVAL_DIR / "data/passages.json"),
        "relationships": _read_json(RETRIEVAL_DIR / "data/claims.json"),
    }
    validate_dataset(dataset)

    targets = _index_records(manifest["passage_targets"], "passage_targets", "passage_id")
    missing = targets.keys() - {p["passage_id"] for p in dataset["passages"]}
    if missing:
        raise DatasetValidationError(f"Missing manifest passages: {sorted(missing)}")
    for passage in dataset["passages"]:
        passage_id = passage["passage_id"]
        if passage_id not in targets:
            raise DatasetValidationError(f"Passage {passage_id!r}.passage_id is missing from manifest targets")
        expected = targets[passage_id].get("document_id")
        if passage["document_id"] != expected:
            raise DatasetValidationError(
                f"Passage {passage_id!r}.document_id expected {expected!r} from the manifest, "
                f"got {passage['document_id']!r}"
            )
    return prepare_snapshot(dataset, cutoff)


def dataset_counts(dataset):
    """Return exchange counts and projected Neo4j totals for a validated batch."""
    counts = {collection: len(dataset[collection]) for collection in ID_FIELDS}
    evidence_links = sum(len(claim["evidence_passage_ids"]) for claim in dataset["relationships"])
    return {
        **counts,
        "evidence_links": evidence_links,
        "expected_nodes": counts["entities"] + counts["relationships"],
        "expected_edges": 2 * counts["relationships"],
    }


def main():
    try:
        dataset = load_dataset()
    except (DatasetValidationError, OSError) as error:
        print(f"Dataset validation failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(dataset_counts(dataset), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
