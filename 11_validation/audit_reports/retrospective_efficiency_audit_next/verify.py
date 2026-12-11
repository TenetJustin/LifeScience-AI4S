#!/usr/bin/env python3
"""Recompute bounded Phase 15.10 comparisons from frozen actual receipts."""

import json
import re
import subprocess
from collections import Counter
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from statistics import median

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
BASE = "fc99630987634cde8421dadf2c292d9a768bb81d"
PARALLEL = "12_logs/process_review/parallel_replay_measurement/"
HISTORICAL = "12_logs/process_review/impact_and_summary/"
VALIDATION = "11_validation/audit_reports/"
FIELD_UPDATES = "01_research/phase_07a/m1/field_dictionary_update/"
WORKERS = {"serial":1,"four_workers":4}
HEX = re.compile(r"[0-9a-f]{64}")
SCOPE = json.loads((AUDIT / "review.json").read_bytes())


@lru_cache(maxsize=None)
def fixed_bytes(path, baseline=BASE):
    return subprocess.check_output(["git","show",f"{baseline}:{path}"],cwd=ROOT)


@lru_cache(maxsize=None)
def fixed(path):
    return json.loads(fixed_bytes(path),parse_float=Decimal)


def quant(number, digits="0.01"):
    return str(Decimal(number).quantize(Decimal(digits)))


def summarize(numbers, digits="0.01"):
    return {"min":quant(min(numbers),digits),
            "median":quant(median(numbers),digits),
            "max":quant(max(numbers),digits)}


def check_group(run, workload):
    assert run["mode"] in WORKERS and run["workers"] == WORKERS[run["mode"]]
    assert run["wall_ns"] > 0 and run["child_user_cpu_seconds"] >= 0 and run["child_system_cpu_seconds"] >= 0
    by_case = {row["case"]:row for row in run["cases"]}
    assert len(by_case) == len(run["cases"]) == len(workload) and by_case.keys() == workload.keys()
    for name, row in by_case.items():
        assert row["exit_code"] == 0 and row["receipt_bytes_equal"] is True
        assert 0 < row["wall_ns"] <= run["wall_ns"]
        assert row["stdout_sha256"] == workload[name]["expected_receipt_sha256"]
    return len(by_case)


