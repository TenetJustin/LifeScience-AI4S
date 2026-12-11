#!/usr/bin/env python3
"""Replay the proposed lifecycle policy with synthetic publication and ecosystem records."""

import json
from collections import defaultdict, deque
from copy import deepcopy
from datetime import datetime
from pathlib import Path


HERE = Path(__file__).resolve().parent
PAPER = ("publication", "synthetic-paper", "vo-r1")
ASSET = ("dataset", "synthetic-forest-counts", "r1")
REPLACEMENT = ("dataset", "synthetic-forest-counts", "r2")
FIGURE = ("dataset", "synthetic-derived-figure", "r1")
MODEL_TABLE = ("dataset", "synthetic-fitting-table", "r1")
INDEPENDENT = ("dataset", "synthetic-independent-forest-survey", "r2")
WHOLE = ("whole", "")
COUNTS = ("component", "count-table")
MAP = ("component", "site-map")
TITLE = ("metadata", "/title")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def public_subject(ref):
    return "/".join(ref)


def touches(left, right):
    return left == WHOLE or right == WHOLE or left == right


def review(notice, reason):
    return {"notice_id": notice["notice_id"], "reason": reason, "target": public_subject(notice["target"])}


def scope_registered(scope, record):
    kind, target = scope
    if kind == "whole":
        return not target
    if kind == "component":
        return target in record["components"]
    return kind == "metadata" and target in record["metadata_fields"]


def validate_notice(notice, rule, records, as_of):
    target = tuple(notice["target"])
    scope = tuple(notice["scope"])
    record = records.get(target)
    if rule is None:
        return "notice_type_not_actionable"
    if record is None or target[0] != rule["target_kind"]:
        return "notice_target_or_version_unresolved"
    if not notice["verified"] or not notice.get("source_evidence_id") or notice["authority_id"] != record["authority"]:
        return "notice_issuer_not_verified_for_target"
    if scope[0] not in rule["scope_kinds"] or not scope_registered(scope, record):
        return "notice_scope_unresolved"
    if not notice["effective_at"] or not notice["observed_at"]:
        return "notice_effective_or_observation_time_unresolved"
    if any(datetime.fromisoformat(notice[key]) > as_of for key in ("effective_at", "observed_at")):
        return "notice_not_yet_applicable_at_cutoff"
    return None


def downstream(notice, rule, links, holds, unknown_action):
    origin = tuple(notice["target"]), tuple(notice["scope"])
    queue = deque([origin])
    visited = {origin}
    scheduled = set()
    while queue:
        source, affected_scope = queue.popleft()
        for link in links[source]:
            target, source_scope, target_scope, relation, verified = link
            if relation not in rule["routes"] or not touches(affected_scope, source_scope):
                continue
            action = rule["routes"][relation] if verified else unknown_action
            scheduled.add((action, public_subject(target), target_scope))
            key = target, target_scope
            if action in holds and key not in visited:
                visited.add(key)
                queue.append(key)
    return sorted(scheduled)


def audit(policy, records, edges, notices, as_of):
    links = defaultdict(list)
    for source, target, source_scope, target_scope, relation, verified in edges:
        links[source].append((target, source_scope, target_scope, relation, verified))
    notice_entries = defaultdict(list)
    for notice in notices:
        if notice not in notice_entries[notice["notice_id"]]:
            notice_entries[notice["notice_id"]].append(notice)

    output = {"applied": [], "pending_review": [], "delivered_notifications": 0}
    for identifier, entries in notice_entries.items():
        notice = entries[0]
        if len(entries) > 1:
            output["pending_review"].append(review(notice, "conflicting_notice_id"))
            continue
        rule = policy["notice_types"].get(notice["notice_type"])
        unresolved = validate_notice(notice, rule, records, as_of)
        if unresolved:
            output["pending_review"].append(review(notice, unresolved))
            continue

        marker = {
            "notice_id": identifier, "notice_uri": notice["notice_uri"],
            "source_evidence_id": notice["source_evidence_id"],
            "target": public_subject(notice["target"]), "scope": notice["scope"],
            "effective_at": notice["effective_at"], "observed_at": notice["observed_at"],
            "registry_action": rule["record_action"],
            "downstream": downstream(notice, rule, links, policy["propagated_holds"],
                                     policy["review_reason_on_unknown_relationship"]),
        }
        if notice["notice_type"] == "data_payload_correction":
            target = tuple(notice["target"])
            replacement = tuple(notice.get("replacement", ()))
            if (replacement in records and replacement[:2] == target[:2] and replacement[2] != target[2]
                    and scope_registered(tuple(notice["scope"]), records[replacement])):
                marker["reviewed_replacement_reference"] = public_subject(replacement)
            else:
                output["pending_review"].append(review(notice, "fixed_replacement_unresolved"))
        output["applied"].append(marker)
    return output


