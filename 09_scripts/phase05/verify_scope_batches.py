"""Reconcile supplemental scientific scope against the immutable DREQ research baseline."""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

PHASE = Path(__file__).resolve().parents[2] / "01_research/phase_05"
BASELINE = PHASE / "specialist/registry.jsonl"
LOCATED = "source_locator_with_bounded_scope"
ALREADY_FOCUSED = "focused_source_interpretation"
SUPPLEMENTED = "focused_scope_candidate"
PENDING = "limited_evidence_pending"


def index_receipts(file):
    path = file.with_name("evidence_receipts.json")
    document = json.loads(path.read_text(encoding="utf-8"))
    sources = {source["source_id"]: source for source in document["sources"]}
    anchors = {anchor["id"]: anchor for anchor in document["anchors"]}
    if len(sources) != len(document["sources"]) or len(anchors) != len(document["anchors"]):
        raise ValueError(f"Duplicate source receipt or anchor: {path}")
    return sources, anchors


def source_references(record, receipts, location):
    references = [value.strip() for value in (record.get("source_anchor_ids") or "").split(",") if value.strip()]
    focused = record["evidence_state"] == SUPPLEMENTED
    if not references:
        if focused:
            raise ValueError(f"Focused scope lacks a source anchor: {location}")
        return []
    sources, anchors = receipts
    for reference in references:
        anchor = anchors.get(reference, {})
        locator = anchor.get("locator")
        if not locator or (isinstance(locator, str) and not locator.strip()) or anchor.get("source_id") not in sources:
            raise ValueError(f"Unresolved source anchor or locator: {location}/{reference}")
        source = sources[anchor["source_id"]]
        if focused and not is_successful_receipt(source):
            raise ValueError(f"Focused scope lacks a usable original receipt: {location}/{reference}")
    return references


def is_successful_receipt(source):
    status, size, digest = (source.get(key) for key in ("status_code", "bytes", "sha256"))
    url = source.get("url")
    return (type(status) is int and 200 <= status < 300 and type(size) is int and size > 0
            and isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest) is not None
            and isinstance(url, str) and url.startswith(("https://", "http://")) and bool(urlsplit(url).hostname))


def reconcile(through_batch=None):
    rows = [json.loads(line) for line in BASELINE.read_text(encoding="utf-8").splitlines()]
    baseline = {row["demand_id"]: row for row in rows}
    if len(baseline) != len(rows):
        raise ValueError("Duplicate demand IDs in the research baseline")

    batches = {}
    counted = set()
    still_pending = set()
    history = defaultdict(list)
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
        receipts = index_receipts(file) if any(row.get("source_anchor_ids") for row in records) else ({}, {})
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
            references = source_references(record, receipts, f"{file.parent.name}/{demand_id}")
            history[demand_id].append({"batch": number, "state": state, "source_anchors": references})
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
    summary = {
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
    return summary, baseline, history


def verify(through_batch=None):
    summary, _, _ = reconcile(through_batch)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, help="Replay only through this numbered batch")
    args = parser.parse_args()
    print(json.dumps(verify(args.through), ensure_ascii=False, indent=2))
