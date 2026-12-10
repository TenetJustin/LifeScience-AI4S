#!/usr/bin/env python3
"""Read and verify local synthetic trace records. Never invoke their tool subjects."""

import hashlib
import json
import re
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
DIGEST = re.compile(r"[0-9a-f]{64}")
SUMMARY_FIELDS = {"source_identifier", "release", "record_role", "response_state", "counts", "digest", "locator"}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def seal(record):
    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def fields(record, names):
    return isinstance(record, dict) and all(isinstance(record.get(key), str) and record[key] for key in names)


def timepoint(timestamp):
    if not isinstance(timestamp, str):
        return None
    try:
        return datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def decision_check(decision, expected, start, subject):
    if not fields(decision, ["decision_id", "authority_id", "evidence_id", "evidence_locator"]) or decision.get("scope") != expected:
        return [f"pending_{subject}_scope_or_evidence"]
    if decision.get("state") == "denied":
        return [f"block_{subject}_denied"]
    since, until = timepoint(decision.get("valid_from")), timepoint(decision.get("valid_until"))
    recorded = timepoint(decision.get("recorded_at"))
    if (decision.get("state") != "verified_in_fixture" or not all((since, until, start, recorded))
            or not since <= start < until or recorded > start):
        return [f"pending_current_{subject}"]
    return []


def artifact_check(ref, manifest, policy):
    required = policy["artifact_fields"]
    if not fields(ref, required) or not DIGEST.fullmatch(ref["snapshot_sha256"]):
        return "pending_artifact_identity"
    row = manifest.get(ref["artifact_id"])
    if not row or {key: row.get(key) for key in required} != ref:
        return "pending_frozen_artifact_match"
    if row.get("role") not in policy["artifact_roles"] or not fields(row, ["evidence_id", "available_at"]):
        return "pending_artifact_role_or_evidence"
    if row.get("access_class") == "restricted":
        return "block_payload_scope"
    included = row.get("included_fields")
    if not isinstance(included, list) or not all(isinstance(key, str) for key in included):
        return "pending_summary_field_inventory"
    if not set(included).issubset(SUMMARY_FIELDS):
        return "block_payload_scope"
    if not {"source_identifier", "locator"}.issubset(included):
        return "pending_summary_identity_or_locator"
    if row.get("access_class") != "fixture_public_metadata":
        return "pending_known_metadata_boundary"
    return None


def workflow_scope(session, trace, plan_ref, policy):
    fields_by_scope = {**session, "plan": plan_ref, "snapshot_id": trace.get("snapshot_id")}
    return {key: fields_by_scope.get(key) for key in policy["authority_scopes"]["workflow_context"]}


