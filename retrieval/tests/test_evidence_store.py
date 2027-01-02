import json
import tempfile
import unittest
from pathlib import Path

from retrieval.src.dataset import DatasetValidationError, load_dataset, prepare_snapshot
from retrieval.src.evidence_store import EvidenceStore


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.batch = load_dataset()

    def test_json_lookup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "exchange.json"
            path.write_text(json.dumps(self.batch), encoding="utf-8")
            store = EvidenceStore.from_json(path)
        rows = [row for c in self.batch["relationships"] for row in store.resolve(c)]
        self.assertEqual(len(rows), 10)
        self.assertEqual({r["passage_id"] for r in rows}, set(store.passages))
        self.assertEqual(len({r["relationship_id"] for r in rows if r["passage_id"] == "D1-p1"}), 2)
        for row in rows:
            self.assertTrue(row["text"] and row["locator"] and row["url"] and row["published_on"])

    def test_unavailable_or_incomplete_snapshot(self):
        with self.assertRaisesRegex(ValueError, "No prepared"):
            load_dataset("2024-09-07")
        with self.assertRaisesRegex(ValueError, "coverage"):
            prepare_snapshot(load_dataset("2024-09-08"), "2024-09-09")

    def test_mixed_support_is_prepared_before_lookup(self):
        claim = self.batch["relationships"][0]
        claim["evidence_passage_ids"].append("D2-launch")  # synthetic support
        early = prepare_snapshot(self.batch, "2024-09-08")
        self.assertEqual(len(early["relationships"]), 2)
        self.assertEqual([p["passage_id"] for p in early["passages"]], ["D1-p1"])
        self.assertEqual(len(EvidenceStore(early).resolve(early["relationships"][0])), 1)
        self.assertEqual(len(EvidenceStore(self.batch).resolve(claim)), 2)

    def test_rejects_invalid_documents(self):
        self.batch["documents"].clear()
        with self.assertRaisesRegex(DatasetValidationError, "document_id"):
            EvidenceStore(self.batch)

    def test_rejects_mismatched_claims(self):
        store = EvidenceStore(self.batch)
        c = next(r for r in self.batch["relationships"] if len(r["evidence_passage_ids"]) == 3)
        ids = c["evidence_passage_ids"]
        self.assertEqual(len(store.resolve(dict(c, evidence_passage_ids=ids[::-1]))), 3)
        for change in [dict(evidence_passage_ids=ids[:1]), dict(evidence_passage_ids=ids + ids),
                       dict(evidence_passage_ids=["unknown"]), dict(object_id="nvidia-h100")]:
            with self.assertRaisesRegex(ValueError, "does not match"):
                store.resolve(dict(c, **change))
