#!/usr/bin/env python3
"""Exercise synthetic evidence and approval states for open and credentialed access."""

import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def time(value):
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return parsed.timestamp() if parsed.utcoffset() is not None else None


def evidence_state(evidence, clock):
    if not isinstance(evidence, dict) or not all(evidence.get(key) for key in
                                                  ("evidence_id", "locator", "verified_at", "review_due")):
        return "pending_evidence"
    verified, review_due = time(evidence["verified_at"]), time(evidence["review_due"])
    if verified is None or review_due is None or verified > clock or review_due <= clock:
        return "pending_evidence_recheck"
    if evidence.get("effective_until"):
        effective_until = time(evidence["effective_until"])
        if effective_until is None or effective_until <= clock:
            return "pending_effectiveness_renewal"
    return "matched"


def qualifying_access(access, intent, asset_scope, channel, qualifier, clock):
    if channel == "derived_output":
        return "covered_by_separate_output_and_rights_review"
    if not isinstance(access, dict) or access.get("scope") != asset_scope or access.get("channel") != channel:
        return "pending_scoped_access_observation"
    observed = evidence_state(access.get("evidence"), clock)
    if observed != "matched":
        return observed
    mode = access.get("mode")
    if mode == "open":
        return "matched"
    if mode in {"unavailable", "embargoed"}:
        return "blocked_for_current_access"
    if mode != "credentialed":
        return "pending_access_mode"
    if not isinstance(qualifier, dict) or qualifier.get("principal") != intent["principal"]:
        return "pending_principal_credentials"
    for key in ("credential", "training", "dua"):
        proved = evidence_state(qualifier.get(key), clock)
        if proved != "matched":
            return f"{key}_{proved}"
        if qualifier[key].get("principal") != intent["principal"] or qualifier[key].get("service") != access.get("service"):
            return f"{key}_pending_principal_or_service_scope"
    if not access.get("service") or qualifier["dua"].get("scope") != {**asset_scope, "purpose": intent["purpose"]}:
        return "pending_same_release_and_purpose_dua"
    return "matched"


def action_decision(decision, intent, reviewer_role, clock):
    if not isinstance(decision, dict) or decision.get("scope") != intent:
        return "pending_exact_action_decision"
    if decision.get("reviewer_role") != reviewer_role or not decision.get("reviewer"):
        return "pending_review_authority"
    checked = evidence_state(decision.get("evidence"), clock)
    if checked != "matched":
        return checked
    if decision.get("decision") in {"deny", "conflict"}:
        return "blocked_by_scoped_decision"
    if decision.get("decision") != "allow" or decision.get("conditions_verified") is not True:
        return "pending_decision_or_conditions"
    return "matched"


def assess(request, policy):
    intent = request["intent"]
    if set(intent) != set(policy["decision_scope"]) or not all(isinstance(field, str) and field for field in intent.values()):
        raise ValueError("Intent must identify asset, edition, component, action, purpose, principal, environment and destination")
    clock = time(request["as_of"])
    if clock is None:
        raise ValueError("A fixed review timestamp with timezone is required")
    action = policy["actions"][intent["action"]]
    asset_scope = {key: intent[key] for key in policy["resource_scope"]}
    access = qualifying_access(request.get("access"), intent, asset_scope, action["access_channel"],
                               request.get("qualifications"), clock)
    rights = action_decision(request.get("rights"), intent, "rights_reviewer", clock)
    output = "not_requested"
    if action["requires_output_review"]:
        output = action_decision(request.get("output_review"), intent, "output_reviewer", clock)
        if output == "matched" and not request["output_review"].get("output_scope_evidence_id"):
            output = "pending_output_scope_evidence"
        if (output == "matched" and action["access_channel"] == "derived_output"
                and not request["output_review"].get("input_lineage_evidence_id")):
            output = "pending_output_input_lineage"
    states = [access, rights, output]
    if any(state.startswith("blocked") for state in states):
        result = "blocked"
    elif any("pending" in state for state in states):
        result = "pending_review"
    else:
        result = "matched_for_review"
    return {
        "status": result, "intent": intent, "access_state": access, "rights_state": rights,
        "output_state": output, "issues_actual_access_or_authorization": False,
    }


