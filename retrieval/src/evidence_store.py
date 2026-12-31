"""Resolve every citation from the JSON exchange paired with retrieval-dev."""

import argparse
import json
from pathlib import Path

from .dataset import load_dataset, validate_dataset


class EvidenceStore:
    """Index one validated exchange in memory. Publication dates are passed through."""

    def __init__(self, batch):
        validate_dataset(batch)
        self.passages = {p["passage_id"]: p for p in batch["passages"]}
        self.documents = {d["document_id"]: d for d in batch["documents"]}
        self.claims = {r["relationship_id"]: r for r in batch["relationships"]}

    @classmethod
    def from_json(cls, path):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def resolve(self, claim):
        """Preserve claim provenance and reject stale or conflicting graph references."""
        rid = claim["relationship_id"]
        expected = self.claims.get(rid)
        ids = claim.get("evidence_passage_ids")
        if (expected is None or not isinstance(ids, list)
                or not all(isinstance(pid, str) for pid in ids)
                or sorted(ids) != sorted(expected["evidence_passage_ids"])
                or dict(claim, evidence_passage_ids=expected["evidence_passage_ids"]) != expected):
            raise ValueError(f"Graph claim {rid} does not match the exchange")
        result = []
        for pid in ids:
            passage = self.passages[pid]
            doc = self.documents[passage["document_id"]]
            result.append({**claim, **passage, **doc})
        return result


def read_citations(tx, batch):
    """Check the entire graph before resolving claim properties from Neo4j."""
    from .seed_graph import verify_graph

    store = EvidenceStore(batch)
    verify_graph(tx, batch)
    rows = tx.run("MATCH (r:Relationship) RETURN properties(r) AS claim ORDER BY r.relationship_id")
    return [item for row in rows for item in store.resolve(row["claim"])]


if __name__ == "__main__":
    from .seed_graph import retrieval_session

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", default="2024-09-09")
    args = parser.parse_args()
    dataset = load_dataset(args.cutoff)
    with retrieval_session() as session:
        print(json.dumps(session.execute_read(read_citations, dataset), indent=2, ensure_ascii=False))
