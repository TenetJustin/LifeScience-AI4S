#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 medical/pharmacy review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(
    path for number in range(2, 25)
    if (path := BATCH.parent / f"specialist_batch{number}" / "adjudications.psv").is_file()
)
BASELINE = "325ca9ccb5e7c6c93492fbd4016a48539ad08b6b"
DISPOSITIONS = {
    "independent_data_type_candidate",
    "linked_composite_if_independently_delivered",
    "split_by_observation_unit_or_evidence",
    "metadata_or_reference_entity",
    "semantic_or_evidence_relation",
    "hold_type_boundary",
}
EVIDENCE_STATES = {"focused_scope_candidate", "limited_evidence_pending"}


def check(condition, label):
    if not condition:
        raise ValueError(label)


def run():
    base_bytes = INPUT.read_bytes()
    original = {row["demand_id"]: row for row in map(json.loads, base_bytes.splitlines())}
    with (BATCH / "adjudications.psv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="|"))
    previous = {}
    for path in PREVIOUS:
        with path.open(encoding="utf-8", newline="") as file:
            previous.update({row["demand_id"]: row for row in csv.DictReader(file, delimiter="|")})
    check(previous.keys().isdisjoint(row["demand_id"] for row in rows), "earlier adjudicated IDs")
    scope = json.loads((BATCH / "scope_selection.json").read_text(encoding="utf-8"))
    taxonomy = BATCH.parents[2] / scope["taxonomy_reference"]
    nodes = {node["node_id"]: node["name_zh"]
             for node in json.loads(taxonomy.read_text(encoding="utf-8"))["nodes"]}
    check(nodes[scope["screened_domain"]] == scope["screened_name"] and
          nodes[scope["review_domain"]] == scope["review_name"], "baseline domain names")
    check(scope["baseline"] == BASELINE, "scope selection baseline")
    screened_remaining = sum(
        row["domain"] == scope["screened_domain"]
        and row["evidence_state"] == "source_locator_with_bounded_scope"
        and previous.get(key, {}).get("evidence_state") != "focused_scope_candidate"
        for key, row in original.items()
    )
    check(screened_remaining == scope["screened_remaining"], "screened domain queue")
    receipts = json.loads((BATCH / "evidence_receipts.json").read_text(encoding="utf-8"))
    sources = {entry["source_id"]: entry for entry in receipts["sources"]}
    anchors = {entry["id"]: entry for entry in receipts["anchors"]}
    check(receipts["baseline"] == BASELINE and len(original) == 698, "baseline")
    check(len(rows) == len({row["demand_id"] for row in rows}), "unique DREQ IDs")
    check(len(sources) == len(receipts["sources"]) and len(anchors) == len(receipts["anchors"]), "unique evidence IDs")
    for source in sources.values():
        check(source["status_code"] == 200 and source["bytes"] > 0, source["source_id"])
        check(re.fullmatch(r"[0-9a-f]{64}", source["sha256"]), source["source_id"])
        check(source["effective_url"].startswith("https://") and source["edition"], source["source_id"])
    for anchor in anchors.values():
        check(anchor["source_id"] in sources and anchor["locator"] and anchor["nearby_text"], anchor["id"])
    attempts = json.loads((BATCH / "retrieval_notes.json").read_text(encoding="utf-8"))
    for attempt in attempts:
        check(attempt["source_id"] not in sources, "ineligible responses excluded")
        check(set(attempt["substitute_anchor_ids"]) <= set(anchors), "alternate evidence to locate")
        check((attempt.get("actual_page_title") or attempt.get("error")) and attempt["result"],
              "actual retrieval limitation")
    anchor_ids_used = set()
    domain_states = Counter()
    changes = []
    for row in rows:
        demand_id = row["demand_id"]
        check(all(value and value.strip() for value in row.values()), f"empty field {demand_id}")
        check(row["observation_unit"] != row["evaluation_unit"], f"distinct field scope {demand_id}")
        check(row["reference_and_partition_scope"].strip(), f"explicit reference and partition {demand_id}")
        check(row["scientific_asset_independence"].strip() and row["near_neighbor_boundary"].strip(),
              f"asset independence and semantic boundary {demand_id}")
        initial = original[demand_id]
        check(initial["domain"] == "A05", demand_id)
        check(initial["evidence_state"] == "source_locator_with_bounded_scope", demand_id)
        check(initial["admission"] == "candidate_only", demand_id)
        check(row["type_disposition"] in DISPOSITIONS, demand_id)
        check(row["evidence_state"] in EVIDENCE_STATES, demand_id)
        domain_states.update([(initial["domain"], row["evidence_state"])])
        anchor_ids = row["source_anchor_ids"].split(",")
        check(len(anchor_ids) == len(set(anchor_ids)) and set(anchor_ids) <= anchors.keys(), demand_id)
        anchor_ids_used.update(anchor_ids)
        if row["type_disposition"] != initial["type_disposition"]:
            changes.append(
                {"demand_id": demand_id, "prior": initial["type_disposition"], "proposed": row["type_disposition"]}
            )
    check(anchor_ids_used == set(anchors), "all anchors mapped to questions")
    check({entry["source_id"] for entry in anchors.values()} == set(sources), "all sources used")
    check(len(rows) == 7, "review batch size")
    check(sum(row["evidence_state"] == "focused_scope_candidate" for row in rows) == 6, "focused items")
    pending = [row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"]
    check(pending == ["DREQ-0209"], "unverified counterpart evidence remains pending")
    summary = {
        "baseline": BASELINE,
        "input_registry_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "reviewed_rows": len(rows),
        "sources": len(sources),
        "anchor_count": len(anchors),
        "by_domain_and_evidence_state": {
            domain: {state: count for (d, state), count in sorted(domain_states.items()) if d == domain}
            for domain in ("A05",)
        },
        "disposition_changes": changes,
        "pending_evidence": pending,
        "screened_domain": scope["screened_domain"],
        "review_domain": scope["review_domain"],
        "rejected_source_attempts": len(attempts),
        "task_evidence_coverage": {
            "05.02_observation_units_and_context": len(rows),
            "05.11_evaluation_units_and_partition_conditions": len(rows),
        },
        "formal_admissions": 0,
        "g2": "open",
        "status": "structure_ids_receipts_cross_references_verified",
    }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update the stored deterministic summary")
    args = parser.parse_args()
    output = json.dumps(run(), ensure_ascii=False, indent=2) + '\n'
    if args.write:
        (BATCH / "verification.json").write_text(output, encoding="utf-8")
    else:
        check((BATCH / "verification.json").read_text(encoding="utf-8") == output, "stored summary differs")
    print(output, end="")