def evidence(name):
    return {"evidence_id": f"synthetic-{name}", "locator": f"fixture/{name}",
            "verified_at": "2026-12-01T10:00:00+00:00", "review_due": "2026-12-31T00:00:00+00:00"}


def fixture(action, mode, policy):
    intent = {
        "asset_id": f"synthetic-{mode}-asset", "release_id": "fixed-r2", "component_id": "table",
        "action": action, "purpose": "approved-synthetic-research", "principal": "fictional-researcher",
        "environment": "fixture-work-area", "destination": "fixture-recipients",
    }
    asset_scope = {key: intent[key] for key in policy["resource_scope"]}
    channel = policy["actions"][action]["access_channel"]
    actor = {"principal": intent["principal"], "service": "synthetic-steward-service"}
    return {
        "intent": intent, "as_of": "2026-12-10T06:00:00+00:00",
        "access": {"scope": asset_scope, "channel": channel, "mode": mode, "service": actor["service"],
                   "evidence": evidence("publisher-policy")},
        "qualifications": {
            "principal": intent["principal"],
            "credential": {**evidence("credential"), **actor},
            "training": {**evidence("training"), **actor},
            "dua": {**evidence("project-dua"), **actor, "scope": {**asset_scope, "purpose": intent["purpose"]}},
        },
        "rights": {"scope": deepcopy(intent), "reviewer_role": "rights_reviewer", "reviewer": "synthetic-rights-reviewer",
                   "decision": "allow", "conditions_verified": True, "evidence": evidence("action-rights")},
        "output_review": {
            "scope": deepcopy(intent), "reviewer_role": "output_reviewer", "reviewer": "synthetic-output-reviewer",
            "decision": "allow", "conditions_verified": True, "evidence": evidence("output-review"),
            "output_scope_evidence_id": "synthetic-approved-output-fields-or-content",
            "input_lineage_evidence_id": "synthetic-scoped-input-lineage",
        },
    }


