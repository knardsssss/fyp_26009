"""Fixture checks. Live tests only read the isolated retrieval-dev graph."""

import os
import unittest
from unittest.mock import patch

from retrieval.src.dataset import load_dataset
from retrieval.src.evidence_store import read_citations
from retrieval.src.seed_graph import expected_graph, retrieval_session, verify_graph


class SeedTests(unittest.TestCase):
    def test_rejects_other_targets_before_connecting(self):
        with patch("retrieval.src.seed_graph.GraphDatabase.driver") as driver:
            for port in (7687, 7688):
                with self.subTest(port=port), self.assertRaises(ValueError):
                    with retrieval_session(f"bolt://localhost:{port}"):
                        self.fail("Reached another database")
            driver.assert_not_called()

    def test_fixture_projection(self):
        nodes, edges = expected_graph(load_dataset())
        self.assertEqual((len(nodes), len(edges)), (17, 14))
        self.assertEqual(len(set(edges)), len(edges))
        for (label, _), props in nodes.items():
            if label == "Relationship":
                self.assertNotIn("effective_on", props)
                self.assertIsInstance(props["evidence_passage_ids"], list)
        self.assertEqual({role for _, role, _ in edges}, {"SUBJECT", "OBJECT"})
        self.assertEqual({label for label, _ in nodes}, {"Company", "Product", "Relationship"})


PATHS = """
MATCH (:Company {entity_id: $supplier})<-[:SUBJECT]-(a:Relationship {type:'PRODUCES'})
      -[:OBJECT]->(m:Product)<-[:SUBJECT]-(b:Relationship {type:'COMPONENT_OF'})
      -[:OBJECT]->(g:Product)<-[:OBJECT]-(c:Relationship {type:'USES'})
      -[:SUBJECT]->(i:Product)<-[:OBJECT]-(d:Relationship {type:'OFFERS'})
      -[:SUBJECT]->(:Company {entity_id: $provider})
WHERE all(claim IN [a,b,c,d] WHERE claim.relationship_id IN $eligible)
RETURN m.entity_id, g.entity_id, i.entity_id, b.status, c.status, d.status
"""


@unittest.skipUnless(os.getenv("RUN_RETRIEVAL_LIVE") == "1", "requires seeded retrieval-dev")
class LiveGraphTests(unittest.TestCase):
    def setUp(self):
        self.cutoff = os.getenv("RETRIEVAL_CUTOFF", "2024-09-09")
        self.batch = load_dataset(self.cutoff)
        with retrieval_session() as session:
            self.rows = session.execute_read(read_citations, self.batch)

    def paths(self, rows):
        with retrieval_session() as session:
            return session.execute_read(lambda tx: tx.run(
                PATHS, supplier="micron", provider="aws",
                eligible=sorted({row["relationship_id"] for row in rows}),
            ).values())

    def test_exact_graph_and_citations(self):
        expected = [(r["relationship_id"], pid) for r in self.batch["relationships"]
                    for pid in r["evidence_passage_ids"]]
        self.assertCountEqual([(r["relationship_id"], r["passage_id"]) for r in self.rows], expected)
        self.assertEqual(len(self.rows), 2 if self.cutoff == "2024-09-08" else 10)

    def test_rejects_other_horizon(self):
        other = "2024-09-08" if self.cutoff == "2024-09-09" else "2024-09-09"
        with retrieval_session() as session, self.assertRaises(ValueError):
            session.execute_read(verify_graph, load_dataset(other))

    def test_paths_for_loaded_snapshot(self):
        if self.cutoff == "2024-09-08":
            self.assertEqual(self.paths(self.rows), [])
            self.assertCountEqual([(r["type"], r["object_id"], r["document_id"]) for r in self.rows],
                                  [("PRODUCES", "micron-hbm3e-24gb-8h", "D1"),
                                   ("COMPONENT_OF", "nvidia-h200", "D1")])
            return
        self.assertCountEqual(self.paths(self.rows), [
            ["micron-hbm3e-24gb-8h", "nvidia-h200", "ec2-p5e", "planned", "in_use", "generally_available"],
            ["micron-hbm3e-24gb-8h", "nvidia-h200", "ec2-p5en", "planned", "planned", "announced"],
        ])
        comparison = [(r["subject_id"], r["object_id"]) for r in self.rows
                      if r["passage_id"] == "D2-compare" and r["type"] == "USES"]
        self.assertCountEqual(comparison, [("ec2-p5", "nvidia-h100"), ("ec2-p5e", "nvidia-h200")])

    def test_missing_component_on_copy(self):
        rows = [r for r in self.rows if r["type"] != "COMPONENT_OF"]
        self.assertEqual(self.paths(rows), [])
        self.assertEqual([(r["type"], r["object_id"]) for r in rows if r["passage_id"] == "D1-p1"],
                         [("PRODUCES", "micron-hbm3e-24gb-8h")])