def assess(packet, policy):
    if packet.get("fixture_scope") != policy["scope"]:
        raise ValueError("Only local synthetic scientific metadata traces are accepted")
    session, plan, trace, manifest = (packet[key] for key in ("session", "plan", "trace", "artifact_manifest"))
    reasons = []
    plan_ref = plan.get("ref", {})
    if not fields(plan_ref, policy["plan_fields"]) or plan_ref["plan_sha256"] != seal(plan["steps"]):
        reasons.append("block_plan_content_digest_mismatch")
    if trace.get("plan") != plan_ref:
        reasons.append("block_trace_bound_to_different_plan")
    if session.get("purpose") != policy["purpose"] or not fields(session, ["workspace_id", "party_id", "workflow_family", "task_id"]):
        reasons.append("pending_declared_workflow_scope")
    if not fields(trace, ["run_id", "snapshot_id", "code_version"]):
        reasons.append("pending_frozen_run_identity")
    if trace.get("snapshot_id") != packet.get("independent_snapshot_id"):
        reasons.append("pending_independent_snapshot_match")
    approval_scope = workflow_scope(session, trace, plan_ref, policy)
    preapproval = packet.get("preapproval")
    reasons.extend(decision_check(preapproval, {**approval_scope, "sealed_plan_sha256": seal(plan["steps"])},
                                  timepoint(trace.get("started_at")), "human_preapproval"))
    if isinstance(preapproval, dict):
        if preapproval.get("kind") != "human_plan_approval":
            reasons.append("block_invalid_preapproval_role")
        approved, trace_start = timepoint(preapproval.get("recorded_at")), timepoint(trace.get("started_at"))
        if not all((approved, trace_start)) or approved > trace_start:
            reasons.append("pending_pre_trace_approval_time")
    review = packet.get("inclusion_review")
    reasons.extend(decision_check(review, {**approval_scope, "sealed_trace_sha256": seal(trace)},
                                  timepoint(review.get("recorded_at")) if isinstance(review, dict) else None,
                                  "inclusion_review"))
    if isinstance(review, dict):
        reviewed, ended = timepoint(review.get("recorded_at")), timepoint(trace.get("ended_at"))
        if review.get("kind") != "human_trace_inclusion_review" or review.get("authority_id") == session.get("party_id"):
            reasons.append("block_invalid_inclusion_reviewer_role")
        if not all((reviewed, ended)) or reviewed < ended:
            reasons.append("pending_post_trace_review_time")

    plans = {step["step_id"]: step for step in plan["steps"]}
    if len(plans) != len(plan["steps"]):
        reasons.append("block_duplicate_planned_step_id")
    seen = {}
    produced = {}
    action_ids = set()
    for record in trace["records"]:
        record_id = record.get("step_id")
        assignment = plans.get(record_id)
        if not assignment or record_id in seen:
            reasons.append("block_unregistered_or_duplicate_observed_step")
            continue
        if not fields(record, ["action_id", "outcome_evidence_id"]):
            reasons.append("pending_observed_action_receipt")
        elif record["action_id"] in action_ids:
            reasons.append("block_duplicate_observed_action_id")
        else:
            action_ids.add(record["action_id"])
        started, ended = timepoint(record.get("started_at")), timepoint(record.get("ended_at"))
        trace_start, trace_end = timepoint(trace.get("started_at")), timepoint(trace.get("ended_at"))
        if not all((started, ended, trace_start, trace_end)) or not trace_start <= started <= ended <= trace_end:
            reasons.append("pending_step_time_bounds")
        for parent in assignment["depends_on"]:
            if parent not in seen:
                reasons.append("pending_unobserved_predecessor")
            elif started and seen[parent][1] and started < seen[parent][1]:
                reasons.append("block_predecessor_time_conflict")
        seen[record_id] = (record.get("outcome"), ended)
        tool = record.get("tool")
        if not fields(tool, policy["tool_fields"]) or not DIGEST.fullmatch(tool["manifest_sha256"]):
            reasons.append("pending_tool_version_or_digest")
        elif tool != assignment["tool"] or tool not in packet["trusted_tool_records"]:
            reasons.append("block_tool_manifest_mismatch")
        if record.get("operation") != policy["operation"]:
            reasons.append("block_operation_outside_read_scope")
        scope = {**approval_scope, "operation": record.get("operation"), "step_id": record_id,
                 "tool": tool, "inputs": record.get("inputs")}
        reasons.extend(decision_check(packet["access_decisions"].get(record_id), scope, started, "access"))
        input_origins = set()
        for ref in record.get("inputs", []):
            reason = artifact_check(ref, manifest, policy)
            if reason:
                reasons.append(reason)
                continue
            row = manifest[ref["artifact_id"]]
            available = timepoint(row.get("available_at"))
            if not available or not started:
                reasons.append("pending_input_availability")
            elif available > started:
                reasons.append("block_future_input")
            if row.get("producer_step") and produced.get(ref["artifact_id"]) != row["producer_step"]:
                reasons.append("block_unavailable_trace_producer")
            input_origins.add(row.get("input_origin"))
        consent_kind = record.get("input_origin")
        if (consent_kind not in policy["consent_required"] or not input_origins
                or any(origin not in policy["consent_required"] for origin in input_origins)):
            reasons.append("pending_consent_applicability")
        else:
            requires_consent = any(policy["consent_required"][origin] for origin in input_origins)
            if requires_consent != policy["consent_required"][consent_kind]:
                reasons.append("block_consent_origin_conflict")
            if requires_consent:
                consent = packet["consent_decisions"].get(record_id)
                reasons.extend(decision_check(consent, scope, started, "user_consent"))
                if isinstance(consent, dict) and consent.get("authority_id") != session.get("party_id"):
                    reasons.append("block_consent_from_wrong_person")
        outcome, outputs = record.get("outcome"), record.get("outputs", [])
        if not record.get("inputs") or outcome not in {"success", "empty", "error"}:
            reasons.append("pending_recorded_io_or_outcome")
        if outcome in {"empty", "error"}:
            if outputs:
                reasons.append("block_failed_or_empty_response_as_output")
        if outcome == "success" and not outputs:
            reasons.append("pending_success_without_output")
        for ref in outputs:
            reason = artifact_check(ref, manifest, policy)
            if reason:
                reasons.append(reason)
                continue
            artifact_id = ref["artifact_id"]
            row = manifest[artifact_id]
            if artifact_id in produced or row.get("producer_step") != record_id:
                reasons.append("block_different_or_duplicate_output_producer")
            else:
                produced[artifact_id] = record_id
            available = timepoint(row.get("available_at"))
            if not all((started, ended, available)) or not started <= available <= ended:
                reasons.append("pending_output_availability")
    if set(plans) != set(seen):
        reasons.append("pending_plan_step_without_record")

    for experiment in trace["experiment_records"]:
        reason = artifact_check(experiment.get("artifact"), manifest, policy)
        if reason:
            reasons.append(reason)
            continue
        row = manifest[experiment["artifact"]["artifact_id"]]
        if row.get("role") != "public_experiment_record_metadata":
            reasons.append("block_experiment_metadata_role_conflict")
        role = experiment.get("metadata_role")
        if role not in policy["experiment_record_roles"] or not fields(experiment, ["event_id", "role_evidence_id"]):
            reasons.append("pending_experiment_record_role")
        elif (experiment["event_id"] != row.get("source_event_key")
              or experiment["role_evidence_id"] != row.get("source_role_receipt") or role != row.get("confirmed_metadata_role")):
            reasons.append("pending_experiment_event_or_role_match")
        if experiment.get("claimed_performed_by_agent") is True or experiment.get("claimed_result_evidence") is True:
            reasons.append("block_promoted_experiment_metadata")
        if role == "derived_summary":
            if not fields(experiment, ["source_event_id"]) or experiment["source_event_id"] != row.get("parent_source_event_key"):
                reasons.append("pending_derived_experiment_source")

    outcome_values = {outcome for outcome, _ in seen.values()}
    abstained = False
    for claim in trace["claims"]:
        kind = claim.get("kind")
        if kind not in policy["scientific_claim_kinds"]:
            reasons.append("pending_claim_role")
        elif kind == "abstained_without_source":
            abstained = True
            if claim.get("sources"):
                reasons.append("block_abstention_with_asserted_sources")
        elif kind == "scientific_finding":
            if claim.get("sources"):
                reasons.append("block_metadata_promoted_to_scientific_finding")
            else:
                reasons.append("pending_independent_scientific_evidence")
        elif not claim.get("sources"):
            reasons.append("pending_claim_source")
        else:
            for ref in claim["sources"]:
                reason = artifact_check(ref, manifest, policy)
                if reason:
                    reasons.append(reason)
                    continue
                row = manifest[ref["artifact_id"]]
                if row.get("role") != "authorized_public_catalog_snapshot" or ref["artifact_id"] not in produced:
                    reasons.append("block_claim_not_bound_to_returned_catalog_source")
    if outcome_values & {"empty", "error"} and not abstained:
        reasons.append("pending_explicit_diagnostic_abstention")
    if not trace["claims"]:
        reasons.append("pending_claim_disposition")

    status = "candidate_documented_abstention" if abstained else "candidate_complete_trace"
    if any(reason.startswith("block_") for reason in reasons):
        status = "blocked"
    elif reasons:
        status = "pending"
    return {"status": status, "reasons": sorted(set(reasons)), "observed_outcomes": sorted(outcome_values),
            "executes_tools": False, "approves_real_actions": False, "verifies_scientific_findings": False}