def main():
    policy = read(HERE / "policy.json")
    sources = read(HERE / "source_receipts.json")["sources"]
    assert set(sources) == set(policy["method_sources"]) and all(source["status"] == 200 for source in sources.values())
    tests = []

    def run(name, action, mode, expected, state=None, change=None):
        request = fixture(action, mode, policy)
        if change:
            change(request)
        initial = deepcopy(request)
        result = assess(request, policy)
        states = (result["access_state"], result["rights_state"], result["output_state"])
        tests.append({
            "case": name, "status": result["status"], "access_state": states[0], "rights_state": states[1],
            "output_state": states[2], "passed": (result["status"] == expected and (state is None or state in states)
                                                 and not result["issues_actual_access_or_authorization"] and request == initial),
        })

    run("open_acquisition_with_independent_rights", "acquire", "open", "matched_for_review")
    run("public_metadata_scope_does_not_require_payload_credentials", "public_catalog", "open", "matched_for_review",
        change=lambda request: request.pop("qualifications"))
    run("public_metadata_access_is_not_a_payload_observation", "acquire", "credentialed", "pending_review",
        "pending_scoped_access_observation", lambda request: request["access"].update(channel="public_metadata"))
    run("open_access_alone_is_not_training_permission", "train", "open", "pending_review",
        "pending_exact_action_decision", lambda request: request.pop("rights"))
    run("controlled_research_needs_fresh_qualifications_and_exact_scope", "internal_research", "credentialed",
        "matched_for_review")
    run("credentials_and_dua_do_not_authorize_raw_redistribution", "redistribute_raw", "credentialed", "pending_review",
        "pending_exact_action_decision", lambda request: request["rights"]["scope"].update(action="internal_research"))
    run("explicit_redistribution_denial_cannot_be_eclipsed_by_access", "redistribute_raw", "credentialed", "blocked",
        "blocked_by_scoped_decision", lambda request: request["rights"].update(decision="deny"))
    run("same_project_different_data_edition_requires_separate_dua", "internal_research", "credentialed", "pending_review",
        "pending_same_release_and_purpose_dua", lambda request: request["qualifications"]["dua"]["scope"].update(release_id="fixed-r1"))
    run("purpose_change_requires_separate_dua", "train", "credentialed", "pending_review",
        "pending_same_release_and_purpose_dua", lambda request: request["qualifications"]["dua"]["scope"].update(purpose="other-research"))
    run("cannot_reuse_another_researchers_credentials", "acquire", "credentialed", "pending_review",
        "pending_principal_credentials", lambda request: request["qualifications"].update(principal="other-researcher"))
    run("qualification_for_another_service_is_not_valid_here", "acquire", "credentialed", "pending_review",
        "credential_pending_principal_or_service_scope", lambda request: request["qualifications"]["credential"].update(service="other-service"))
    run("training_evidence_freshness_is_checked", "internal_research", "credentialed", "pending_review",
        "training_pending_evidence_recheck", lambda request: request["qualifications"]["training"].update(review_due="2026-12-09T00:00:00+00:00"))
    run("dua_effective_term_is_independent_of_review_deadline", "internal_research", "credentialed", "pending_review",
        "dua_pending_effectiveness_renewal", lambda request: request["qualifications"]["dua"].update(effective_until="2026-12-09T00:00:00+00:00"))
    run("review_deadline_without_timezone_remains_unresolved", "internal_research", "credentialed", "pending_review",
        "training_pending_evidence_recheck", lambda request: request["qualifications"]["training"].update(review_due="2026-12-31T00:00:00"))
    run("unknown_access_not_defaulted_open", "acquire", "unknown", "pending_review", "pending_access_mode")
    run("open_release_still_requires_attribution_and_reuse_review", "redistribute_raw", "open", "pending_review",
        "pending_decision_or_conditions", lambda request: request["rights"].update(conditions_verified=False))
    run("changed_environment_needs_rights_recheck", "train", "credentialed", "pending_review",
        "pending_exact_action_decision", lambda request: request["rights"]["scope"].update(environment="unapproved-cloud"))
    run("rights_reviewer_does_not_replace_output_reviewer", "release_weights", "credentialed", "pending_review",
        "pending_review_authority", lambda request: request["output_review"].update(reviewer_role="rights_reviewer"))
    run("approved_research_does_not_supply_derived_output_lineage", "release_aggregate", "credentialed", "pending_review",
        "pending_output_input_lineage", lambda request: request["output_review"].pop("input_lineage_evidence_id"))
    run("explicit_aggregate_and_lineage_review_matches_without_implying_access", "release_aggregate", "credentialed", "matched_for_review",
        "covered_by_separate_output_and_rights_review", lambda request: request.pop("qualifications"))
    run("output_permission_cannot_follow_to_new_recipients", "release_weights", "credentialed", "pending_review",
        "pending_exact_action_decision", lambda request: request["output_review"]["scope"].update(destination="unreviewed-recipients"))
    run("access_embargo_is_independent_of_rights_record", "acquire", "embargoed", "blocked", "blocked_for_current_access")
    passed = sum(row["passed"] for row in tests)
    print(json.dumps({
        "base": policy["base"], "scope": policy["scope"], "official_sources_verified": len(sources),
        "passed": passed, "total": len(tests), "cases": tests,
        "actual_external_notifications": 0, "actual_access_or_authorization_changes": 0,
        "real_payloads_read": 0, "g2": "open", "g3": "open",
    }, ensure_ascii=False, indent=2))
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
