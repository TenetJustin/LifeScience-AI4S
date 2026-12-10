#!/usr/bin/env python3
"""Check audit-only evidence without creating a supplemental scope decision."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
PHASE = BATCH.parent
REGISTRY = PHASE / "specialist" / "registry.jsonl"
BASELINE = "d05e2d69328a0627fbbcd667012827f329df6fb9"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def read_table(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="|"))


def run(source_cache):
    base_bytes = REGISTRY.read_bytes()
    original = {row["demand_id"]: row for row in map(json.loads, base_bytes.splitlines())}
    audit = json.loads((BATCH / "scope_audit.json").read_text())
    receipts = json.loads((BATCH / "evidence_receipts.json").read_text())
    check(len(original) == 698 and audit["baseline"] == receipts["baseline"] == BASELINE, "fixed baseline")
    supported = set()
    pending = set()
    for number in range(2, 42):
        previous = PHASE / f"specialist_batch{number}" / "adjudications.psv"
        for decision in read_table(previous):
            demand = decision["demand_id"]
            check(demand in original and demand not in supported, f"earlier scope overlap: {demand}")
            state = decision["evidence_state"]
            if state == "focused_scope_candidate":
                supported.add(demand)
                pending.discard(demand)
            else:
                check(state == "limited_evidence_pending", f"earlier status: {demand}")
                pending.add(demand)
    remaining = {
        demand for demand, record in original.items()
        if record["evidence_state"] == "source_locator_with_bounded_scope" and demand not in supported
    }
    domain_counts = dict(sorted(Counter(original[demand]["domain"] for demand in remaining).items()))
    check(len(supported) == audit["prior_scope_supplements"] == 224, "earlier supplemented count")
    check(len(remaining) == audit["remaining_scopes_at_baseline"] == 225, "remaining count")
    check(domain_counts == audit["remaining_scope_counts_by_domain"], "domain accounting")
    check(set(audit["prior_pending_unchanged"]) <= pending, "earlier pending preserved")
    check(set(audit["already_supplemented_excluded"]) <= supported, "earlier focused not repeated")
    for group in audit["scope_exclusions"]:
        for demand in group["unresolved_dreq_ids"]:
            check(demand in remaining and original[demand]["domain"] in group["domains"], demand)
        check(group["reason"], "scope reasons")
    check(read_table(BATCH / "adjudications.psv") == [], "audit-only batch must add no scope rows")
    check(audit["new_scope_supplements"] == audit["formal_admissions"] == 0, "zero scope change")
    check(audit["g2"] == "open", "gate open")

    sources = {row["source_id"]: row for row in receipts["sources"]}
    anchors = {row["id"]: row for row in receipts["anchors"]}
    check(len(sources) == len(receipts["sources"]) and len(anchors) == len(receipts["anchors"]), "unique receipt IDs")
    for source in sources.values():
        check(source["status_code"] == 200 and source["bytes"] > 0 and source["edition"], source["source_id"])
        check(re.fullmatch("[0-9a-f]{64}", source["sha256"]), source["source_id"])
        if source_cache:
            body = (source_cache / f"{source['source_id']}.fetch").read_bytes()
            check(len(body) == source["bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"],
                  f"source bytes: {source['source_id']}")
    for anchor in anchors.values():
        check(anchor["source_id"] in sources and anchor["locator"] and anchor["nearby_text"], anchor["id"])

    rows = read_table(BATCH / "boundary_reviews.psv")
    check([row["demand_id"] for row in rows] == audit["boundary_review_ids"], "specific boundary audit")
    used = set()
    for row in rows:
        demand = row["demand_id"]
        check(demand in remaining and all(value.strip() for value in row.values()), demand)
        expected = original[demand]
        check(row["domain"] == expected["domain"] and row["initial_evidence_state"] == expected["evidence_state"],
              f"original role preserved: {demand}")
        check(row["target_observation_unit"] == expected["observation_unit"], f"original unit: {demand}")
        cited = set(row["source_anchor_ids"].split(","))
        check(cited <= anchors.keys(), f"anchor roles: {demand}")
        used.update(cited)
    check(used == anchors.keys(), "all anchors substantiate a review")
    attempts = json.loads((BATCH / "retrieval_notes.json").read_text())
    for attempt in attempts:
        check(attempt["source_id"] not in sources and attempt["result"], "rejected source reason")
        check(set(attempt["substitute_anchor_ids"]) <= anchors.keys(), "source alternatives")

    return {
        "baseline": BASELINE,
        "input_registry_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "reviewed_rows": 0,
        "boundary_review_ids": [row["demand_id"] for row in rows],
        "unresolved_prior_preserved": list(audit["prior_pending_unchanged"]),
        "new_scope_supplements": 0,
        "supplemented_scopes_at_baseline": len(supported),
        "scopes_requiring_supplement": len(remaining),
        "sources": len(sources),
        "anchor_count": len(anchors),
        "rejected_source_attempts": len(attempts),
        "formal_admissions": 0,
        "g2": "open",
        "status": "boundary_rejections_and_full_scope_accounting_verified",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the deterministic verification summary")
    parser.add_argument("--source-cache", type=Path, help="check bytes of source response files named SOURCE_ID.fetch")
    args = parser.parse_args()
    result = json.dumps(run(args.source_cache), ensure_ascii=False, indent=2) + "\n"
    if args.write:
        (BATCH / "verification.json").write_text(result, encoding="utf-8")
    else:
        check((BATCH / "verification.json").read_text(encoding="utf-8") == result, "stored verification differs")
    print(result, end="")
