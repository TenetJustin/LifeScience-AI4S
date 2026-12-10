#!/usr/bin/env python3
"""Synthetic checks of the proposed comparison and evidence boundaries."""
import unittest


def compare_metric(left, right):
    """Compare scores only within the same declared measurement contract."""
    fields = ("release", "settings", "metric", "unit", "eligible_policy")
    if any(left.get(field) is None or left[field] != right.get(field) for field in fields):
        return "incomparable"
    for record in (left, right):
        if not 0 <= record["successes"] <= record["eligible"] or record["eligible"] == 0:
            return "invalid_counts"
    return "comparable_with_reported_counts"


def check_groups(assignments):
    groups = {}
    for group, split in assignments:
        if not group:
            return "independence_unknown"
        if group in groups and groups[group] != split:
            return "split_leakage"
        groups[group] = split
    return "declared_groups_disjoint"


def review_claim(label, annotated):
    if not annotated:
        return "unlabeled"
    if label == "not_enough_information":
        return "insufficient"
    return label


class BenchmarkBoundaries(unittest.TestCase):
    def setUp(self):
        self.metric = {
            "release": "benchmark-v2", "settings": "frozen-eval",
            "metric": "success_rate", "unit": "task",
            "eligible_policy": "all_assigned_tasks", "successes": 2, "eligible": 3,
        }

    def test_gate_keeps_actual_denominators(self):
        variant = dict(self.metric, successes=3, eligible=4)
        self.assertEqual(compare_metric(self.metric, variant), "comparable_with_reported_counts")

    def test_release_and_setting_conflicts_block_comparison(self):
        for overrides in ({"release": "benchmark-v1"}, {"settings": "with_example"}):
            with self.subTest(overrides=overrides):
                self.assertEqual(compare_metric(self.metric, dict(self.metric, **overrides)), "incomparable")

    def test_count_and_eligibility_differences(self):
        for overrides in ({"unit": "run"}, {"eligible_policy": "valid_only"}):
            with self.subTest(overrides=overrides):
                self.assertEqual(compare_metric(self.metric, dict(self.metric, **overrides)), "incomparable")
        self.assertEqual(compare_metric(self.metric, dict(self.metric, eligible=0)), "invalid_counts")

    def test_group_cannot_cross_splits(self):
        self.assertEqual(check_groups([("paper-01", "train"), ("paper-01", "test")]), "split_leakage")
        self.assertEqual(check_groups([("paper-01", "train"), ("paper-02", "test")]), "declared_groups_disjoint")

    def test_unknown_group_cannot_demonstrate_independence(self):
        self.assertEqual(check_groups([(None, "test")]), "independence_unknown")

    def test_bibliographic_gap_is_not_a_refutation(self):
        self.assertEqual(review_claim("refutes", False), "unlabeled")
        self.assertEqual(review_claim("not_enough_information", True), "insufficient")
        self.assertEqual(review_claim("refutes", True), "refutes")


if __name__ == "__main__":
    unittest.main()
