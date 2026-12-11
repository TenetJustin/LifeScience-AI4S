#!/usr/bin/env python3
"""Synthetic checks for simulation origin and evidence-use labels."""
import unittest


def classify_output(records):
    """Require source-backed references for each supported output role."""
    origin = records["origin"]
    purpose = records["purpose"]
    if records.get("claimed_as") == "direct_observation" and origin != "observation":
        return "reject_as_direct_observation"
    if purpose == "forecast" and not records.get("issue_and_target"):
        return "require_forecast_time"
    if purpose == "scenario":
        if not records.get("baseline") or not records.get("conditional_inputs"):
            return "require_scenario_conditions"
        if records.get("claimed_as") == "observed_effect":
            return "reject_observed_effect"
    if records.get("claimed_as") == "independent_validation" and records.get("shares_model_reference"):
        return "dependent_reference_only"
    if records.get("claimed_as") == "general_world_model":
        if not records.get("shift_evaluated"):
            return "tested_scope_only"
        return "requires_scoped_capability_review"
    return "qualified_as_declared"


class SimulationBoundaries(unittest.TestCase):
    def test_reanalysis_is_not_direct_observation(self):
        self.assertEqual(
            classify_output(dict(origin="reanalysis", purpose="reference", claimed_as="direct_observation")),
            "reject_as_direct_observation",
        )

    def test_forecast_needs_issue_and_target(self):
        self.assertEqual(
            classify_output(dict(origin="ML", purpose="forecast")),
            "require_forecast_time",
        )

    def test_scenario_requires_baseline_and_inputs(self):
        self.assertEqual(
            classify_output(dict(origin="process", purpose="scenario", baseline=True)),
            "require_scenario_conditions",
        )

    def test_scenario_does_not_prove_observed_effect(self):
        self.assertEqual(
            classify_output(dict(origin="process", purpose="scenario",
                                 baseline=True, conditional_inputs=True, claimed_as="observed_effect")),
            "reject_observed_effect",
        )

    def test_dependent_training_product_is_a_limited_reference(self):
        self.assertEqual(
            classify_output(dict(origin="ML", purpose="comparison", shares_model_reference=True,
                                 claimed_as="independent_validation")),
            "dependent_reference_only",
        )

    def test_unseen_regime_is_outside_validated_capability(self):
        self.assertEqual(
            classify_output(dict(origin="hybrid", purpose="experiment", claimed_as="general_world_model")),
            "tested_scope_only",
        )

    def test_shift_check_alone_needs_separate_review(self):
        self.assertEqual(
            classify_output(dict(origin="hybrid", purpose="experiment", shift_evaluated=True,
                                 claimed_as="general_world_model")),
            "requires_scoped_capability_review",
        )

    def test_hybrid_run_can_be_a_conditional_scenario(self):
        self.assertEqual(
            classify_output(dict(origin="hybrid", purpose="scenario", baseline=True, conditional_inputs=True)),
            "qualified_as_declared",
        )


if __name__ == "__main__":
    unittest.main()
