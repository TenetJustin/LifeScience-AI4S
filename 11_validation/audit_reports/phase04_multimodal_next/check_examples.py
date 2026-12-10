#!/usr/bin/env python3
"""Check synthetic cases for pairing and evaluation independence."""
import unittest


def assess_pairing(case):
    claim = case["claim"]
    if claim == "independent_validation":
        if not case.get("training_members_known"):
            return "independence_unverified"
        if case.get("groups_overlap"):
            return "shared_evaluation_groups"
        return "scope_of_independent_validation_to_review"
    if claim == "independent_observation" and case.get("derived_from_other_modality"):
        return "derived_annotation"
    if claim == "same_observation_pair":
        if not case.get("source_pair_key"):
            return "pairing_unverified"
        if not case.get("time_scope_confirmed"):
            return "pairing_time_unverified"
        if not case.get("matched_unit"):
            return "pairing_unit_mismatch"
        if not case.get("expected_cardinality"):
            return "pairing_cardinality_unverified"
        return "source_pairing_at_declared_unit"
    if claim == "longitudinal_link":
        if not case.get("matched_subject") or not case.get("ordered_timepoints"):
            return "longitudinal_link_unverified"
        return "longitudinal_not_simultaneous"
    raise ValueError(f"Unrecognized claim: {claim}")


class MultimodalCases(unittest.TestCase):
    def setUp(self):
        self.base = dict(claim="same_observation_pair", source_pair_key="study", matched_unit=True,
                         time_scope_confirmed=True, expected_cardinality="one_report_to_multiple_images")

    def test_same_patient_is_not_a_study_pair(self):
        case = dict(self.base, source_pair_key=None, matched_subject=True)
        self.assertEqual(assess_pairing(case), "pairing_unverified")

    def test_same_source_overlap_does_not_prove_independence(self):
        self.assertEqual(
            assess_pairing(dict(claim="independent_validation", training_members_known=True,
                                groups_overlap=True)),
            "shared_evaluation_groups",
        )

    def test_unknown_training_keeps_independence_unverified(self):
        self.assertEqual(assess_pairing(dict(claim="independent_validation")),
                         "independence_unverified")

    def test_derived_label_not_an_independent_observation(self):
        self.assertEqual(
            assess_pairing(dict(claim="independent_observation", derived_from_other_modality=True)),
            "derived_annotation",
        )

    def test_spatial_match_requires_a_time_scope(self):
        case = dict(self.base, source_pair_key="patch_id", time_scope_confirmed=False)
        self.assertEqual(assess_pairing(case), "pairing_time_unverified")

    def test_pairing_granularity_and_cardinality(self):
        for override, outcome in (
            ({"matched_unit": False}, "pairing_unit_mismatch"),
            ({"expected_cardinality": None}, "pairing_cardinality_unverified"),
        ):
            with self.subTest(override=override):
                self.assertEqual(assess_pairing(dict(self.base, **override)), outcome)

    def test_one_report_can_link_to_multiple_images(self):
        self.assertEqual(assess_pairing(self.base), "source_pairing_at_declared_unit")

    def test_prior_and_current_are_distinct_observations(self):
        self.assertEqual(
            assess_pairing(dict(claim="longitudinal_link", matched_subject=True, ordered_timepoints=True)),
            "longitudinal_not_simultaneous",
        )


if __name__ == "__main__":
    unittest.main()