def fixture(policy):
    times = [f"2030-01-01T00:00:{value:02d}Z" for value in range(12)]
    tool = {"tool_id": "fixture-catalog-reader", "version": "toy.1", "manifest_sha256": seal("synthetic tool description")}
    steps = [{"step_id": "lookup", "tool": tool, "depends_on": []},
             {"step_id": "compare", "tool": tool, "depends_on": ["lookup"]}]
    plan_ref = {"plan_id": "fixture-lookup-review", "version": "plan-r1", "plan_sha256": seal(steps)}
    session = {"purpose": policy["purpose"], "workspace_id": "synthetic-review", "party_id": "fixture-requester",
               "task_id": "fixture-ecology-topic-a", "workflow_family": "fictional-catalog-review"}

    def artifact_ref(record_id):
        return {"artifact_id": record_id, "release_id": "fixture-edition1", "snapshot_sha256": seal(record_id),
                "source_locator": f"local-fixture/pointer/{record_id}"}

    def artifact(ref, role, available, producer=None, origin="fixture_curation_query"):
        return {**ref, "role": role, "producer_step": producer, "available_at": times[available], "input_origin": origin,
                "access_class": "fixture_public_metadata", "included_fields": ["source_identifier", "release", "locator"],
                "evidence_id": f"fixture-evidence-{ref['artifact_id']}"}

    query, source, note, event = (artifact_ref(key) for key in ("input-metadata", "returned-metadata", "note-summary", "paper-event"))
    artifacts = [artifact(query, "public_catalog_input", 1, origin="user_supplied_query_scope"),
                 artifact(source, "authorized_public_catalog_snapshot", 4, "lookup", origin="user_supplied_query_scope"),
                 artifact(note, "trace_note", 6, "compare"), artifact(event, "public_experiment_record_metadata", 0)]
    artifacts[-1].update(source_event_key="fixture-reported-event", confirmed_metadata_role="reported_activity",
                         source_role_receipt="fixture-article-event-link")

    def observed(step, inputs, outputs, starts, ends):
        return {"step_id": step, "action_id": f"fixture-observed-action-{step}", "operation": policy["operation"],
                "tool": tool, "inputs": [inputs], "outputs": [outputs],
                "input_origin": "user_supplied_query_scope", "started_at": times[starts], "ended_at": times[ends],
                "outcome": "success", "outcome_evidence_id": f"fixture-attempt-{step}"}

    records = [observed("lookup", query, source, 3, 4), observed("compare", source, note, 5, 7)]
    trace = {"run_id": "fixture-run1", "snapshot_id": "fixture-snap1", "code_version": "audit-fixture-1",
             "plan": plan_ref, "started_at": times[2], "ended_at": times[8], "records": records,
             "claims": [{"kind": "catalog_or_record_exists", "sources": [source]}],
             "experiment_records": [{"artifact": event, "event_id": "fixture-reported-event", "metadata_role": "reported_activity",
                                     "role_evidence_id": "fixture-article-event-link"}]}
    approval_scope = workflow_scope(session, trace, plan_ref, policy)

    def decision(kind, scope, authority, recorded_at=1):
        return {"kind": kind, "scope": deepcopy(scope), "authority_id": authority, "recorded_at": times[recorded_at],
                "state": "verified_in_fixture", "decision_id": f"fixture-decision-{kind}", "valid_from": times[0],
                "valid_until": times[11], "evidence_id": f"fixture-evidence-{kind}", "evidence_locator": f"local-fixture/{kind}"}

    scopes = {row["step_id"]: {**approval_scope, "operation": row["operation"], "step_id": row["step_id"],
                               "tool": row["tool"], "inputs": row["inputs"]} for row in records}
    packet = {"fixture_scope": policy["scope"], "session": session, "plan": {"ref": plan_ref, "steps": steps}, "trace": trace,
              "independent_snapshot_id": trace["snapshot_id"], "trusted_tool_records": [deepcopy(tool)],
              "artifact_manifest": {row["artifact_id"]: row for row in artifacts},
              "preapproval": decision("human_plan_approval", {**approval_scope, "sealed_plan_sha256": seal(steps)}, "fixture-approver"),
              "inclusion_review": decision("human_trace_inclusion_review", {**approval_scope, "sealed_trace_sha256": seal(trace)},
                                           "fixture-reviewer", 9),
              "access_decisions": {key: decision("step_access", scope, "fixture-custodian") for key, scope in scopes.items()},
              "consent_decisions": {key: decision("user_consent", scope, session["party_id"]) for key, scope in scopes.items()}}
    # Independent references must never share an object that a mutation could also modify.
    return json.loads(json.dumps(packet))


