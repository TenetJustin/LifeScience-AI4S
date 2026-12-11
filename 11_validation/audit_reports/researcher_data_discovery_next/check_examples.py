#!/usr/bin/env python3
"""Synthetic discovery replay. This does not query or authorize any asset."""
import unittest


def review_result(intent, record):
    if record["kind"] != intent["result_kind"]:
        return {"selection": "related_different_level", "reuse": "not_evaluated"}
    if record.get("observation_unit") != intent["observation_unit"]:
        return {"selection": "scientific_unit_unresolved_or_mismatched", "reuse": "not_evaluated"}
    if not record.get("version_verified") or not record.get("provenance_locator"):
        return {"selection": "version_or_provenance_pending", "reuse": "metadata_only"}
    if record.get("withdrawn_or_superseded"):
        return {"selection": "historical_or_update_review", "reuse": "metadata_only"}
    if intent["result_kind"] == "evidence_passage":
        if not record.get("review_scope_supported"):
            return {"selection": "insufficient_evidence", "reuse": "metadata_only"}
        if not record.get("reuse_rights"):
            return {"selection": "candidate_evidence", "reuse": "rights_pending"}
        return {"selection": "candidate_evidence", "reuse": "ready_for_scope_review"}
    if record.get("access_state") == "credentialed":
        return {"selection": "candidate_metadata", "reuse": "credentialed_workflow"}
    if not record.get("reuse_rights"):
        return {"selection": "candidate_metadata", "reuse": "rights_pending"}
    if not record.get("payload_hash_verified"):
        return {"selection": "candidate_metadata", "reuse": "actual_payload_unverified"}
    return {"selection": "candidate_release", "reuse": "ready_for_scope_review"}


def read_sampling_endpoint(observation, effort_verified):
    if observation == "absent" and effort_verified:
        return "bounded_negative_observation"
    if observation is None or observation == "absent":
        return "unknown_or_unobserved_in_scope"
    return "bounded_reported_observation"


def distinct_study_origins(origins):
    return len({origin for origin in origins if origin})


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.intent = {"result_kind": "dataset_release", "observation_unit": "survey_event"}
        self.record = {"kind": "dataset_release", "observation_unit": "survey_event",
                       "version_verified": True, "provenance_locator": "release/r1/field",
                       "access_state": "public", "reuse_rights": True, "payload_hash_verified": True}

    def test_catalogue_is_related_but_not_an_eligible_release(self):
        linked = dict(self.record, kind="catalogue_page")
        self.assertEqual(review_result(self.intent, linked)["selection"], "related_different_level")

    def test_occurrence_and_event_are_not_equivalent_observations(self):
        occurrence = dict(self.record, observation_unit="taxon_occurrence")
        self.assertEqual(review_result(self.intent, occurrence)["selection"],
                         "scientific_unit_unresolved_or_mismatched")

    def test_doi_alone_does_not_resolve_file_version(self):
        current = dict(self.record, version_verified=False, doi="example:synthetic")
        self.assertEqual(review_result(self.intent, current)["reuse"], "metadata_only")

    def test_retrieved_result_without_source_locator_stays_pending(self):
        self.assertEqual(review_result(self.intent, dict(self.record, provenance_locator=None))["selection"],
                         "version_or_provenance_pending")

    def test_old_release_stays_queryable_but_does_not_supply_current_result(self):
        stale = dict(self.record, withdrawn_or_superseded=True)
        self.assertEqual(review_result(self.intent, stale)["selection"], "historical_or_update_review")

    def test_credentialed_landing_page_does_not_grant_use(self):
        gated = dict(self.record, access_state="credentialed")
        self.assertEqual(review_result(self.intent, gated)["reuse"], "credentialed_workflow")

    def test_visible_license_does_not_verify_payload(self):
        known_license = dict(self.record, payload_hash_verified=False)
        self.assertEqual(review_result(self.intent, known_license)["reuse"], "actual_payload_unverified")

    def test_reuse_rights_remain_independent_from_access(self):
        unknown_rights = dict(self.record, reuse_rights=False)
        self.assertEqual(review_result(self.intent, unknown_rights)["reuse"], "rights_pending")

    def test_exact_evidence_passage_still_needs_scientific_scope(self):
        search = {"result_kind": "evidence_passage", "observation_unit": "intervention_study"}
        paper = dict(self.record, kind="evidence_passage", observation_unit="intervention_study",
                     review_scope_supported=False)
        self.assertEqual(review_result(search, paper)["selection"], "insufficient_evidence")

    def test_survey_without_sample_effort_does_not_prove_absence(self):
        self.assertEqual(read_sampling_endpoint("absent", False), "unknown_or_unobserved_in_scope")
        self.assertEqual(read_sampling_endpoint("absent", True), "bounded_negative_observation")

    def test_origin_dedup_and_fully_documented_synthetic_case(self):
        self.assertEqual(distinct_study_origins(["study-a", "study-a", "study-b", None]), 2)
        self.assertEqual(review_result(self.intent, self.record)["reuse"], "ready_for_scope_review")


if __name__ == "__main__":
    unittest.main()