def fixture():
    return {
        PAPER: {"authority": "journal-editor", "components": [], "metadata_fields": ["/title"]},
        **{ref: {"authority": "data-curator", "components": ["count-table", "site-map"],
                 "metadata_fields": ["/title", "/coverage"]}
           for ref in (ASSET, REPLACEMENT, FIGURE, MODEL_TABLE, INDEPENDENT)},
    }, [
        (PAPER, ASSET, WHOLE, WHOLE, "citation_only", True),
        (PAPER, FIGURE, WHOLE, COUNTS, "relies_on_claim", True),
        (PAPER, INDEPENDENT, WHOLE, WHOLE, "relies_on_claim", False),
        (ASSET, FIGURE, COUNTS, COUNTS, "uses_payload", True),
        (ASSET, INDEPENDENT, MAP, MAP, "uses_payload", True),
        (ASSET, FIGURE, TITLE, TITLE, "uses_metadata", True),
        (FIGURE, MODEL_TABLE, COUNTS, COUNTS, "uses_payload", True),
        (MODEL_TABLE, FIGURE, COUNTS, COUNTS, "uses_payload", True),
    ]


def event(notice_type, target, scope=WHOLE, **change):
    return {
        "notice_id": "synthetic-" + notice_type,
        "target": target, "scope": scope, "notice_type": notice_type,
        "notice_uri": "https://example.invalid/notices/" + notice_type,
        "source_evidence_id": "synthetic-primary-notice-" + notice_type,
        "authority_id": "journal-editor" if target[0] == "publication" else "data-curator",
        "verified": True, "observed_at": "2026-12-10T03:00:00+00:00", "effective_at": "2026-12-09T00:00:00+00:00",
        **change,
    }


