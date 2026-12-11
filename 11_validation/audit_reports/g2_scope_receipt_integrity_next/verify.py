"""Replay source-receipt integrity and enumerate the still-open DREQ scope queue."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "26f466fca40191530dc3278aa56ec75e5f17c841"
ENTRY = Path("09_scripts/phase05/verify_scope_batches.py")
PHASE = Path("01_research/phase_05")


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def load_full(through):
    examiner = runpy.run_path(str(ROOT / ENTRY))
    summary, baseline, history = examiner["reconcile"](through)
    counts = Counter()
    queue = []
    for identifier in sorted(baseline):
        origin = baseline[identifier]
        reviews = history.get(identifier, [])
        latest = reviews[-1]["state"] if reviews else None
        if origin["evidence_state"] == examiner["ALREADY_FOCUSED"]:
            assert not reviews
            counts["baseline_focused"] += 1
        elif latest == examiner["SUPPLEMENTED"]:
            counts["supplemental_focused"] += 1
        else:
            assert origin["evidence_state"] == examiner["LOCATED"]
            state = "reviewed_pending" if latest == examiner["PENDING"] else "awaits_focused_review"
            counts[state] += 1
            queue.append({"demand_id": identifier, "domain": origin["domain"], "scope_status": state,
                          "review_history": reviews})
    assert counts["baseline_focused"] == summary["baseline_focused_scopes"]
    assert counts["supplemental_focused"] == summary["supplemental_scopes_verified_by_adjudications"]
    assert sum(counts.values()) == summary["total_demands"] == 698
    assert counts["reviewed_pending"] + counts["awaits_focused_review"] == len(queue) == summary["scopes_requiring_supplement"]
    assert [row["demand_id"] for row in queue if row["scope_status"] == "reviewed_pending"] == summary["reviewed_but_pending_demands"]
    assert Counter(row["domain"] for row in queue) == summary["remaining_by_domain"]
    assert not summary["formal_type_admissions_counted"]
    return summary, queue, dict(counts)


def isolated_result(script, sandbox, state, references, receipts):
    script_path = sandbox / ENTRY
    script_path.parent.mkdir(parents=True)
    script_path.write_bytes(script)
    folder = sandbox / PHASE
    baseline = folder / "specialist/registry.jsonl"
    baseline.parent.mkdir(parents=True)
    baseline.write_text('{"demand_id":"DREQ-test-only","domain":"A00","evidence_state":"source_locator_with_bounded_scope"}\n')
    batch = folder / "specialist_batch2"
    batch.mkdir()
    (batch / "adjudications.psv").write_text("demand_id|evidence_state|source_anchor_ids\n"
                                              f"DREQ-test-only|{state}|{references}\n")
    if receipts is not None:
        (batch / "evidence_receipts.json").write_text(json.dumps(receipts))
    result = subprocess.run([sys.executable, "-B", str(script_path), "--through", "2"],
                            cwd=sandbox, capture_output=True, text=True, timeout=12, check=False)
    if result.returncode:
        assert not result.stdout, result.stdout
        return {"exit": result.returncode, "diagnostic": result.stderr.splitlines()[-1].split(": ", 1)[-1]}
    summary = json.loads(result.stdout)
    return {"exit": 0, "counted": summary["supplemental_scopes_verified_by_adjudications"]}


def fixtures(old, new):
    base = {"sources": [{"source_id": "original", "url": "https://example.invalid/original", "bytes": 12,
                         "status_code": 200, "sha256": "a" * 64}],
            "anchors": [{"id": "anchor", "source_id": "original", "locator": "Title"}]}
    focused, pending = "focused_scope_candidate", "limited_evidence_pending"
    requests = [
        ("valid", focused, "anchor", {}, {}, None),
        ("no_anchor_claim", focused, "", {}, {}, "Focused scope lacks a source anchor"),
        ("dangling_anchor", focused, "different", {}, {}, "Unresolved source anchor or locator"),
        ("dangling_source", focused, "anchor", {"source_id": "different"}, {}, "Unresolved source anchor or locator"),
        ("blank_locator", focused, "anchor", {"locator": "  "}, {}, "Unresolved source anchor or locator"),
        ("failed_response", focused, "anchor", {}, {"status_code": 403}, "Focused scope lacks a usable original receipt"),
        ("empty_response", focused, "anchor", {}, {"bytes": 0}, "Focused scope lacks a usable original receipt"),
        ("invalid_digest", focused, "anchor", {}, {"sha256": "not-a-digest"}, "Focused scope lacks a usable original receipt"),
        ("invalid_url", focused, "anchor", {}, {"url": "https://"}, "Focused scope lacks a usable original receipt"),
        ("duplicate_anchor", focused, "anchor", {}, {}, "Duplicate source receipt or anchor"),
        ("pending_without_source", pending, "", {}, {}, None),
        ("pending_with_failed_response", pending, "anchor", {}, {"status_code": 403}, None),
    ]
    comparisons = []
    with TemporaryDirectory(prefix="ai4s-scope-receipts-") as scratch:
        for case, state, references, anchor_update, source_update, expected in requests:
            receipts = deepcopy(base)
            receipts["anchors"][0].update(anchor_update)
            receipts["sources"][0].update(source_update)
            if case == "duplicate_anchor":
                receipts["anchors"].append(receipts["anchors"][0].copy())
            if case == "pending_without_source":
                receipts = None
            before = isolated_result(old, Path(scratch) / case / "before", state, references, receipts)
            after = isolated_result(new, Path(scratch) / case / "after", state, references, receipts)
            assert before == {"exit": 0, "counted": int(state == focused)}
            if expected:
                assert after["exit"] == 1 and after["diagnostic"].startswith(expected), (case, after)
                after["diagnostic"] = expected
            else:
                assert after == before
            comparisons.append({"case": case, "before": before, "after": after})
    return comparisons


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--through", type=int, default=101)
    parser.add_argument("--queue", action="store_true", help="Emit the sorted unresolved IDs as JSON Lines")
    args = parser.parse_args()
    summary, queue, counts = load_full(args.through)
    if args.queue:
        for row in queue:
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
        return
    previous = json.loads(pinned("11_validation/audit_reports/g2_scope_coverage_batch99.json"))
    replay99, _, _ = load_full(99)
    assert replay99 == previous
    old, new = pinned(ENTRY), (ROOT / ENTRY).read_bytes()
    comparisons = fixtures(old, new)
    batch_tally = summary["adjudication_scope_counts"]
    captured = sum(sum(tally.values()) for tally in batch_tally.values())
    print(json.dumps({"baseline": BASELINE, "through": args.through, "legacy_99_summary_reproduced": True,
                      "baseline_script_sha256": sha256(old).hexdigest(), "candidate_script_sha256": sha256(new).hexdigest(),
                      "baseline_demands": summary["total_demands"], "adjudication_rows_checked": captured,
                      "scope_counts": counts, "remaining_by_domain": summary["remaining_by_domain"],
                      "fixtures_passed": len(comparisons), "fixtures": comparisons,
                      "formal_type_admissions_counted": False, "g2": "open"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