def check_timing():
    timing = fixed(PARALLEL + "timing_record.json")
    published = fixed(PARALLEL + "verification.json")
    assert timing["baseline"] == published["baseline"]
    assert timing["runtime"] == published["runtime"]
    assert timing["timestamp_source"] == "UTC clock plus process monotonic timer"
    started = datetime.fromisoformat(timing["started_at_utc"])
    finished = datetime.fromisoformat(timing["finished_at_utc"])
    assert started.tzinfo is not None and finished.tzinfo is not None and finished > started

    workload = timing["workload"]
    for item in workload.values():
        for name in ("program","expected_receipt"):
            assert sha256(fixed_bytes(item[name],timing["baseline"])).hexdigest() == item[f"{name}_sha256"]
    warm = [check_group(run,workload) for run in timing["warmup"]]
    assert Counter(run["mode"] for run in timing["warmup"]) == {"serial":1,"four_workers":1}

    orders = {key:[] for key in WORKERS}
    differences, absolute_deltas, cpu_changes, speedups, pairs = [], [], [], [], []
    match_count = 0
    counts = {"serial":[], "four_workers":[]}
    for index, pair in enumerate(timing["measured_pairs"],1):
        assert pair["pair"] == index and len(pair["runs"]) == 2
        observed_first = pair["runs"][0]["mode"]
        assert observed_first == ("serial" if index % 2 else "four_workers")
        groups = {row["mode"]:row for row in pair["runs"]}
        assert groups.keys() == WORKERS.keys()
        match_count += sum(check_group(run,workload) for run in groups.values())

        first, second = (Decimal(groups[key]["wall_ns"]) for key in WORKERS)
        first_cpu, second_cpu = (
            groups[key]["child_user_cpu_seconds"] + groups[key]["child_system_cpu_seconds"]
            for key in WORKERS
        )
        assert first_cpu > 0
        diff = 100 * (first-second) / first
        cpu = 100 * (second_cpu-first_cpu) / first_cpu
        differences.append(diff)
        absolute_deltas.append((first-second)/Decimal("1000000000"))
        cpu_changes.append(cpu)
        speedups.append(first/second)
        orders[observed_first].append(diff)
        counts["serial"].append(first / Decimal("1000000000"))
        counts["four_workers"].append(second / Decimal("1000000000"))
        pairs.append({
            "pair": index, "first": observed_first, "serial_wall_ns":int(first), "four_workers_wall_ns":int(second),
            "wall_delta_seconds": quant((first-second)/Decimal("1000000000"),"0.000001"),
            "wall_reduction_pct": quant(diff,"0.0001"),
            "serial_child_cpu_seconds":quant(first_cpu,"0.000001"),
            "four_workers_child_cpu_seconds":quant(second_cpu,"0.000001"),
        })
    assert len(pairs) == published["paired_runs"] == 12 and len(workload) == published["workloads_per_run"] == 8
    assert match_count == published["verified_equal_receipts"] == 192
    assert sum(warm) == published["warmup_receipts_excluded_from_timing_statistics"] == 16
    shorter = sum(value>0 for value in differences)
    assert shorter == published["pairs_with_lower_wall_time_at_four_workers"] == 12
    assert Decimal(quant(median(differences))) == published["median_paired_wall_time_reduction_percent"]
    assert Decimal(quant(median(speedups),"0.001")) == published["median_paired_speedup"]
    assert published["human_effort_or_scientific_acceptance_effect_measured"] is False
    return {
        "observed_pairs":len(pairs),"workloads_per_run":len(workload),"exact_receipt_matches":match_count,
        "warmup_receipts_excluded":sum(warm),"shorter_four_worker_groups":shorter,
        "wall_reduction_pct_by_pair":summarize(differences),
        "wall_delta_seconds_by_pair":summarize(absolute_deltas,"0.000001"),
        "wall_seconds_by_configuration":{key:summarize(numbers,"0.001") for key,numbers in counts.items()},
        "wall_reduction_by_start_order":{
            key:{"pairs":len(numbers),**summarize(numbers)} for key,numbers in orders.items()
        },
        "child_cpu_pct_increase_by_pair":summarize(cpu_changes),
        "four_worker_pairs_with_higher_child_cpu":sum(value>0 for value in cpu_changes),
        "paired_records":pairs,
    }


def check_diagnostic_pairs():
    quantity = fixed(VALIDATION + "quantity_semantic_recheck_next/verification.json")
    original = fixed(VALIDATION + "field_schema_audit_next/verification.json")
    previous_gaps = set(original["observed_native_unit_gaps"])
    comparable = [row for row in quantity["cases"] if row["original_difference"]]
    assert {row["case"] for row in comparable} == previous_gaps and len(previous_gaps) == 11
    assert len(comparable) == len({(row["case"],row["profile"]) for row in comparable}) == 22
    assert all(sum(row["case"] == name for row in comparable) == 2 for name in previous_gaps)
    profile_counts = Counter(row["profile"] for row in comparable)
    assert profile_counts == {"internal":11,"release":11}
    candidate_outcomes = Counter()
    for row in comparable:
        assert HEX.fullmatch(row["fixture_sha256"]) and HEX.fullmatch(row["context_sha256"])
        assert row["baseline_native_codes"] == [] and row["baseline_native_exit_code"] == 0
        assert row["default_unchanged"] and row["reported_formal_adoption"] is False
        assert row["original_gap_diagnosed"] is True and row["optional_exit_code"] != 0
        assert row["quantity_finding_codes"] and row["passed"]
        candidate_outcomes[row["observed_semantic"]] += 1
    assert candidate_outcomes == {"blocked":16,"pending":6}
    assert quantity["historical_cases_with_expected_diagnostic"] == len(comparable)
    return quantity, {
        "distinct_defect_examples":len(previous_gaps),"paired_issue_profile_rows":len(comparable),
        "native_expected_diagnostics":0,"optional_expected_diagnostics":sum(candidate_outcomes.values()),
        "optional_statuses":dict(sorted(candidate_outcomes.items())),
        "input_scope":"same_bundle_plus_explicit_optional_context",
    }


