#!/usr/bin/env python3
"""Synthetic checks of conditions, role claims and evaluation evidence."""
import unittest


def review_generation(record):
    target = record["task"]
    claim = record.get("claimed_role")
    if record.get("release_verified") is not True:
        return "release or model run unverified"
    if claim == "direct_observation" and record.get("origin") != "direct_observation":
        return "generated or derived output cannot serve as direct observation"
    if record.get("uses_heldout_labels_for_fit") is True:
        return "heldout role conflict"
    if target == "forecast":
        latest_available = record.get("latest_input_available")
        cutoff = record.get("declared_information_cutoff")
        if latest_available is None or cutoff is None:
            return "information cutoff unverified"
        if latest_available > cutoff:
            return "input violates declared cutoff"
        if not record.get("same_scientific_quantity_and_scale"):
            return "target definition or units mismatch"
        if claim == "independent_validation" and not record.get("reference_independence_verified"):
            return "bounded dependent reference only"
        if claim == "joint_distribution_validated" and not record.get("joint_checked"):
            return "marginal evidence only"
    elif target == "scenario":
        if not record.get("baseline") or not record.get("external_conditions"):
            return "scenario contrast not bound"
        if claim == "observed_effect":
            return "conditional simulation comparison only"
    elif target == "scientific_answer":
        if not record.get("eligible_supporting_evidence"):
            return "abstain or qualify"
        if record.get("publication_scope_verified") is not True:
            return "citation rights or scope pending"
    else:
        return "task scope pending"
    return "documented candidate for review"


def unique_direct_observation_origin_count(records):
    return len({r["origin_record_id"] for r in records if r["origin"] == "direct_observation"})


class GenerationDataTests(unittest.TestCase):
    def setUp(self):
        self.forecast = dict(
            release_verified=True, task="forecast", origin="generated_member",
            declared_information_cutoff=5, latest_input_available=4, same_scientific_quantity_and_scale=True,
        )

    def test_model_only_member_is_never_direct_observation(self):
        self.assertEqual(review_generation(dict(self.forecast, claimed_role="direct_observation")),
                         "generated or derived output cannot serve as direct observation")

    def test_preserve_assimilation_lookahead_cutoff(self):
        self.assertEqual(review_generation(dict(self.forecast, latest_input_available=6)),
                         "input violates declared cutoff")
        allowed_by_retrospective_protocol = dict(self.forecast, latest_input_available=6, declared_information_cutoff=6)
        self.assertEqual(review_generation(allowed_by_retrospective_protocol), "documented candidate for review")

    def test_missing_cutoff_cannot_be_assumed(self):
        self.assertEqual(review_generation(dict(self.forecast, declared_information_cutoff=None)),
                         "information cutoff unverified")

    def test_quantity_and_scale_guard(self):
        self.assertEqual(review_generation(dict(self.forecast, same_scientific_quantity_and_scale=False)),
                         "target definition or units mismatch")

    def test_dependent_reanalysis_is_scoped_reference(self):
        self.assertEqual(review_generation(dict(self.forecast, claimed_role="independent_validation")),
                         "bounded dependent reference only")

    def test_marginal_evidence_cannot_validate_joint_distribution(self):
        self.assertEqual(review_generation(dict(self.forecast, claimed_role="joint_distribution_validated")),
                         "marginal evidence only")

    def test_generated_members_do_not_inflate_observation_count(self):
        records = [
            {"origin":"direct_observation","origin_record_id":"obs-a"},
            {"origin":"direct_observation","origin_record_id":"obs-a"},
            {"origin":"generated_member","origin_record_id":"member-1"},
            {"origin":"generated_member","origin_record_id":"member-2"},
        ]
        self.assertEqual(unique_direct_observation_origin_count(records), 1)

    def test_scenario_without_controls_and_simulation_effect(self):
        scenario = dict(release_verified=True, task="scenario", origin="simulated_scenario")
        self.assertEqual(review_generation(scenario), "scenario contrast not bound")
        self.assertEqual(review_generation(dict(scenario, baseline=True, external_conditions=True,
                                                claimed_role="observed_effect")),
                         "conditional simulation comparison only")

    def test_answer_abstention_and_rights(self):
        answer = dict(release_verified=True, task="scientific_answer")
        self.assertEqual(review_generation(answer), "abstain or qualify")
        self.assertEqual(review_generation(dict(answer, eligible_supporting_evidence=True)),
                         "citation rights or scope pending")

    def test_heldout_answers_not_training_labels(self):
        self.assertEqual(review_generation(dict(self.forecast, uses_heldout_labels_for_fit=True)),
                         "heldout role conflict")

    def test_mutable_or_unverified_release_not_good_input(self):
        self.assertEqual(review_generation(dict(self.forecast, release_verified=False)),
                         "release or model run unverified")


if __name__ == "__main__":
    unittest.main()
