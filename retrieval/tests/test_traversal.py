import os
import unittest

from retrieval.src.dataset import load_dataset
from retrieval.src.graph_reader import GraphReader, MemoryReader
from retrieval.src.question import Resolver
from retrieval.src.seed_graph import retrieval_session
from retrieval.src.traversal import traverse

Q = Resolver().resolve("How would AWS be affected by Micron?")


def search(batch, depth=4):
    return traverse(MemoryReader(batch), Q, depth)


class TraversalTests(unittest.TestCase):
    def test_fixture(self):
        batch = load_dataset()
        found = search(batch)
        self.assertEqual(len(found["paths"]), 2)
        self.assertEqual(
            {p["entities"][-2] for p in found["paths"]}, {"ec2-p5e", "ec2-p5en"}
        )
        self.assertTrue(all(p["kind"] == "supply" for p in found["paths"]))
        self.assertEqual(len(found["claims"]), 6)
        batch["relationships"].reverse()
        self.assertEqual(search(batch), found)
        self.assertEqual(
            {p["stop"] for p in search(batch, 3)["partials"]}, {"depth_limit"}
        )
        self.assertEqual(search(batch, 5)["paths"], found["paths"])
        single = traverse(MemoryReader(batch), Resolver().resolve("AWS"))
        self.assertEqual(len(single["neighbours"]), 2)

    def test_partial(self):
        early = search(load_dataset("2024-09-08"))
        self.assertFalse(early["paths"])
        self.assertEqual(early["partials"][0]["entities"][-1], "nvidia-h200")
        b = load_dataset()
        b["relationships"] = [
            r for r in b["relationships"] if r["type"] != "COMPONENT_OF"
        ]
        missing = search(b)
        self.assertFalse(missing["paths"])
        self.assertEqual(missing["partials"][0]["entities"][-1], "micron-hbm3e-24gb-8h")

    def test_cycle_parallel_and_longer_path(self):
        edges = [
            ("micron", "a"),
            ("a", "b"),
            ("b", "c"),
            ("c", "d"),
            ("d", "aws"),
            ("micron", "aws"),
            ("micron", "aws"),
        ]
        b = {
            "relationships": [
                {
                    "subject_id": a,
                    "object_id": z,
                    "type": "USES",
                    "relationship_id": str(n),
                    "status": "planned" if n == 6 else "in_use",
                }
                for n, (a, z) in enumerate(edges)
            ]
        }
        self.assertEqual(len(search(b)["paths"]), 2)
        self.assertEqual(
            sorted(len(p["steps"]) for p in search(b, 5)["paths"]), [1, 1, 5]
        )
        self.assertFalse(search({"relationships": []})["paths"])

    @unittest.skipUnless(os.getenv("RUN_RETRIEVAL_LIVE") == "1", "requires Neo4j")
    def test_live_parity(self):
        batch = load_dataset(os.getenv("RETRIEVAL_CUTOFF", "2024-09-09"))
        with retrieval_session() as s:
            self.assertEqual(
                s.execute_read(lambda tx: traverse(GraphReader(tx, batch), Q)),
                search(batch),
            )
