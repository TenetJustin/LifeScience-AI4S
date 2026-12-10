#!/usr/bin/env python3
"""Synthetic checks for scientific semantics beyond source metadata fields."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[3]


def pair_at_event(left, right):
    fields = ("observation_unit", "phenomenon_window", "aggregation")
    if any(left.get(k) is None or left.get(k) != right.get(k) for k in fields):
        return "mismatched_scientific_scope"
    if not left.get("event_key") or left["event_key"] != right.get("event_key"):
        return "event_not_evidenced"
    return "compatible_declared_event"


def assess_lineage(*, source, validated_component=None, observed_component=None):
    if source and not (validated_component and observed_component):
        return "described_lineage_pending_binding"
    if not (source and validated_component == observed_component):
        return "component_mismatch"
    return "declared_component_match"


def review_reference(origin, role, *, independence_evidence=False,
                     claims_direct_observation=False):
    if origin == "reanalysis":
        if role == "ground_truth":
            if claims_direct_observation:
                return "reject_independent_direct_observation_claim"
            return "require_scoped_reference_label"
        if role == "reference":
            return "scoped_assimilated_reference"
    if role == "ground_truth" and not independence_evidence:
        return "require_independent_reference_evidence"
    return "documented_as_declared"


class CoverageChecks(unittest.TestCase):
    def setUp(self):
        self.record = dict(observation_unit="station-a", phenomenon_window="10:00",
                           result_time="10:15", aggregation="point", event_key="event-a")

    def test_same_station_and_result_time_do_not_prove_aligned_events(self):
        other = dict(self.record, phenomenon_window="10:10")
        self.assertEqual(pair_at_event(self.record, other), "mismatched_scientific_scope")

    def test_same_time_point_and_average_are_different_measurands(self):
        other = dict(self.record, aggregation="mean")
        self.assertEqual(pair_at_event(self.record, other), "mismatched_scientific_scope")

    def test_same_coordinates_are_not_an_event_key(self):
        other = dict(self.record, event_key=None)
        self.assertEqual(pair_at_event(self.record, other), "event_not_evidenced")

    def test_explicit_match_can_survive_distinct_completion_times(self):
        self.assertEqual(pair_at_event(self.record, dict(self.record, result_time="10:18")),
                         "compatible_declared_event")

    def test_lineage_description_does_not_bind_bytes(self):
        self.assertEqual(assess_lineage(source=True), "described_lineage_pending_binding")

    def test_hash_in_one_release_does_not_verify_another(self):
        self.assertEqual(
            assess_lineage(source=True, validated_component=("r1", "f", "a" * 64),
                           observed_component=("r2", "f", "a" * 64)),
            "component_mismatch",
        )

    def test_generic_enum_compatibility_does_not_prove_independent_measurement(self):
        schema = json.loads((ROOT / "01_research/phase_07a/m1/dataset.schema.json").read_text())
        content = schema["properties"]["content"]["properties"]
        roles = schema["properties"]["ai_uses"]["items"]["properties"]["role"]["enum"]
        self.assertIn("computational_derivation", content["origin_types"]["items"]["enum"])
        self.assertIn("ground_truth", roles)
        self.assertEqual(review_reference("reanalysis", "ground_truth", claims_direct_observation=True),
                         "reject_independent_direct_observation_claim")

    def test_assimilated_reference_remains_useful_with_scope(self):
        self.assertEqual(review_reference("reanalysis", "reference"), "scoped_assimilated_reference")
        self.assertEqual(review_reference("reanalysis", "ground_truth"), "require_scoped_reference_label")
        self.assertEqual(review_reference("observation", "ground_truth"), "require_independent_reference_evidence")


if __name__ == "__main__":
    unittest.main()
