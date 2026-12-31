import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from retrieval.src.context import assemble
from retrieval.src.dataset import load_dataset
from retrieval.src.graph_reader import MemoryReader
from retrieval.src.query import main, retrieve
from retrieval.src.question import Resolver

QUESTION = "If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?"


def context(batch, question=QUESTION):
    r = Resolver()
    return assemble(MemoryReader(batch), batch, r, r.resolve(question))


class ContextTests(unittest.TestCase):
    def test_comparison_and_coverage(self):
        batch = load_dataset()
        result = context(batch)
        self.assertEqual(len(result["paths"]), 2)
        self.assertEqual(len(result["claims"]), 7)
        self.assertEqual(len(result["passages"]), 5)
        self.assertEqual(sum(map(len, result["citations"].values())), 10)
        self.assertEqual(
            list(result["related"].values()),
            [{"shared": ["D2-compare"], "comparison": []}],
        )
        self.assertEqual(
            context(batch, "Could Micron affect AWS?")["citations"], result["citations"]
        )
        for r in batch["relationships"]:
            if r["subject_id"] == "ec2-p5e":
                r["evidence_passage_ids"] = ["D2-config"]
        self.assertEqual(
            list(context(batch)["related"].values()),
            [{"shared": [], "comparison": ["D2-compare"]}],
        )

    def test_unrelated_claim(self):
        b = load_dataset()
        b["passages"].append(
            dict(b["passages"][0], passage_id="unused", text="Other news")
        )
        b["relationships"].append(
            dict(
                b["relationships"][0],
                subject_id="nvidia",
                relationship_id="other",
                evidence_passage_ids=["unused"],
            )
        )
        self.assertNotIn("other", context(b, "AWS")["claims"])

    def test_early_and_missing(self):
        early = context(load_dataset("2024-09-08"))
        self.assertEqual(early["status"], "partial")
        self.assertEqual(list(early["passages"]), ["D1-p1"])
        b = load_dataset()
        b["relationships"] = [
            r for r in b["relationships"] if r["type"] != "COMPONENT_OF"
        ]
        self.assertFalse(context(b)["paths"])

    def test_no_fallback(self):
        with patch("retrieval.src.query.retrieval_session") as session:
            self.assertEqual(retrieve("???", "2024-09-09")["status"], "clarify")
            with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                self.assertEqual(
                    main(["--question", QUESTION, "--cutoff", "2024-01-01"]), 1
                )
            session.assert_not_called()

    @unittest.skipUnless(os.getenv("RUN_RETRIEVAL_LIVE") == "1", "requires Neo4j")
    def test_live_context(self):
        day = os.getenv("RETRIEVAL_CUTOFF", "2024-09-09")
        live = retrieve(QUESTION, day)
        self.assertEqual(live["citations"], context(load_dataset(day))["citations"])
        self.assertEqual(live["paths"], context(load_dataset(day))["paths"])
