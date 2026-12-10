"""Verify the saved quality comparisons and internal draft boundaries."""

import json
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
INDEX = json.loads((DIRECTORY / "comparisons.json").read_text(encoding="utf-8"))
BASELINE = INDEX["baseline"]
UNITS = "11_validation/audit_reports/quantity_semantic_recheck_next/"
FIELDS = "01_research/phase_07a/m1/field_dictionary_update/"


def require(condition, description):
    if not condition:
        raise ValueError(description)


@cache
def source(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT).decode("utf-8")


def data(path):
    return json.loads(source(path))


def check_links():
    witnesses = INDEX["draft_basis"] + INDEX["efficiency"]["sources"]
    for row in INDEX["paired"]:
        witnesses.extend(row["sources"])
    for path, marker in witnesses:
        require(marker in source(path), f"{path}: {marker}")
    return len(set(map(tuple, witnesses)))


def check_quantity_assessments():
    original_audit = data("11_validation/audit_reports/field_schema_audit_next/verification.json")
    earlier = data(UNITS + "initial_observations.json")
    after = data(UNITS + "verification.json")
    q01, q02, _ = INDEX["paired"]

    issues = set(original_audit["observed_native_unit_gaps"])
    comparisons = [row for row in after["cases"] if row["original_difference"]]
    require({row["case"] for row in comparisons} == issues and len(issues) == q01["case_cardinality"],
            "same targeted issue identifiers")
    available = {(row["case"], row["profile"]) for row in comparisons}
    require(available == {(issue, profile) for issue in issues for profile in q01["profiles"]}
            and len(available) == len(comparisons) == q01["comparison_rows"],
            "same sample units by profile")
    before_diagnosed = sum(bool(row["baseline_native_codes"]) for row in comparisons)
    after_diagnosed = sum(row["original_gap_diagnosed"] for row in comparisons)
    require(before_diagnosed == q01["expected_diagnostics_before"] and
            after_diagnosed == q01["expected_diagnostics_after"], "same-sample diagnosis counts")
    require(all(row["baseline_native_exit_code"] == 0 and row["optional_exit_code"] != 0 and
                row["quantity_finding_codes"] and row["default_unchanged"]
                for row in comparisons), "native acceptance and optional refusal or pending")
    for row in comparisons:
        require(len(row["fixture_sha256"]) == 64 and len(row["context_sha256"]) == 64,
                f"{row['case']}: frozen fixture reference")
    require(not after["formal_unit_profile_approved"] and not after["real_asset_payloads_read"],
            "scientific release and real asset scope")

    probes = {row["case_id"]: row for row in earlier["probes"]}
    require(set(probes) == {row["case_id"] for row in q02["changes"]} and
            len(probes) == q02["case_cardinality"] and not (set(probes) & issues),
            "distinct targeted correction probes")
    probe_results = {}
    for expected in q02["changes"]:
        key = expected["case_id"]
        old = probes[key]["observed_before_fix"]
        require(old["optional_status"] == expected["before"] and old["findings"] == [],
                f"{key}: earlier direct observation")
        matched = [row for row in after["cases"] if row["case"] == key]
        require(len(matched) == len(q01["profiles"]) and
                {row["profile"] for row in matched} == set(q01["profiles"]) and
                all(row["observed_semantic"] == expected["after"] and
                    expected["finding"] in row["quantity_finding_codes"] for row in matched),
                f"{key}: corrected status on both profiles")
        probe_results[key] = {"before": expected["before"], "after": expected["after"],
                              "verified_after_profiles": len(matched)}

    return {
        "matched_issue_profile_rows": len(comparisons),
        "native_expected_diagnostics": before_diagnosed,
        "candidate_expected_diagnostics": after_diagnosed,
        "candidate_outcomes": Counter(row["observed_semantic"] for row in comparisons),
        "correction_probes": probe_results,
    }


