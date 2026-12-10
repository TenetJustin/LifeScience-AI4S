#!/usr/bin/env python3
"""Re-run scoped, synthetic alignment and evidence boundary checks."""
from collections import defaultdict
import unittest


def review_pair(record):
    """Check the declared scientific relationship, with no actual data access."""
    relationship = record["relationship"]
    if not record.get("versions_resolved"):
        return "release_unverified"
    if not record.get("native_keys_or_authority_crosswalk"):
        return "identity_unverified"
    if relationship == "historical_context":
        if record.get("same_subject") and record.get("prior_observation") is True:
            return "bounded_historical_context"
        return "historical_order_unverified"
    if not record.get("same_scientific_unit"):
        return "unit_mismatch"
    if relationship == "study_image_report":
        return "bounded_study_pair"
    if relationship not in {"registered_pixels", "aligned_ecological_patch"}:
        return "relation_requires_review"
    if record.get("time_delta") is None or record.get("time_tolerance") is None:
        return "time_scope_unknown"
    if record["time_delta"] > record["time_tolerance"]:
        return "outside_time_window"
    if not record.get("frame_or_verified_transform"):
        return "spatial_registration_unverified"
    if not record.get("same_measure_property"):
        return "measure_property_mismatch"
    if not record.get("units_match_or_conversion_verified"):
        return "conversion_unverified"
    return "bounded_spatiotemporal_pair"


def review_one_to_many(edges):
    """Edges are explicit from report to image. Preserve reason for every repeat."""
    hosts = defaultdict(set)
    for report, image in edges:
        hosts[image].add(report)

    paired = set()
    statuses = []
    for report, image in edges:
        edge = (report, image)
        if len(hosts[image]) > 1:
            statuses.append("conflicting_one_to_many")
        elif edge in paired:
            statuses.append("repeat_edge")
        else:
            paired.add(edge)
            statuses.append("scoped_edge")
    return statuses


def negative_reference(observation_status, reference_role, explicitly_negative):
    if observation_status != "observed":
        return "preserve_missingness"
    if reference_role != "independent_direct_reference":
        return "preserve_reference_strength"
    return "scoped_negative" if explicitly_negative else "endpoint_not_negative"


def distinct_evidence_origins(contributions):
    """Only complete canonical source, release and locator support a source count."""
    return {source for source in contributions if len(source) == 3 and all(source)}


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        self.study = dict(relationship="study_image_report", versions_resolved=True,
                          native_keys_or_authority_crosswalk=True, same_scientific_unit=True)
        self.patch = dict(self.study, relationship="aligned_ecological_patch", time_delta=2,
                          time_tolerance=3, frame_or_verified_transform=True, same_measure_property=True,
                          units_match_or_conversion_verified=True)

    def test_declared_same_study_stays_at_study_level(self):
        self.assertEqual(review_pair(self.study), "bounded_study_pair")

    def test_same_person_is_not_a_pairing_key(self):
        other = dict(self.study, same_scientific_unit=False, same_subject=True)
        self.assertEqual(review_pair(other), "unit_mismatch")

    def test_stale_version_and_bare_matching_id_stay_unverified(self):
        for overrides, expected in (
            ({"versions_resolved": False}, "release_unverified"),
            ({"native_keys_or_authority_crosswalk": False}, "identity_unverified"),
        ):
            with self.subTest(overrides=overrides):
                self.assertEqual(review_pair(dict(self.study, **overrides)), expected)

    def test_ordered_prior_is_context_only(self):
        pair = dict(self.study, relationship="historical_context", same_subject=True, prior_observation=True)
        self.assertEqual(review_pair(pair), "bounded_historical_context")

    def test_unknown_date_cannot_forge_a_historical_link(self):
        pair = dict(self.study, relationship="historical_context", same_subject=True, prior_observation=None)
        self.assertEqual(review_pair(pair), "historical_order_unverified")

    def test_spatial_bbox_requires_grid_or_registered_transform(self):
        equal_bbox = dict(self.patch, frame_or_verified_transform=False, bbox_equal=True)
        self.assertEqual(review_pair(equal_bbox), "spatial_registration_unverified")

    def test_tolerance_and_window_are_science_conditions(self):
        self.assertEqual(review_pair(dict(self.patch, time_delta=4)), "outside_time_window")
        self.assertEqual(review_pair(dict(self.patch, time_tolerance=None)), "time_scope_unknown")

    def test_verified_space_time_and_units_support_scoped_pairing(self):
        self.assertEqual(review_pair(self.patch), "bounded_spatiotemporal_pair")

    def test_units_and_measurands_are_separate(self):
        self.assertEqual(review_pair(dict(self.patch, units_match_or_conversion_verified=False)),
                         "conversion_unverified")
        self.assertEqual(review_pair(dict(self.patch, same_measure_property=False)),
                         "measure_property_mismatch")

    def test_one_to_many_accepts_two_distinct_images(self):
        self.assertEqual(review_one_to_many([("report-a", "image-a"), ("report-a", "image-b")]),
                         ["scoped_edge", "scoped_edge"])

    def test_duplicate_edge_is_preserved_but_not_counted_twice(self):
        edges = [("report-a", "image-a"), ("report-a", "image-a")]
        self.assertEqual(review_one_to_many(edges), ["scoped_edge", "repeat_edge"])

    def test_competing_reports_both_stay_unverified_regardless_order(self):
        edges = [("report-a", "image-a"), ("report-b", "image-a")]
        self.assertEqual(review_one_to_many(edges), ["conflicting_one_to_many"] * 2)
        self.assertEqual(review_one_to_many(edges[::-1]), ["conflicting_one_to_many"] * 2)

    def test_missing_or_weak_targets_are_not_negative_observations(self):
        for state in ("unavailable", "not_measured", "withheld", "unlabeled", "not_applicable"):
            self.assertEqual(negative_reference(state, "independent_direct_reference", True),
                             "preserve_missingness")
        self.assertEqual(negative_reference("observed", "weak_reference", True),
                         "preserve_reference_strength")
        self.assertEqual(negative_reference("observed", "independent_direct_reference", True),
                         "scoped_negative")

    def test_republished_evidence_does_not_increase_origin_count(self):
        first = ("authority-a", "release-1", "scope-2")
        contributions = [first, first, ("authority-b", "release-2", "scope-4"), ("authority-c", None, "scope-5")]
        self.assertEqual(len(distinct_evidence_origins(contributions)), 2)


if __name__ == "__main__":
    unittest.main()
