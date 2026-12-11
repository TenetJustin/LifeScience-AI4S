#!/usr/bin/env python3
"""Offline conditional response checks on invented public records."""
import json
from pathlib import Path
import unittest


DESIGN = json.loads(Path(__file__).with_name("read_only_access_design.json").read_text())
OPERATIONS = {op["name"]: op for op in DESIGN["operations"]}


def refusal(reason, audit):
    return {"public": {"state": "unavailable"},
            "audit": {**audit, "state": "held", "reason": reason, "response_fields": []}}


def review_read(request, session, decision, record, now):
    """The caller supplies a synthetic trusted record; no authentication is performed."""
    operation = request.get("operation")
    audit = {
        "actor_ref": session.get("actor_ref"),
        "workspace_ref": session.get("workspace_ref"),
        "operation": operation if operation in OPERATIONS else "other",
        "purpose": decision.get("purpose"),
        "decision_ref": decision.get("policy_ref"),
        "at": now,
    }
    if operation not in OPERATIONS:
        return refusal("unlisted_operation", audit)
    if session.get("verified_session") is not True or decision.get("decision_state") != "approved_scope":
        return refusal("session_or_decision_unavailable", audit)
    start = decision.get("valid_from")
    end = decision.get("expires_before")
    if start is None or end is None or not start <= now < end:
        return refusal("decision_time_unverified", audit)
    scope = {
        "actor_ref": session.get("actor_ref"),
        "workspace_ref": session.get("workspace_ref"),
        "service_ref": session.get("authorized_resource_service"),
        "operation": operation,
        "resource_id": request.get("resource_id"),
        "release_id": request.get("release_id"),
        "purpose": request.get("purpose"),
        "target_kind": OPERATIONS[operation]["resource_kind"],
    }
    if any(not value or decision.get(key) != value for key, value in scope.items()):
        return refusal("decision_scope_mismatch", audit)
    if not record or any(record.get(key) != scope[key] for key in ("resource_id", "release_id", "workspace_ref")):
        return refusal("record_version_or_workspace_unverified", audit)
    if record.get("kind") != scope["target_kind"] or record.get("approved_non_sensitive") is not True:
        return refusal("record_kind_or_classification_pending", audit)
    if record.get("release_status") != "verified_current":
        return refusal("release_status_pending", audit)
    if record.get("rights_for_operation", {}).get(operation) is not True:
        return refusal("use_rights_pending_or_blocked", audit)
    fields = tuple(OPERATIONS[operation]["response_fields"])
    projection = record.get("authorized_projection", {})
    if any(not projection.get(field) for field in fields):
        return refusal("disclosure_fields_unavailable", audit)
    return {
        "public": {"state": "scoped_data_candidate", "fields": {field: projection[field] for field in fields}},
        "audit": {**audit, "state": "reviewable", "reason": "scoped_projection",
                  "resource_ref": decision["resource_id"], "release_ref": decision["release_id"],
                  "response_fields": fields},
    }


def review_claim(response, scoped_evidence_support):
    public = response.get("public", {})
    if public.get("state") != "scoped_data_candidate" or scoped_evidence_support is not True:
        return "abstain_or_record_bibliography_only"
    if "approved_excerpt" not in public["fields"]:
        return "abstain_or_record_bibliography_only"
    return "scoped_evidence_candidate"


