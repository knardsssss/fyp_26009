"""Offline consistency checks. Synthetic text is never source evidence."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

SHARED = Path(__file__).resolve().parents[2] / "shared"


def read(path):
    return json.loads((SHARED / path).read_text(encoding="utf-8"))


schema = read("schema/graph_schema.json")
types = read("schema/relationship_types.json")
entities = read("aliases/entity_aliases.json")
manifest = read("documents/manifest.json")
claims = read("test_cases/sample_relationships.json")
key = read("test_cases/expected_answer.json")
passages = [dict(target, text="Synthetic validation text")
            for target in manifest["passage_targets"]]
batch = dict(entities=entities, documents=manifest["documents"],
             passages=passages, relationships=claims)
validator = Draft202012Validator(schema, format_checker=FormatChecker())


class ContractTests(unittest.TestCase):
    def test_exchange(self):
        Draft202012Validator.check_schema(schema)
        validator.validate(batch)
        for records, field in [(entities, "entity_id"), (passages, "passage_id"),
                               (batch["documents"], "document_id"),
                               (claims, "relationship_id")]:
            self.assertEqual(len(records), len({r[field] for r in records}))

    def test_invalid_claims(self):
        for change in [dict(status="in_use"), dict(evidence_passage_ids=[]),
                       dict(effective_on="2024-02-31"), dict(type="MANUFACTURES")]:
            with self.subTest(change=change):
                invalid = dict(claims[1], **change)
                self.assertFalse(validator.is_valid(dict(batch, relationships=[invalid])))

    def test_aliases(self):
        lookup = {}
        for entity in entities:
            for alias in [entity["name"], *entity["aliases"]]:
                name = " ".join(alias.casefold().split())
                self.assertEqual(lookup.setdefault(name, entity["entity_id"]),
                                 entity["entity_id"])
        self.assertEqual(lookup["aws"], lookup["amazon web services"])
        self.assertEqual(len({lookup[n] for n in ("p5", "p5e", "p5en", "h100", "h200")}), 5)

    def test_relationships(self):
        kinds = {e["entity_id"]: e["kind"] for e in entities}
        self.assertEqual({r["relationship_id"] for r in claims},
                         {f"R{i}" for i in range(1, 8)})
        for r in claims:
            rule = types[r["type"]]
            self.assertIn(r["status"], rule["statuses"])
            for role in ("subject", "object"):
                self.assertEqual(kinds[r[role + "_id"]], rule[role + "_kind"])
        spec = (SHARED.parent / "docs/04-spec.md").read_text(encoding="utf-8")
        self.assertEqual(json.loads(spec.split("```json")[1].split("```")[0]), claims[1])

    def test_evidence_and_cutoffs(self):
        dates = {d["document_id"]: d["published_on"] for d in batch["documents"]}
        published = {p["passage_id"]: dates[p["document_id"]] for p in passages}
        evidence = {r["relationship_id"]: r["evidence_passage_ids"] for r in claims}
        for ids in evidence.values():
            self.assertTrue(set(ids) <= published.keys())
        cases = key["acceptance"]
        self.assertEqual([c["case_id"] for c in cases],
                         ["development", "scope", "financial", "earlier"])
        self.assertEqual(cases[0]["input"]["question"], cases[-1]["input"]["question"])
        for case in cases:
            self.assertEqual(set(case["input"]), {"question", "cutoff"})
            eligible = {rid for rid, ids in evidence.items()
                        if any(published[p] <= case["input"]["cutoff"] for p in ids)}
            self.assertLessEqual(set(case["reference_relationship_ids"]), eligible)
            self.assertEqual(eligible, {"R1", "R2"} if case["case_id"] == "earlier"
                             else set(evidence))
        diagnostic = key["diagnostic"]
        del evidence[diagnostic["remove_relationship_id"]]
        self.assertNotIn("R2", evidence)
        self.assertIn(diagnostic["preserve_passage_id"], evidence["R1"])
