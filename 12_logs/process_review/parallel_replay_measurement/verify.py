"""Measure an offline replay panel under serial and four-worker scheduling."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVISION = "ba6d353547d67dd23fc73e53667c8ff580265b0b"
AUDIT = "11_validation/audit_reports"
WORKLOAD = (
    "phase05_scope_adjudication_next",
    "node_science_preflight_next",
    "phase05_natural_response_next",
    "research_search_preflight_next",
    "phase05_measurement_scope_next",
    "phase05_supply_gap_next",
    "phase05_evidence_roles_next",
    "g2_asset_identity_batch33",
)
PAIRS = 12
MODES = {"serial": 1, "four_workers": 4}


def digest(data):
    return sha256(data).hexdigest()


def fixed(relative):
    return subprocess.check_output(["git", "show", f"{REVISION}:{relative}"], cwd=ROOT)


def workload():
    result = {}
    for case in WORKLOAD:
        program = f"{AUDIT}/{case}/verify.py"
        receipt = f"{AUDIT}/{case}/verification.json"
        expected_program = fixed(program)
        expected = fixed(receipt)
        if (ROOT / program).read_bytes() != expected_program or (ROOT / receipt).read_bytes() != expected:
            raise ValueError(f"Pinned program or receipt has changed: {case}")
        result[case] = {
            "program": program,
            "program_sha256": digest(expected_program),
            "expected_receipt": receipt,
            "expected_receipt_sha256": digest(expected),
        }
    return result


def run_case(name, item):
    start = perf_counter_ns()
    output = subprocess.run([sys.executable, "-B", item["program"]], cwd=ROOT,
                            capture_output=True, check=False, timeout=45)
    elapsed = perf_counter_ns() - start
    expected = (ROOT / item["expected_receipt"]).read_bytes()
    if output.returncode != 0 or output.stdout != expected or output.stderr:
        details = output.stderr.decode(errors="replace").strip()[:500]
        raise RuntimeError(f"{name}: replay failed or bytes differed. {details}")
    return {"case": name, "wall_ns": elapsed, "exit_code": output.returncode,
            "stdout_sha256": digest(output.stdout), "receipt_bytes_equal": True}


def child_cpu_times():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime, usage.ru_stime


def run_group(mode, cases):
    before_user, before_system = child_cpu_times()
    start = perf_counter_ns()
    with ThreadPoolExecutor(max_workers=MODES[mode]) as executor:
        futures = [executor.submit(run_case, name, item) for name, item in cases.items()]
        results = [future.result() for future in futures]
    elapsed = perf_counter_ns() - start
    after_user, after_system = child_cpu_times()
    return {
        "mode": mode,
        "workers": MODES[mode],
        "wall_ns": elapsed,
        "child_user_cpu_seconds": round(after_user - before_user, 6),
        "child_system_cpu_seconds": round(after_system - before_system, 6),
        "cases": results,
    }


def order(pair_index):
    return tuple(MODES) if pair_index % 2 else tuple(reversed(MODES))


def measure(cases):
    started = datetime.now(timezone.utc).isoformat()
    quota = Path("/sys/fs/cgroup/cpu.max")
    context = {
        "platform": platform.system(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "node": subprocess.check_output(["node", "-v"], cwd=ROOT, text=True).strip(),
        "cpu_affinity_count": len(os.sched_getaffinity(0)),
        "cgroup_cpu_max": quota.read_text().strip() if quota.is_file() else None,
    }
    warmup = [run_group(mode, cases) for mode in MODES]
    pairs = [{"pair": pair_index, "runs": [run_group(mode, cases) for mode in order(pair_index)]}
             for pair_index in range(1, PAIRS + 1)]
    return {
        "baseline": REVISION,
        "started_at_utc": started,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": context,
        "timestamp_source": "UTC clock plus process monotonic timer",
        "workload": cases,
        "warmup": warmup,
        "measured_pairs": pairs,
    }


def summarize(record, expected):
    if record["baseline"] != REVISION or record["workload"] != expected:
        raise ValueError("Timing input provenance mismatch")
    starts = [datetime.fromisoformat(record[key]) for key in ("started_at_utc", "finished_at_utc")]
    assert starts[0].tzinfo is not None and starts[1] >= starts[0]
    pairs = record["measured_pairs"]
    assert len(pairs) == PAIRS and len(record["warmup"]) == 2
    for group in [*record["warmup"], *(group for pair in pairs for group in pair["runs"])]:
        assert group["workers"] == MODES[group["mode"]] and group["wall_ns"] > 0
        assert group["child_user_cpu_seconds"] >= 0 and group["child_system_cpu_seconds"] >= 0
        outcomes = {case["case"]: case for case in group["cases"]}
        assert set(outcomes) == set(expected) and len(group["cases"]) == len(expected)
        for name, row in outcomes.items():
            assert row["exit_code"] == 0 and row["receipt_bytes_equal"] is True
            assert row["stdout_sha256"] == expected[name]["expected_receipt_sha256"]
            assert 0 < row["wall_ns"] <= group["wall_ns"]

    by_mode = {mode: [] for mode in MODES}
    ratios = []
    saved = []
    for pair_index, pair in enumerate(pairs, 1):
        runs = pair["runs"]
        assert pair["pair"] == pair_index and tuple(group["mode"] for group in runs) == order(pair_index)
        per_mode = {group["mode"]: group for group in runs}
        for mode, group in per_mode.items():
            by_mode[mode].append(group)
        first, second = (per_mode[mode]["wall_ns"] for mode in MODES)
        ratios.append(first / second)
        saved.append((first - second) / first)
    summaries = {
        mode: {
            "median_wall_ms": round(median(run["wall_ns"] for run in groups) / 1e6, 2),
            "min_wall_ms": round(min(run["wall_ns"] for run in groups) / 1e6, 2),
            "max_wall_ms": round(max(run["wall_ns"] for run in groups) / 1e6, 2),
            "median_child_cpu_ms": round(1000 * median(
                run["child_user_cpu_seconds"] + run["child_system_cpu_seconds"] for run in groups), 2),
        } for mode, groups in by_mode.items()
    }
    return {
        "baseline": REVISION,
        "benchmark_scope": "offline_replay_of_an_unchanged_validation_panel",
        "runtime": record["runtime"],
        "paired_runs": len(pairs),
        "workloads_per_run": len(expected),
        "verified_equal_receipts": len(pairs) * len(MODES) * len(expected),
        "warmup_receipts_excluded_from_timing_statistics": len(record["warmup"]) * len(expected),
        "mode_summaries": summaries,
        "median_paired_speedup": round(median(ratios), 3),
        "median_paired_wall_time_reduction_percent": round(100 * median(saved), 2),
        "pairs_with_lower_wall_time_at_four_workers": sum(ratio > 1 for ratio in ratios),
        "human_effort_or_scientific_acceptance_effect_measured": False,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--measure", action="store_true", help="Run the panel and emit a fresh timing record")
    args = cli.parse_args()
    cases = workload()
    if args.measure:
        result = measure(cases)
        summarize(result, cases)
    else:
        result = summarize(json.loads((HERE / "timing_record.json").read_text()), cases)
    print(json.dumps(result, ensure_ascii=False, indent=2))
