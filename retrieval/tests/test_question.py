import unittest

from retrieval.src.question import Resolver

QUESTION = "If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?"


class QuestionTests(unittest.TestCase):
    def setUp(self):
        self.resolve = Resolver().resolve

    def test_scenario(self):
        q = self.resolve(QUESTION)
        self.assertEqual(q["mentions"], ["micron", "amazon", "aws"])
        self.assertEqual(q["source_ids"], ["micron"])
        self.assertEqual(q["target_ids"], ["aws"])
        self.assertEqual(q["context_ids"], ["amazon"])
        self.assertTrue(q["hypothetical"])
        for span in q["spans"]:
            self.assertEqual(QUESTION[span["start"] : span["end"]], span["text"])

    def test_names(self):
        self.assertEqual(self.resolve("AMAZON   web Services")["mentions"], ["aws"])
        self.assertEqual(self.resolve("Amazon")["mentions"], ["amazon"])
        self.assertEqual(
            self.resolve("P5en P5e P5 H100 H200 P5extra")["mentions"],
            ["ec2-p5en", "ec2-p5e", "ec2-p5", "nvidia-h100", "nvidia-h200"],
        )
        self.assertEqual(
            self.resolve("Micron 24GB 8H HBM3E")["mentions"], ["micron-hbm3e-24gb-8h"]
        )
        for text in ("UnknownCorp", "HBM3E", "If UnknownCorp affects AWS"):
            self.assertTrue(self.resolve(text)["clarification"])

    def test_generic_roles_and_collisions(self):
        entities = [
            {"name": name, "entity_id": key, "aliases": ["amb"]}
            for name, key in [("Red", "a"), ("Blue", "b")]
        ]
        for registry in (entities, entities[::-1]):
            resolve = Resolver(registry).resolve
            self.assertTrue(resolve("amb")["clarification"])
            for text in (
                "If Red fails, how will that affect Blue?",
                "How would Blue be affected by Red?",
            ):
                q = resolve(text)
                self.assertEqual((q["source_ids"], q["target_ids"]), (["a"], ["b"]))

    def test_independent_followups(self):
        initial = self.resolve(QUESTION, run="full")
        for text in (
            "Would all AWS services be equally affected?",
            "Can we estimate the financial impact on Amazon?",
        ):
            q = self.resolve(text, run="full", previous=initial)
            self.assertEqual(q["source_ids"], ["micron"])
            self.assertEqual(q["target_ids"], ["aws"])
            self.assertEqual(q["prior_question"], QUESTION)
            self.assertFalse(
                self.resolve(text, run="early", previous=initial)["prior_question"]
            )
