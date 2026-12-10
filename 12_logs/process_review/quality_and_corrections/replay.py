#!/usr/bin/env python3
"""Check process-review facts and independently replay their existing local tools."""

from concurrent.futures import ThreadPoolExecutor
from functools import cache
import hashlib
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def select(value, path):
    for step in path:
        if isinstance(step, dict):
            if not isinstance(value, list):
                raise TypeError(f"Expected a list at selector {step!r}")
            matches = [row for row in value if isinstance(row, dict) and all(row.get(key) == val for key, val in step.items())]
            if len(matches) != 1:
                raise ValueError(f"Expected one record for {step!r}, found {len(matches)}")
            value = matches[0]
        else:
            value = value[step]
    return value


def main():
    ledger = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    baseline = ledger["baseline"]
    sources = ledger["sources"]

    @cache
    def at_baseline(path):
        return subprocess.run(["git", "show", f"{baseline}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout

    @cache
    def decoded(label):
        return json.loads(at_baseline(sources[label]))

    def check_fact(item):
        source = item["source"]
        if "contains" in item:
            needle = item["contains"]
            return {"source": source, "text_anchor": needle, "passed": needle in at_baseline(sources[source]).decode("utf-8")}
        observed = select(decoded(source), item["selector"])
        expected = item["expected"]
        return {"source": source, "selector": item["selector"], "observed": observed,
                "passed": type(observed) is type(expected) and observed == expected}

    def run_replay(item):
        proc = subprocess.run([sys.executable, "-B", item["script"]], cwd=ROOT, capture_output=True, timeout=120, check=False)
        expected = at_baseline(sources[item["expected_receipt"]])
        row = {"id": item["id"], "script": item["script"], "script_sha256": sha256((ROOT / item["script"]).read_bytes()),
               "returncode": proc.returncode, "fixed_receipt_matches": proc.stdout == expected,
               "actual_sha256": sha256(proc.stdout), "fixed_receipt_sha256": sha256(expected),
               "passed": proc.returncode == 0 and proc.stdout == expected}
        if proc.returncode != 0:
            row["diagnostic"] = proc.stderr.decode("utf-8", errors="replace").strip()
        return row

    with ThreadPoolExecutor(max_workers=4) as pool:
        replays = list(pool.map(run_replay, ledger["replays"]))
    by_replay = {row["id"]: row for row in replays}
    case_outcomes = []
    for case in ledger["cases"]:
        facts = [check_fact(item) for item in case["facts"]]
        passed = all(row["passed"] for row in facts) and all(by_replay[key]["passed"] for key in case["replay_ids"])
        case_outcomes.append({"id": case["id"], "event_kind": case["event_kind"], "facts": facts,
                              "replay_ids": case["replay_ids"], "passed": passed})
    checked_facts = [item for case in case_outcomes for item in case["facts"]]
    timing = ledger["time_baseline"]
    assert timing["paired_manual_and_ai_timings_available"] is False and timing["efficiency_improvement_percent"] is None
    report = {"baseline": baseline, "tasks": ledger["tasks"], "cases": case_outcomes, "replays": replays,
              "fixed_source_sha256_by_path": {path: sha256(at_baseline(path)) for path in sources.values()},
              "cases_checked": len(case_outcomes), "cases_passed": sum(row["passed"] for row in case_outcomes),
              "evidence_assertions_checked": len(checked_facts), "evidence_assertions_passed": sum(row["passed"] for row in checked_facts),
              "replay_commands_checked": len(replays), "replay_commands_passed": sum(row["passed"] for row in replays),
              "time_baseline": timing, "scope_claims": ledger["scope_claims"]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if all(row["passed"] for row in case_outcomes) and all(row["passed"] for row in replays) else 1


if __name__ == "__main__":
    raise SystemExit(main())
