"""Reconcile supplemental scientific scope against the immutable DREQ research baseline."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

PHASE = Path(__file__).resolve().parents[2] / "01_research/phase_05"
BASELINE = PHASE / "specialist/registry.jsonl"
LOCATED = "source_locator_with_bounded_scope"
ALREADY_FOCUSED = "focused_source_interpretation"
SUPPLEMENTED = "focused_scope_candidate"
PENDING = "limited_evidence_pending"


def verify(through_batch=None):
    rows = [json.loads(line) for line in BASELINE.read_text(encoding="utf-8").splitlines()]
    baseline = {row["demand_id"]: row for row in rows}
    if len(baseline) != len(rows):
        raise ValueError("Duplicate demand IDs in the research baseline")

    batches = {}
    counted = set()
    still_pending = set()
    batch_files = sorted(
        PHASE.glob("specialist_batch[0-9]*/adjudications.psv"),
        key=lambda file: int(file.parent.name.removeprefix("specialist_batch")),
    )
    for file in batch_files:
        number = int(file.parent.name.removeprefix("specialist_batch"))
        if through_batch is not None and number > through_batch:
            continue
        with file.open(encoding="utf-8", newline="") as source:
            records = list(csv.DictReader(source, delimiter="|"))
        tally = Counter()
        ids = set()
        for record in records:
            demand_id = record["demand_id"]
            state = record["evidence_state"]
            original = baseline[demand_id]
            if demand_id in ids or demand_id in counted or original["evidence_state"] != LOCATED:
                raise ValueError(f"Overlapping or ineligible scope evidence: {file.parent.name}/{demand_id}")
            if state not in (SUPPLEMENTED, PENDING):
                raise ValueError(f"Unknown supplemental status: {file.parent.name}/{demand_id}/{state}")
            if state == SUPPLEMENTED:
                counted.add(demand_id)
                still_pending.discard(demand_id)
            else:
                still_pending.add(demand_id)
            ids.add(demand_id)
            tally[state] += 1
        batches[file.parent.name] = dict(sorted(tally.items()))

    initial_pending = {key for key, item in baseline.items() if item["evidence_state"] == LOCATED}
    remainder = initial_pending - counted
    per_domain = Counter(baseline[key]["domain"] for key in remainder)
    return {
        "total_demands": len(baseline),
        "baseline_focused_scopes": sum(item["evidence_state"] == ALREADY_FOCUSED for item in rows),
        "baseline_scopes_requiring_supplement": len(initial_pending),
        "supplemental_scopes_verified_by_adjudications": len(counted),
        "scopes_requiring_supplement": len(remainder),
        "reviewed_but_pending_demands": sorted(still_pending),
        "remaining_by_domain": dict(sorted(per_domain.items())),
        "adjudication_scope_counts": batches,
        "formal_type_admissions_counted": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, help="Replay only through this numbered batch")
    args = parser.parse_args()
    print(json.dumps(verify(args.through), ensure_ascii=False, indent=2))
