import unittest
from copy import deepcopy
from unittest.mock import patch

from retrieval.src import dataset as dataset_module
from retrieval.src.dataset import (
    DatasetValidationError,
    dataset_counts,
    load_dataset,
    validate_dataset,
)


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch = load_dataset()

    def setUp(self):
        self.dataset = deepcopy(self.batch)

    def find_claim(self, subject_id, relationship_type):
        return next(
            claim for claim in self.dataset["relationships"]
            if (claim["subject_id"], claim["type"]) == (subject_id, relationship_type)
        )

    def test_actual_batch_and_projected_counts(self):
        validate_dataset(self.dataset)
        self.assertEqual(dataset_counts(self.dataset), {
            "entities": 10,
            "documents": 2,
            "passages": 5,
            "relationships": 7,
            "evidence_links": 10,
            "expected_nodes": 17,
            "expected_edges": 14,
        })
        self.assertTrue(all("effective_on" not in claim for claim in self.dataset["relationships"]))

    def test_merged_citations_are_preserved(self):
        p5e = self.find_claim("ec2-p5e", "USES")
        p5en = next(
            claim for claim in self.dataset["relationships"]
            if claim["type"] == "OFFERS" and claim["object_id"] == "ec2-p5en"
        )
        self.assertCountEqual(p5e["evidence_passage_ids"], ["D2-launch", "D2-compare", "D2-config"])
        self.assertCountEqual(p5en["evidence_passage_ids"], ["D2-launch", "D2-preview"])

    def test_two_claims_may_share_one_passage(self):
        production = self.find_claim("micron", "PRODUCES")
        component = self.find_claim("micron-hbm3e-24gb-8h", "COMPONENT_OF")
        self.assertEqual(production["evidence_passage_ids"], ["D1-p1"])
        self.assertEqual(component["evidence_passage_ids"], ["D1-p1"])

    def test_dangling_relationship_references(self):
        for field, value in (
            ("subject_id", "unknown"),
            ("object_id", "unknown"),
            ("evidence_passage_ids", ["unknown"]),
        ):
            with self.subTest(field=field):
                claim = self.find_claim("ec2-p5e", "USES")
                original = claim[field]
                claim[field] = value
                with self.assertRaisesRegex(DatasetValidationError, f"{claim['relationship_id']}.*{field}.*unknown"):
                    validate_dataset(self.dataset)
                claim[field] = original

    def test_dangling_passage_document(self):
        passage = self.dataset["passages"][0]
        passage["document_id"] = "unknown"
        with self.assertRaisesRegex(DatasetValidationError, f"{passage['passage_id']}.*document_id.*unknown"):
            validate_dataset(self.dataset)

    def test_load_checks_passage_parent_against_manifest(self):
        read_json = dataset_module._read_json

        def read_wrong_parent(path):
            data = read_json(path)
            if path.name == "passages.json":
                next(passage for passage in data if passage["passage_id"] == "D1-p1")["document_id"] = "D2"
            return data

        with patch.object(dataset_module, "_read_json", side_effect=read_wrong_parent):
            with self.assertRaisesRegex(DatasetValidationError, "D1-p1.*document_id.*expected 'D1'.*got 'D2'"):
                load_dataset()

    def test_reversed_endpoints(self):
        claim = self.find_claim("ec2-p5e", "USES")
        claim["subject_id"], claim["object_id"] = claim["object_id"], claim["subject_id"]
        with self.assertRaisesRegex(DatasetValidationError, f"{claim['relationship_id']}.*subject_id.*instance.*gpu"):
            validate_dataset(self.dataset)

    def test_incompatible_object_kind(self):
        claim = self.find_claim("ec2-p5e", "USES")
        claim["object_id"] = "ec2-p5"
        with self.assertRaisesRegex(DatasetValidationError, f"{claim['relationship_id']}.*object_id.*gpu.*instance"):
            validate_dataset(self.dataset)

    def test_status_must_be_valid_for_the_relationship_type(self):
        claim = self.find_claim("ec2-p5e", "USES")
        claim["status"] = "generally_available"
        with self.assertRaisesRegex(DatasetValidationError, f"{claim['relationship_id']}.*status.*generally_available"):
            validate_dataset(self.dataset)

    def test_reject_legacy_field(self):
        for value in (None, "2024-02-29"):
            with self.subTest(value=value):
                self.dataset["relationships"][0]["effective_on"] = value
                with self.assertRaisesRegex(DatasetValidationError, "effective_on"):
                    validate_dataset(self.dataset)

    def test_impossible_publication_date(self):
        document = self.dataset["documents"][0]
        document["published_on"] = "2024-13-01"
        with self.assertRaisesRegex(DatasetValidationError, f"published_on.*{document['document_id']}.*2024-13-01"):
            validate_dataset(self.dataset)

    def test_invalid_document_uri(self):
        document = self.dataset["documents"][0]
        document["url"] = "https://example.com/invalid path"
        with self.assertRaisesRegex(DatasetValidationError, f"url.*{document['document_id']}.*uri"):
            validate_dataset(self.dataset)

    def test_evidence_must_be_nonempty_and_unique(self):
        claim = self.find_claim("micron", "PRODUCES")
        for evidence in ([], ["D1-p1", "D1-p1"]):
            with self.subTest(evidence=evidence):
                claim["evidence_passage_ids"] = evidence
                with self.assertRaisesRegex(DatasetValidationError, f"evidence_passage_ids.*{claim['relationship_id']}"):
                    validate_dataset(self.dataset)

    def test_repeated_identical_record_identifies_the_id(self):
        passage = self.dataset["passages"][0]
        self.dataset["passages"].append(deepcopy(passage))
        with self.assertRaisesRegex(DatasetValidationError, f"passage_id.*{passage['passage_id']}.*duplicated"):
            validate_dataset(self.dataset)

    def test_conflicting_id(self):
        entity = self.dataset["entities"][0]
        self.dataset["entities"].append({**entity, "name": "Different name"})
        with self.assertRaisesRegex(DatasetValidationError, f"entity_id.*{entity['entity_id']}.*duplicated"):
            validate_dataset(self.dataset)

    def test_duplicate_tuple_with_distinct_id_and_evidence(self):
        claim = self.find_claim("ec2-p5e", "USES")
        self.dataset["relationships"].append({
            **claim,
            "relationship_id": "duplicate-p5e",
            "evidence_passage_ids": ["D2-launch"],
        })
        with self.assertRaisesRegex(DatasetValidationError, f"duplicate-p5e.*relationship_id.*{claim['relationship_id']}"):
            validate_dataset(self.dataset)

    def test_distinct_statuses_are_preserved(self):
        active = self.find_claim("ec2-p5e", "USES")
        planned = {**active, "relationship_id": "history-planned", "status": "planned"}
        self.dataset["relationships"].append(planned)
        original = deepcopy(self.dataset)

        validate_dataset(self.dataset)

        self.assertEqual(self.dataset, original)


if __name__ == "__main__":
    unittest.main()