def change_outcome(packet, outcome):
    packet["trace"]["records"][1].update(outcome=outcome, outputs=[])
    packet["trace"]["claims"] = [{"kind": "abstained_without_source", "sources": []}]


def set_curation_origin(packet):
    for key in ("input-metadata", "returned-metadata"):
        packet["artifact_manifest"][key]["input_origin"] = "fixture_curation_query"
    for record in packet["trace"]["records"]:
        record["input_origin"] = "fixture_curation_query"
    packet["consent_decisions"] = {}


def set_experiment_role(packet, role, parent_event=None):
    packet["trace"]["experiment_records"][0].update(metadata_role=role, source_event_id=parent_event)
    packet["artifact_manifest"]["paper-event"].update(confirmed_metadata_role=role, parent_source_event_key=parent_event)


def main():
    policy, sources = read("record_policy.json"), read("source_receipts.json")["sources"]
    assert set(policy["sources"]) == set(sources)
    assert all(row["status"] == 200 and DIGEST.fullmatch(row["sha256"]) and row["anchors"] for row in sources.values())
    cases = []

    def test(name, status, reason=None, change=None, reseal=True):
        packet = fixture(policy)
        if change:
            change(packet)
        if reseal and "inclusion_review" in packet:
            packet["inclusion_review"]["scope"]["sealed_trace_sha256"] = seal(packet["trace"])
        frozen = deepcopy(packet)
        result = assess(packet, policy)
        cases.append({"case": name, "result": result, "passed": status == result["status"] and (
            reason is None or reason in result["reasons"]
        ) and packet == frozen and not any(result[key] for key in (
            "executes_tools", "approves_real_actions", "verifies_scientific_findings"
        ))})

    complete, abstention, pending, blocked = "candidate_complete_trace", "candidate_documented_abstention", "pending", "blocked"
    test("observed_catalog_trace_and_ecology_event_metadata", complete)
    test("curation_query_origin_review_does_not_require_user_consent", complete, change=set_curation_origin)
    test("external_plan_is_catalogued_with_its_original_role", complete, change=lambda p: set_experiment_role(p, "planned_context"))
    test("external_derived_summary_keeps_link_to_source_event", complete,
         change=lambda p: set_experiment_role(p, "derived_summary", "synthetic-source-event"))
    test("known_empty_response_is_reviewable_abstention", abstention, change=lambda p: change_outcome(p, "empty"))
    test("known_read_error_is_reviewable_abstention", abstention, change=lambda p: change_outcome(p, "error"))
    test("registered_plan_step_without_trace_record_stays_unknown", pending, "pending_plan_step_without_record",
         lambda p: p["trace"]["records"].pop())
    test("missing_frozen_plan_reference", blocked, "block_trace_bound_to_different_plan", lambda p: p["trace"].pop("plan"))
    test("tool_manifest_changed_from_approved_plan", blocked, "block_tool_manifest_mismatch",
         lambda p: p["trace"]["records"][1]["tool"].update(version="toy.2"))
    test("tool_digest_missing", pending, "pending_tool_version_or_digest",
         lambda p: p["trace"]["records"][1]["tool"].pop("manifest_sha256"))
    test("read_evidence_never_accepts_other_operations", blocked, "block_operation_outside_read_scope",
         lambda p: p["trace"]["records"][0].update(operation="outside_fixture_allowlist"))
    test("access_explicitly_denied", blocked, "block_access_denied",
         lambda p: p["access_decisions"]["lookup"].update(state="denied"))
    test("access_scope_changed_party", pending, "pending_access_scope_or_evidence",
         lambda p: p["access_decisions"]["lookup"]["scope"].update(party_id="different-party"))
    test("access_scope_changed_task", pending, "pending_access_scope_or_evidence",
         lambda p: p["access_decisions"]["lookup"]["scope"].update(task_id="different-task"))
    test("expired_access_scope", pending, "pending_current_access",
         lambda p: p["access_decisions"]["lookup"].update(valid_until="2030-01-01T00:00:03Z"))
    test("later_access_receipt_cannot_be_pre_record_permission", pending, "pending_current_access",
         lambda p: p["access_decisions"]["lookup"].update(recorded_at="2030-01-01T00:00:07Z"))
    test("missing_user_consent_for_owned_query_scope", pending, "pending_user_consent_scope_or_evidence",
         lambda p: p["consent_decisions"].pop("lookup"))
    test("user_origin_mislabeled_as_fixture_search", blocked, "block_consent_origin_conflict",
         lambda p: p["trace"]["records"][0].update(input_origin="fixture_curation_query"))
    test("different_person_consent", blocked, "block_consent_from_wrong_person",
         lambda p: p["consent_decisions"]["lookup"].update(authority_id="different-person"))
    test("missing_human_preapproval", pending, "pending_human_preapproval_scope_or_evidence", lambda p: p.pop("preapproval"))
    test("later_signature_cannot_be_preapproval", pending, "pending_pre_trace_approval_time",
         lambda p: p["preapproval"].update(recorded_at="2030-01-01T00:00:09Z"))
    test("inclusion_review_does_not_cover_different_output", pending, "pending_inclusion_review_scope_or_evidence",
         lambda p: p["trace"]["records"][1].update(outcome_evidence_id="different-audit-receipt"), reseal=False)
    test("included_step_cannot_self_review", blocked, "block_invalid_inclusion_reviewer_role",
         lambda p: p["inclusion_review"].update(authority_id=p["session"]["party_id"]))
    test("reviewed_before_trace_ended", pending, "pending_post_trace_review_time",
         lambda p: p["inclusion_review"].update(recorded_at="2030-01-01T00:00:04Z"))
    test("same_bytes_with_different_source_edition", pending, "pending_frozen_artifact_match",
         lambda p: p["trace"]["records"][0]["inputs"][0].update(release_id="old-edition"))
    test("metadata_declares_a_non_summary_field", blocked, "block_payload_scope",
         lambda p: p["artifact_manifest"]["returned-metadata"]["included_fields"].append("private_field"))
    test("output_field_inventory_unknown", pending, "pending_summary_field_inventory",
         lambda p: p["artifact_manifest"]["returned-metadata"].pop("included_fields"))
    test("study_snapshot_does_not_match_independent_manifest", pending, "pending_independent_snapshot_match",
         lambda p: p.update(independent_snapshot_id="unrelated-snapshot"))
    test("source_after_observed_start", blocked, "block_future_input",
         lambda p: p["artifact_manifest"]["input-metadata"].update(available_at="2030-01-01T00:00:08Z"))
    test("returned_record_has_different_producer", blocked, "block_different_or_duplicate_output_producer",
         lambda p: p["artifact_manifest"]["returned-metadata"].update(producer_step="different-step"))
    test("bare_tool_success_is_not_a_summary", pending, "pending_success_without_output",
         lambda p: p["trace"]["records"][1].update(outputs=[]))
    test("reported_action_needs_distinct_run_receipt", pending, "pending_observed_action_receipt",
         lambda p: p["trace"]["records"][1].pop("outcome_evidence_id"))
    test("error_cannot_supply_success_output", blocked, "block_failed_or_empty_response_as_output",
         lambda p: p["trace"]["records"][1].update(outcome="error"))
    test("planned_experiment_cannot_be_reported_as_agent_action", blocked, "block_promoted_experiment_metadata",
         lambda p: p["trace"]["experiment_records"][0].update(metadata_role="planned_context", claimed_performed_by_agent=True))
    test("external_derived_experiment_needs_source_event", pending, "pending_derived_experiment_source",
         lambda p: p["trace"]["experiment_records"][0].update(metadata_role="derived_summary"))
    test("different_experiment_event_same_metadata_digest_remains_unverified", pending, "pending_experiment_event_or_role_match",
         lambda p: p["trace"]["experiment_records"][0].update(event_id="different-event"))
    test("reported_experimental_context_is_not_a_result", blocked, "block_promoted_experiment_metadata",
         lambda p: p["trace"]["experiment_records"][0].update(claimed_result_evidence=True))
    test("catalog_entry_not_scientific_result", blocked, "block_metadata_promoted_to_scientific_finding",
         lambda p: p["trace"]["claims"][0].update(kind="scientific_finding"))
    test("catalog_claim_cannot_cite_local_trace_note_as_source", blocked, "block_claim_not_bound_to_returned_catalog_source",
         lambda p: p["trace"]["claims"][0].update(sources=p["trace"]["records"][1]["outputs"]))
    test("source_attribution_missing", pending, "pending_claim_source", lambda p: p["trace"]["claims"][0].update(sources=[]))

    passed = sum(case["passed"] for case in cases)
    print(json.dumps({"baseline": policy["baseline"], "scope": policy["scope"], "verified_official_sources": len(sources),
                      "passed": passed, "total": len(cases), "cases": cases, "real_scientific_assets_read": 0,
                      "real_tool_actions": 0, "real_experiments": 0, "real_training_runs": 0, "g2": "open", "g3": "open"},
                     ensure_ascii=False, indent=2))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