def main():
    policy = read(HERE / "lifecycle_policy.json")
    receipts = read(HERE / "source_receipts.json")
    assert all(receipts["sources"][key]["status"] == 200 for rule in policy["notice_types"].values()
               for key in rule["evidence"])
    records, edges = fixture()
    cases = []
    as_of = datetime.fromisoformat("2026-12-10T09:00:00+00:00")

    def run(name, notices, outcomes, pending=(), replacement=None):
        observed = audit(policy, records, edges, notices, as_of)
        planned = sorted((change["target"], change["registry_action"], tuple(change["scope"]))
                         for change in observed["applied"])
        scheduled = sorted({entry for change in observed["applied"] for entry in change["downstream"]})
        reasons = sorted(row["reason"] for row in observed["pending_review"])
        fixed = [change["reviewed_replacement_reference"] for change in observed["applied"]
                 if "reviewed_replacement_reference" in change]
        passed = (
            planned == sorted(outcomes[0]) and scheduled == sorted(outcomes[1])
            and reasons == sorted(pending) and fixed == ([replacement] if replacement else [])
            and observed["delivered_notifications"] == 0
        )
        cases.append({"case": name, "passed": passed, "observed": observed})

    def change(marker, target, scope=WHOLE):
        return public_subject(target), marker, scope

    def following(action, target, scope=WHOLE):
        return action, public_subject(target), scope

    retraction = event("article_retraction", PAPER)
    withdrawal = event("data_withdrawal", ASSET)
    limited = event("data_withdrawal", ASSET, COUNTS)
    correction = event("data_payload_correction", ASSET, COUNTS, replacement=REPLACEMENT)
    withdrawn_notice = "block_affected_payload_and_retain_tombstone"
    corrected_notice = "hold_affected_payload_pending_versioned_correction"
    withdraw_dependents = [following("hold_payload_use", target, COUNTS) for target in (FIGURE, MODEL_TABLE)]
    recalculate = [following("hold_recompute", target, COUNTS) for target in (FIGURE, MODEL_TABLE)]
    paper_changes = [change("mark_article_retracted_and_retain_public_notice", PAPER)]
    paper_notifications = [
        following("notify_reference_warning", ASSET),
        following("hold_scientific_assertion", FIGURE, COUNTS),
        following("review_impact_without_propagating_block", INDEPENDENT),
        following("review_claim_support", MODEL_TABLE, COUNTS),
    ]
    run("paper_retraction_keeps_associated_data_status", [retraction], (paper_changes, paper_notifications))
    run("editorial_concern_is_not_retraction", [event("article_expression_of_concern", PAPER)],
        ([change("show_editorial_concern_pending_review", PAPER)],
         [following("notify_reference_warning", ASSET), following("review_claim_support", FIGURE, COUNTS),
          following("review_impact_without_propagating_block", INDEPENDENT)]))
    run("whole_withdrawal_stops_only_registered_edition_dependencies", [withdrawal],
        ([change(withdrawn_notice, ASSET)],
         [*withdraw_dependents, following("hold_payload_use", INDEPENDENT, MAP),
          following("notify_metadata_status_change", FIGURE, TITLE)]))
    run("component_withdrawal_preserves_sibling_and_handles_cycle", [limited],
        ([change(withdrawn_notice, ASSET, COUNTS)], withdraw_dependents))
    run("partial_payload_correction_holds_derived_files_and_links_fixed_replacement", [correction],
        ([change(corrected_notice, ASSET, COUNTS)], recalculate), replacement=public_subject(REPLACEMENT))
    run("same_edition_cannot_pass_as_replacement", [{**correction, "replacement": ASSET}],
        ([change(corrected_notice, ASSET, COUNTS)], recalculate), ["fixed_replacement_unresolved"])
    run("local_metadata_correction_leaves_payload_unaffected", [event("data_metadata_correction", ASSET, TITLE)],
        ([change("review_affected_metadata_without_payload_change", ASSET, TITLE)],
         [following("review_metadata_dependents", FIGURE, TITLE)]))
    run("unknown_dataset_version_creates_no_block", [event("data_withdrawal", (*ASSET[:2], "unknown"))],
        ([], []), ["notice_target_or_version_unresolved"])
    run("unknown_component_cannot_be_promoted_to_whole_release", [event("data_withdrawal", ASSET, ("component", "missing"))],
        ([], []), ["notice_scope_unresolved"])
    run("aggregator_cannot_retract_a_publication", [{**retraction, "authority_id": "citation-index"}],
        ([], []), ["notice_issuer_not_verified_for_target"])
    run("paper_editor_cannot_withdraw_repository_asset", [{**withdrawal, "authority_id": "journal-editor"}],
        ([], []), ["notice_issuer_not_verified_for_target"])
    run("missing_primary_notice_evidence", [{**limited, "source_evidence_id": None}],
        ([], []), ["notice_issuer_not_verified_for_target"])
    run("doi_discovery_status_is_not_withdrawal", [event("doi_state_transition", ASSET)],
        ([], []), ["notice_type_not_actionable"])
    run("unknown_effective_time_does_not_change_lifecycle", [{**limited, "effective_at": None}],
        ([], []), ["notice_effective_or_observation_time_unresolved"])
    run("repeat_delivery_replays_same_notice_once", [limited, deepcopy(limited)],
        ([change(withdrawn_notice, ASSET, COUNTS)], withdraw_dependents))
    run("same_notice_id_with_conflicting_scope_defaults_to_review", [withdrawal, limited],
        ([], []), ["conflicting_notice_id"])
    run("replacement_does_not_reopen_withdrawn_component", [limited, correction],
        ([change(withdrawn_notice, ASSET, COUNTS), change(corrected_notice, ASSET, COUNTS)],
         [*withdraw_dependents, *recalculate]), replacement=public_subject(REPLACEMENT))

    passed = sum(case["passed"] for case in cases)
    print(json.dumps({
        "baseline": policy["baseline"], "task_id": policy["task_id"], "scope": "design_synthetic_events_only",
        "passed": passed, "total": len(cases), "cases": cases,
        "real_notices_sent": 0, "real_actions_applied": 0, "g2": "open", "g3": "open",
    }, indent=2))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