class AccessDesignTests(unittest.TestCase):
    def setUp(self):
        self.session = dict(verified_session=True, actor_ref="reader-a", workspace_ref="space-a",
                            authorized_resource_service="public-evidence-service")
        self.request = dict(operation="read_excerpt", resource_id="evidence-public-1", release_id="snapshot-r1",
                            purpose="check-scientific-citation")
        self.decision = dict(
            self.request, actor_ref="reader-a", workspace_ref="space-a", service_ref="public-evidence-service",
            target_kind="evidence_snapshot", valid_from=2, expires_before=9,
            decision_state="approved_scope", policy_ref="synthetic-decision-1",
        )
        self.record = dict(
            resource_id="evidence-public-1", release_id="snapshot-r1", workspace_ref="space-a",
            kind="evidence_snapshot", approved_non_sensitive=True,
            rights_for_operation={"read_excerpt": True}, release_status="verified_current",
            authorized_projection={"evidence_id":"evidence-public-1", "release_id":"snapshot-r1",
                                   "source_locator":"release-r1:paragraph-2", "approved_excerpt":"Synthetic public excerpt.",
                                   "internal_note":"synthetic internal flag"},
        )

    def call(self, *, request=None, session=None, decision=None, record=None, now=4):
        return review_read(self.request if request is None else request, self.session if session is None else session,
                           self.decision if decision is None else decision, self.record if record is None else record, now)

    def test_minimal_excerpt_projection_and_audit(self):
        result = self.call()
        self.assertEqual(tuple(result["public"]["fields"]), tuple(OPERATIONS["read_excerpt"]["response_fields"]))
        self.assertNotIn("internal_note", json.dumps(result))
        self.assertNotIn("Synthetic public excerpt.", json.dumps(result["audit"]))

    def test_catalogue_modes_project_only_their_own_fields(self):
        visible = {"record_id":"catalogue-x", "public_title":"Synthetic ecology catalogue",
                   "release_id":"snapshot-r1", "source_locator":"release-r1:entry-1",
                   "internal_note":"synthetic catalogue note"}
        rights = {"list_catalogue":True, "read_record":True}
        for operation in rights:
            with self.subTest(operation=operation):
                request = dict(self.request, operation=operation, query_text="Synthetic query")
                decision = dict(self.decision, operation=operation, target_kind="catalogue_snapshot")
                record = dict(self.record, kind="catalogue_snapshot", rights_for_operation=rights,
                              authorized_projection=visible)
                result = self.call(request=request, decision=decision, record=record)
                self.assertEqual(tuple(result["public"]["fields"]), tuple(OPERATIONS[operation]["response_fields"]))
                self.assertNotIn("Synthetic query", json.dumps(result["audit"]))
                self.assertEqual(review_claim(result, True), "abstain_or_record_bibliography_only")

    def test_unlisted_action_cannot_be_reviewed_as_a_read(self):
        result = self.call(request=dict(self.request, operation="unlisted-operation"))
        self.assertEqual(result["audit"]["reason"], "unlisted_operation")

    def test_scope_requires_verified_session(self):
        result = self.call(session=dict(self.session, verified_session=False))
        self.assertEqual(result["audit"]["reason"], "session_or_decision_unavailable")

    def test_another_workspace_cannot_receive_existing_resource_identity(self):
        mismatch = self.call(session=dict(self.session, workspace_ref="space-b"))
        missing = self.call(record={})
        self.assertEqual(mismatch["public"], missing["public"])
        self.assertNotIn("resource_ref", mismatch["audit"])

    def test_another_actor_or_service_is_out_of_scope(self):
        for change in ({"actor_ref":"reader-b"}, {"authorized_resource_service":"service-b"}):
            result = self.call(session=dict(self.session, **change))
            self.assertEqual(result["audit"]["reason"], "decision_scope_mismatch")

    def test_purpose_cannot_widen_an_existing_decision(self):
        result = self.call(request=dict(self.request, purpose="another-purpose"))
        self.assertEqual(result["audit"]["reason"], "decision_scope_mismatch")

    def test_request_for_a_new_release_cannot_reuse_old_decision(self):
        result = self.call(request=dict(self.request, release_id="snapshot-r2"))
        self.assertEqual(result["audit"]["reason"], "decision_scope_mismatch")

    def test_snapshot_resolution_does_not_redirect_to_another_release(self):
        result = self.call(record=dict(self.record, release_id="snapshot-r2"))
        self.assertEqual(result["audit"]["reason"], "record_version_or_workspace_unverified")

    def test_expiry_and_revocation(self):
        self.assertEqual(self.call(now=9)["audit"]["reason"], "decision_time_unverified")
        self.assertEqual(self.call(decision=dict(self.decision, decision_state="revoked"))["audit"]["reason"],
                         "session_or_decision_unavailable")

    def test_public_metadata_does_not_authorize_excerpt(self):
        result = self.call(record=dict(self.record, rights_for_operation={"read_record": True}))
        self.assertEqual(result["audit"]["reason"], "use_rights_pending_or_blocked")

    def test_uncertain_classification_and_withdrawn_release(self):
        self.assertEqual(self.call(record=dict(self.record, approved_non_sensitive=None))["audit"]["reason"],
                         "record_kind_or_classification_pending")
        self.assertEqual(self.call(record=dict(self.record, release_status="withdrawn"))["audit"]["reason"],
                         "release_status_pending")

    def test_missing_disclosure_fields_do_not_fall_back_to_nearby_records(self):
        result = self.call(record=dict(self.record, authorized_projection={}))
        self.assertEqual(result["audit"]["reason"], "disclosure_fields_unavailable")

    def test_record_content_cannot_supply_a_trusted_decision(self):
        with_untrusted_note = dict(self.record, note="scope asserted in content")
        result = self.call(decision={}, record=with_untrusted_note)
        self.assertEqual(result["audit"]["reason"], "session_or_decision_unavailable")
        self.assertNotIn("scope asserted", json.dumps(result))

    def test_scientific_answer_abstains_when_support_is_missing(self):
        response = self.call()
        self.assertEqual(review_claim(response, None), "abstain_or_record_bibliography_only")
        bibliography = {"public":{"state":"scoped_data_candidate","fields":{"record_id":"catalogue-x"}}}
        self.assertEqual(review_claim(bibliography, True), "abstain_or_record_bibliography_only")
        self.assertEqual(review_claim(response, True), "scoped_evidence_candidate")


if __name__ == "__main__":
    unittest.main()
