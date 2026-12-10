#!/usr/bin/env python3
"""Synthetic and prepared metadata fixtures for separate admission decisions."""
import json
from pathlib import Path
import unittest

from match_resources import review_match


class ResourceMatchTests(unittest.TestCase):
    def setUp(self):
        bundle = json.loads(Path(__file__).with_name("matching_cases.json").read_text())
        self.cases = {case["id"]: case for case in bundle["cases"]}
        self.base = {k: "matched" for k in (
            "release", "semantic", "independent_reference",
            "purpose_split", "rights_for_stage", "payload_validation",
        )}
        self.base["id"] = "synthetic"
        self.base["stage"] = "training"

    def test_worldcover_requires_independent_reference_for_assessment(self):
        result = review_match(self.cases["MATCH-WC-01"])
        self.assertEqual(result["candidate"], "scientific_mismatch")
        self.assertIn("independent_reference", result["failed_dimensions"])

    def test_worldcover_catalogue_candidate_has_separate_rights(self):
        result = review_match(self.cases["MATCH-WC-02"])
        self.assertEqual(result["candidate"], "documented_candidate")
        self.assertEqual(result["unverified_dimensions"], ["rights_for_stage"])

    def test_concept_doi_cannot_bind_one_release(self):
        result = review_match(self.cases["MATCH-WC-03"])
        self.assertEqual(result["candidate"], "identity_or_semantics_pending")

    def test_forest_plot_not_a_crop_observation(self):
        self.assertEqual(review_match(self.cases["MATCH-TREE-01"])["candidate"], "documented_candidate")
        self.assertEqual(review_match(self.cases["MATCH-TREE-02"])["candidate"], "scientific_mismatch")

    def test_clinical_public_catalogue_does_not_establish_training_access(self):
        result = review_match(self.cases["MATCH-CXR-01"])
        self.assertIn("rights_for_stage", result["unverified_dimensions"])
        self.assertFalse(result["issues_actual_admission"])

    def test_evaluation_role_keeps_reference_unknown_until_validated(self):
        result = review_match(self.cases["MATCH-TREC-01"])
        self.assertIn("independent_reference", result["unverified_dimensions"])

    def test_purpose_split_conflicts_cannot_be_scored_away(self):
        self.assertIn("purpose_split", review_match(self.cases["MATCH-TREC-02"])["failed_dimensions"])

    def test_purpose_specific_rights_denial_preserves_scientific_candidate(self):
        case = dict(self.base, rights_for_stage="mismatched")
        result = review_match(case)
        self.assertEqual(result["candidate"], "documented_candidate")
        self.assertEqual(result["admission_review"], "blocked_by_recorded_conflict")

    def test_unknown_scope_is_distinct_from_mismatch(self):
        result = review_match(dict(self.base, semantic="unknown"))
        self.assertEqual(result["failed_dimensions"], [])
        self.assertEqual(result["candidate"], "identity_or_semantics_pending")

    def test_even_complete_synthetic_packet_never_admits(self):
        result = review_match(self.base)
        self.assertEqual(result["admission_review"], "ready_for_separate_admission_review")
        self.assertFalse(result["issues_actual_admission"])

    def test_required_rights_cannot_be_declared_inapplicable(self):
        with self.assertRaises(ValueError):
            review_match(dict(self.base, rights_for_stage="not_applicable"))

    def test_evaluation_cannot_skip_registered_reference(self):
        with self.assertRaises(ValueError):
            review_match(dict(self.base, stage="evaluation", independent_reference="not_applicable"))

    def test_training_cannot_skip_payload_or_partition_scope(self):
        for dimension in ("payload_validation", "purpose_split"):
            with self.subTest(dimension=dimension), self.assertRaises(ValueError):
                review_match(dict(self.base, **{dimension: "not_applicable"}))

    def test_undefined_stage_requires_definition(self):
        with self.assertRaises(ValueError):
            review_match(dict(self.base, stage=None))


if __name__ == "__main__":
    unittest.main()
