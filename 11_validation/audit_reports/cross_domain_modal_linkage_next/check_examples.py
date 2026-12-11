#!/usr/bin/env python3
"""Scoped synthetic edge checks for design 13.07."""
from collections import defaultdict
import json
from pathlib import Path
import unittest


RULES = {
    row["relation"]: row
    for row in json.loads(Path(__file__).with_name("relation_design.json").read_text())["rules"]
}


def review_edge(edge):
    relation = edge["relation"]
    rule = RULES[relation]
    if (edge["subject_kind"], edge["object_kind"]) != (rule["subject_kind"], rule["object_kind"]):
        return "predicate_endpoint_or_direction_mismatch"
    if edge.get("automatic_equivalence"):
        return "identity_inference_out_of_scope"
    if not edge.get("endpoint_versions_resolved"):
        return "endpoint_version_pending"
    if edge.get("scope") == "disjoint":
        return "scientific_scope_mismatch"
    if edge.get("scope") != "overlap_or_defined":
        return "scientific_scope_pending"
    if not edge.get("relation_evidence"):
        return "relation_evidence_pending"
    if relation in {"same_sample_candidate", "same_observation_candidate"} and not edge.get("authority_pair"):
        return "identity_basis_pending"
    if relation == "reported_cooccurrence" and not edge.get("shared_sampling_event"):
        return "cooccurrence_not_established"
    if relation == "derived_from" and not edge.get("activity_binding"):
        return "derivation_activity_pending"
    if relation == "cited_evidence" and not edge.get("fixed_passage_and_bearing"):
        return "bibliographic_link_only"
    if relation == "concept_mapping_candidate" and not edge.get("scheme_version_and_mapping_direction"):
        return "term_mapping_direction_pending"
    if not edge.get("rights_for_declared_use"):
        return "rights_review_pending"
    return "scoped_candidate_for_review"


def check_pair_cardinality(pairs, expected):
    by_left = defaultdict(set)
    by_right = defaultdict(set)
    for left, right in pairs:
        by_left[left].add(right)
        by_right[right].add(left)
    if expected == "one_to_one" and any(len(rights) > 1 for rights in by_left.values()):
        return "left_competing_candidates"
    if expected in {"one_to_one", "one_to_many"} and any(len(lefts) > 1 for lefts in by_right.values()):
        return "right_competing_candidates"
    if len(set(pairs)) != len(pairs):
        return "duplicate_edge_retained_outside_count"
    return "declared_cardinality_consistent"


class CrossDomainEdges(unittest.TestCase):
    def build(self, relation, **updates):
        rule = RULES[relation]
        edge = {
            "relation": relation, "subject_kind": rule["subject_kind"], "object_kind": rule["object_kind"],
            "endpoint_versions_resolved": True, "scope": "overlap_or_defined", "relation_evidence": True,
            "rights_for_declared_use": True,
        }
        return dict(edge, **updates)

    def test_same_label_does_not_evidence_sample_identity(self):
        edge = self.build("same_sample_candidate", same_label=True)
        self.assertEqual(review_edge(edge), "identity_basis_pending")

    def test_shared_geographic_coverage_only(self):
        edge = self.build("spatiotemporal_overlap")
        self.assertEqual(review_edge(edge), "scoped_candidate_for_review")
        self.assertEqual(review_edge(dict(edge, automatic_equivalence=True)), "identity_inference_out_of_scope")

    def test_unverified_version_and_disjoint_time(self):
        self.assertEqual(review_edge(self.build("same_observation_candidate", endpoint_versions_resolved=False)),
                         "endpoint_version_pending")
        self.assertEqual(review_edge(self.build("same_observation_candidate", scope="disjoint", authority_pair=True)),
                         "scientific_scope_mismatch")

    def test_same_observation_remains_a_declared_candidate(self):
        self.assertEqual(review_edge(self.build("same_observation_candidate", authority_pair=True)),
                         "scoped_candidate_for_review")

    def test_shared_site_does_not_establish_ecological_cooccurrence(self):
        edge = self.build("reported_cooccurrence", same_site=True)
        self.assertEqual(review_edge(edge), "cooccurrence_not_established")
        self.assertEqual(review_edge(dict(edge, shared_sampling_event=True)), "scoped_candidate_for_review")

    def test_derived_arrow_reversal_and_activity_gap(self):
        edge = self.build("derived_from")
        self.assertEqual(review_edge(edge), "derivation_activity_pending")
        reverse = dict(edge, subject_kind=edge["object_kind"], object_kind=edge["subject_kind"], activity_binding=True)
        self.assertEqual(review_edge(reverse), "predicate_endpoint_or_direction_mismatch")

    def test_term_mapping_needs_direction_and_never_merges_instances(self):
        edge = self.build("concept_mapping_candidate")
        self.assertEqual(review_edge(edge), "term_mapping_direction_pending")
        self.assertEqual(review_edge(dict(edge, scheme_version_and_mapping_direction=True, automatic_equivalence=True)),
                         "identity_inference_out_of_scope")

    def test_bibliography_is_not_a_scoped_evidence_span(self):
        self.assertEqual(review_edge(self.build("cited_evidence")), "bibliographic_link_only")

    def test_access_rights_for_text_not_inferred_from_link(self):
        edge = self.build("cited_evidence", fixed_passage_and_bearing=True, rights_for_declared_use=False)
        self.assertEqual(review_edge(edge), "rights_review_pending")

    def test_many_components_with_one_parent(self):
        self.assertEqual(check_pair_cardinality([("parent", "left"), ("parent", "right")], "one_to_many"),
                         "declared_cardinality_consistent")

    def test_competing_parents_do_not_choose_automatically(self):
        ambiguous = [("source-a", "output"), ("source-b", "output")]
        self.assertEqual(check_pair_cardinality(ambiguous, "one_to_many"), "right_competing_candidates")
        self.assertEqual(check_pair_cardinality(ambiguous[::-1], "one_to_many"), "right_competing_candidates")

    def test_duplicate_evidence_edges_do_not_increase_cardinality(self):
        duplicate = [("source", "output")] * 2
        self.assertEqual(check_pair_cardinality(duplicate, "one_to_many"), "duplicate_edge_retained_outside_count")


if __name__ == "__main__":
    unittest.main()