def check_release_guard():
    _, _, expected = INDEX["paired"]
    first = data(FIELDS + "profile_recheck.json")
    last = data(FIELDS + "profile_guard_recheck.json")
    for field in ("baseline", "inherited_original", "inherited_m1", "existing_classification_cases"):
        require(first[field] == last[field], f"guard comparison baseline: {field}")
    before, after = (witness["synthetic_candidate_with_evidence"] for witness in (first, last))
    require(before["scope"] == after["scope"] == "fixture_no_network_no_asset_no_publish_authority"
            and not before["formal_classification_present"] and not after["formal_classification_present"],
            "same bounded release input")
    for profile in ("internal", "release"):
        require(before["validator_error_codes_by_profile"][profile] ==
                expected[f"{profile}_diagnostics_before"] and
                after["validator_error_codes_by_profile"][profile] ==
                expected[f"{profile}_diagnostics_after"], f"candidate guard: {profile}")
    require(not before["candidate_blocked_by_release_profile"] and
            after["candidate_blocked_by_release_profile"], "changed release refusal")
    return {"synthetic_candidate_records": 1,
            "internal_diagnostics_before_after": [0, 0], "release_diagnostics_before_after": [0, 1],
            "inherited_cases_held_fixed": [last["inherited_original"]["passed"],
                                           last["inherited_m1"]["passed"],
                                           last["existing_classification_cases"]["passed"]]}


def check_noncomparable_and_efficiency():
    initial = data(UNITS + "initial_observations.json")["original_matrix"]
    final = data(UNITS + "verification.json")
    browser = data("11_validation/audit_reports/dataset_catalog_prototype_next/verification.json")
    logs = data("12_logs/process_review/codex_operations/verification.json")
    before_compare = {"scenarios": initial["scenarios"],
                      "assertions": initial["internal_and_release_checks"],
                      "initial_expected_status_matches": initial["optional_checks_matching_initial_expected_status"]}
    after_compare = {"scenarios": final["scenarios"], "assertions": final["assertions"],
                     "final_expected_assertions_passed": final["passed"]}
    browser_compare = {"synthetic_browser_cases_passed": browser["passed"],
                       "actual_user_sessions": browser["real_user_acceptance_sessions"]}
    log_compare = {"historical_log_paths": logs["tracked_log_paths"], "task_log_links": logs["task_log_links"]}
    for row, observations in zip(INDEX["noncomparable"], (
        [before_compare, after_compare], [browser_compare], [log_compare],
    )):
        require(observations == row["measures"] and row["reason"], row["id"])

    timing = data("12_logs/process_review/quality_and_corrections/cases.json")["time_baseline"]
    launch = data("11_validation/audit_reports/automation_launch/checkpoint.json")
    require(not timing["paired_manual_and_ai_timings_available"] and
            timing["efficiency_improvement_percent"] is None and not logs["efficiency_estimated"],
            "documented timing gap")
    require(launch["goal_continuation"]["status"] == "verified_started_without_additional_user_input" and
            launch["goal_continuation"]["started_at"], "observed automated continuation only")
    evidence = INDEX["efficiency"]
    require(not evidence["paired_manual_and_ai_active_time_available"] and
            evidence["staff_hours_saved"] is None and evidence["efficiency_improvement_percent"] is None
            and not evidence["unrecorded_activity_inferred"], "no inferred efficiency")
    return {
        "incomparable_rows_verified": len(INDEX["noncomparable"]),
        "paired_time_baseline": False,
        "staff_hours_saved": None,
        "efficiency_improvement_percent": None,
        "autonomous_start_recorded": True,
    }


def check_draft():
    tracker = data("TASK_TRACKER.json")
    expected = {key: tracker["gates"][key] for key in ("G1", "G2", "G3", "G4", "G5")}
    require(expected == {"G1": "passed_dual_track", "G2": "open", "G3": "open", "G4": "open",
                         "G5": "open"}, "current baseline gate scope")
    drafts = {row["id"]: row["status"] for row in tracker["tasks"] if row["id"] in INDEX["tasks"]}
    require(set(drafts) == set(INDEX["tasks"]) and set(drafts.values()) == {"planned"},
            "historical task snapshots")
    return {"gates_at_baseline": expected, "suggested_task_status": INDEX["tasks"],
            "external_submission_prepared": False}


def main():
    result = {
        "baseline": BASELINE, "source_locators_verified": check_links(),
        "quantities": check_quantity_assessments(), "release_guard": check_release_guard(),
        "scope_and_efficiency": check_noncomparable_and_efficiency(), "draft": check_draft(),
        "validation": "offline comparisons from sealed receipts, without clinical or biological payloads",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
