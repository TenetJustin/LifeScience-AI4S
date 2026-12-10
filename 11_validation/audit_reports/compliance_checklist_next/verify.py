"""Check the completeness of action-scoped evidence for review, without approving a real action."""

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCOPE_KEYS = {"asset", "release", "component", "action", "purpose", "actor", "environment", "recipient"}


def timestamp(text):
    if not isinstance(text, str):
        return None
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed if parsed.utcoffset() is not None else None


def evaluate(request, evidence, policy, now):
    if set(request) != SCOPE_KEYS or not all(isinstance(v, str) and v.strip() for v in request.values()):
        raise ValueError("asset, release, component, action, purpose and accountable scope required")
    action = request["action"]
    if action not in policy["checklists"]:
        raise ValueError("unknown requested action")
    by_check = {check: [] for check in policy["checklists"][action]}
    for observation in evidence:
        if observation.get("check") in by_check:
            by_check[observation["check"]].append(observation)

    results = {}
    reasons = {}
    for check, entries in by_check.items():
        if len(entries) != 1:
            results[check] = "needs_review"
            reasons[check] = "no_unique_determination"
            continue
        item = entries[0]
        observed = timestamp(item.get("reviewed_at"))
        expires = timestamp(item.get("valid_until"))
        if item.get("validity") == "fixed_until":
            freshness_documented = expires is not None and observed is not None and observed <= now < expires
        else:
            freshness_documented = item.get("validity") == "no_fixed_expiry_documented" and item.get("valid_until") is None
        state = item.get("status")
        if item.get("scope") != request:
            results[check] = "needs_review"
            reasons[check] = "scope_mismatch"
        elif not (observed and observed <= now and freshness_documented):
            results[check] = "needs_review"
            reasons[check] = "review_time_invalid_or_expired"
        elif not all(isinstance(item.get(k), str) and item[k].strip() for k in ("evidence_id","locator","reviewer_id")):
            results[check] = "needs_review"
            reasons[check] = "untraceable_determination"
        elif state in ("verified_restriction_prevents_action", "conflict"):
            results[check] = "blocked"
            reasons[check] = state
        elif state == "verified_conditions_met":
            results[check] = "ready_for_review"
        elif state == "not_applicable" and check in policy["scope_specific_exclusions"] and item.get("reason"):
            results[check] = "ready_for_review"
        else:
            results[check] = "needs_review"
            reasons[check] = "unconfirmed_or_missing_conditions"

    states = set(results.values())
    result = "blocked" if "blocked" in states else "needs_review" if "needs_review" in states else "ready_for_review"
    return {"status": result, "check_results": results, "reasons": reasons, "approved": False}


def run_checks():
    policy = json.loads((HERE / "checklist.json").read_text(encoding="utf-8"))
    now = datetime(2026, 12, 11, tzinfo=timezone.utc)
    scope = {
        "asset":"fixture-a","release":"fixture-v2","component":"fixture-data","action":"train",
        "purpose":"fixture research","actor":"fixture group","environment":"fixture-approved-cloud",
        "recipient":"fixture team",
    }

    def attest(scope):
        return [
            {"check":check,"scope":dict(scope),"status":"verified_conditions_met",
             "evidence_id":f"fixture-evidence-{check}","locator":"rule text section at source",
             "reviewer_id":"fixture reviewer","reviewed_at":"2026-12-10T00:00:00+00:00",
             "validity":"no_fixed_expiry_documented","valid_until":None}
            for check in policy["checklists"][scope["action"]]
        ]

    results={}
    def test(name, request, evidence, expected, rationale=None):
        original=deepcopy((request,evidence))
        outcome=evaluate(request,evidence,policy,now)
        if (outcome["status"]!=expected or outcome["approved"] or original!=(request,evidence)
                or (rationale and rationale not in outcome["reasons"].values())):
            raise ValueError(f"{name}: {outcome}")
        results[name]=outcome["status"]

    def change(name, field, value):
        entries=attest(scope)
        item=next(item for item in entries if item["check"]==name)
        item[field]=value
        return entries

    test("complete_training_scope_to_review", scope, attest(scope), "ready_for_review")
    test("release_component_changed", {**scope,"component":"fixture-labels"}, attest(scope),
         "needs_review", "scope_mismatch")
    test("wrong_runtime_environment", {**scope,"environment":"fixture-public"}, attest(scope),
         "needs_review", "scope_mismatch")
    test("recipient_changed", {**scope,"recipient":"fixture external"}, attest(scope),
         "needs_review", "scope_mismatch")
    test("license_conflict", scope, change("rights","status","conflict"), "blocked", "conflict")
    test("license_restriction", scope, change("rights","status","verified_restriction_prevents_action"),
         "blocked", "verified_restriction_prevents_action")
    expired=change("access","valid_until","2026-12-11T00:00:00+00:00")
    next(item for item in expired if item["check"]=="access")["validity"]="fixed_until"
    test("expired_window", scope, expired,
         "needs_review", "review_time_invalid_or_expired")
    test("unknown_expiration_basis", scope, change("access","validity",None),
         "needs_review", "review_time_invalid_or_expired")
    test("invalid_timestamp_no_guess", scope, change("access","reviewed_at","2026-12-10"),
         "needs_review", "review_time_invalid_or_expired")
    test("missing_locator", scope, change("rights","locator",""), "needs_review", "untraceable_determination")
    test("output_approval_not_inherits_train", {**scope,"action":"release_output"}, attest(scope),
         "needs_review", "no_unique_determination")
    test("purpose_not_implicitly_covered", {**scope,"purpose":"fixture outside purpose"}, attest(scope),
         "needs_review", "scope_mismatch")
    catalog={**scope,"action":"publish_metadata","component":"fixture-metadata"}
    test("metadata_separate_scope", catalog, attest(catalog), "ready_for_review")
    test("metadata_does_not_cover_acquire", {**catalog,"action":"acquire_data"}, attest(catalog),
         "needs_review", "no_unique_determination")
    test("unverified_privacy_exclusion", scope, change("privacy","status","not_applicable"),
         "needs_review", "unconfirmed_or_missing_conditions")
    exclusions=change("privacy","status","not_applicable")
    next(e for e in exclusions if e["check"]=="privacy")["reason"]="fixture checked non-personal topographic data"
    test("reasoned_privacy_exclusion", scope, exclusions, "ready_for_review")
    test("conflicting_duplicate_record", scope, [*attest(scope),attest(scope)[0]],
         "needs_review", "no_unique_determination")

    receipts=json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
    originals=sum(r["http_status"]==200 for r in receipts)
    if originals!=4:
        raise ValueError("source count")
    return {"official_source_receipts":originals,"synthetic_checks":len(results),"results":results,
            "real_actions_approved":0,"external_actions_executed":0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