def check_directional_probes(quantity):
    prior = fixed(VALIDATION + "quantity_semantic_recheck_next/initial_observations.json")
    results = {}
    for probe in prior["probes"]:
        ident = probe["case_id"]
        initial = probe["observed_before_fix"]
        wanted = probe["expected_after_fix"]
        assert "fixture_sha256" not in probe and "fixture_sha256" not in initial
        after = [row for row in quantity["cases"] if row["case"] == ident]
        assert len(after) == len({row["profile"] for row in after}) == 2
        assert all(row["observed_semantic"] == wanted["optional_status"] and
                   wanted["finding"] in row["quantity_finding_codes"] for row in after)
        results[ident] = {"before":initial["optional_status"],"after":wanted["optional_status"],
                          "after_profiles":len(after),"historical_before_fixture_hash_recorded":False}
    assert len(results) == 2
    return results


def check_release_change():
    initial = fixed(FIELD_UPDATES + "profile_recheck.json")
    changed = fixed(FIELD_UPDATES + "profile_guard_recheck.json")
    categories = ("inherited_original","inherited_m1","existing_classification_cases")
    assert all(initial[key] == changed[key] for key in categories)
    early, late = (row["synthetic_candidate_with_evidence"] for row in (initial,changed))
    assert early["scope"] == late["scope"] and early["formal_classification_present"] is late["formal_classification_present"] is False
    assert "fixture_sha256" not in early and "fixture_sha256" not in late
    assert not early["candidate_blocked_by_release_profile"] and late["candidate_blocked_by_release_profile"]
    assert early["validator_error_codes_by_profile"] == {"internal":[],"release":[]}
    assert late["validator_error_codes_by_profile"] == {"internal":[],"release":["classification_candidate_release"]}
    return {
        "declared_fixture_pairs":1,"fixture_hash_available_in_both_receipts":False,
        "before":early["validator_error_codes_by_profile"],"after":late["validator_error_codes_by_profile"],
        "previous_group_pass_totals":{key:changed[key]["passed"] for key in categories},
    }


def check_boundaries(quantity):
    baseline = fixed(HISTORICAL + "comparisons.json")["efficiency"]
    assert baseline["paired_manual_and_ai_active_time_available"] is False
    assert baseline["staff_hours_saved"] is None and baseline["efficiency_improvement_percent"] is None
    previous = fixed("12_logs/process_review/quality_and_corrections/cases.json")["time_baseline"]
    assert previous["paired_manual_and_ai_timings_available"] is False
    events = fixed("12_logs/process_review/codex_operations/verification.json")
    assert events["efficiency_estimated"] is False and events["unlogged_activity_inferred"] is False
    scheduled = fixed(VALIDATION + "automation_launch/checkpoint.json")["goal_continuation"]
    assert scheduled["status"] == "verified_started_without_additional_user_input"
    automated = fixed(VALIDATION + "dataset_catalog_prototype_next/verification.json")
    assert automated["passed"] == automated["total"] == 11 and automated["real_user_acceptance_sessions"] == 0
    prior_mat = fixed(VALIDATION + "quantity_semantic_recheck_next/initial_observations.json")["original_matrix"]
    assert prior_mat["internal_and_release_checks"] == 64 and quantity["assertions"] == 80
    return [item["id"] for item in SCOPE["not_comparable"]]


def main():
    assert SCOPE["baseline"] == BASE
    plan = fixed_bytes("MASTER_PLAN.md").decode()
    assert SCOPE["original_requirement"] in plan and SCOPE["plan_requirement"] in plan
    assert SCOPE["no_tracker_change"] is True
    assert next(task for task in fixed("TASK_TRACKER.json")["tasks"] if task["id"] == "15.10")["status"] == "partial"
    time = check_timing()
    quantity, quality = check_diagnostic_pairs()
    probes = check_directional_probes(quantity)
    guard = check_release_change()
    invalid = check_boundaries(quantity)
    print(json.dumps({
        "baseline":BASE,"task":"15.10","status":"observed_subcomparisons_reproduced_project_wide_effect_unmeasured",
        "paired_engineering_timing":time,"quality_paired_diagnostic":quality,"quality_directional_repair_probes":probes,
        "quality_release_guard_trace":guard,"inference_rejections":invalid,"paired_manual_ai_effort":False,
        "staff_hours_saved":None,"scientific_or_real_user_quality_delta":None,"new_timings_claimed":False,
        "project_task_status_changed":False,"source_network_requests":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
