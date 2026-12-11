#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 archive run and reference-region provenance boundaries."""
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
    path for number in range(2, 111)
    if (path := BATCH.parent / f"specialist_batch{number}" / "adjudications.psv").is_file()
)
BASELINE = "b0349fca23a58585c837fd567f76f5334196ceea"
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


def verify_archival_field_list(path):
    raw = path.read_bytes()
    receipts = json.loads((BATCH / "evidence_receipts.json").read_text(encoding="utf-8"))
    source_id = "ENA-RUN-RETURN-FIELDS"
    returned_fields = next(entry for entry in receipts["sources"] if entry["source_id"] == source_id)
    check(hashlib.sha256(raw).hexdigest() == returned_fields["sha256"], "ENA field list receipt hash")
    schema_rows = csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t")
    check(schema_rows.fieldnames == ["columnId", "description", "type"], "ENA field list structure")
    columns = {row["columnId"]: row["type"] for row in schema_rows}
    for anchor in receipts["anchors"]:
        if anchor["source_id"] == source_id:
            for name, field_type in anchor["expected_columns"].items():
                check(columns.get(name) == field_type, name)


def run():
    base_bytes = INPUT.read_bytes()
    original = {row["demand_id"]: row for row in map(json.loads, base_bytes.splitlines())}
    with (BATCH / "adjudications.psv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="|"))
    previous = {}
    for path in PREVIOUS:
        with path.open(encoding="utf-8", newline="") as file:
            previous.update({row["demand_id"]: row for row in csv.DictReader(file, delimiter="|")})
    followups = [row["demand_id"] for row in rows if row["demand_id"] in previous]
    check(not followups, "declared follow-ups only")
    for demand_id in followups:
        check(previous[demand_id]["evidence_state"] == "limited_evidence_pending",
              "prior focused rows excluded")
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
        check(attempt["source_id"] not in sources, "out-of-scope replies excluded")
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
        check(initial["domain"] in {"A02", "A06"}, demand_id)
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
    check(len(rows) == 2, "review batch size")
    check(sum(row["evidence_state"] == "focused_scope_candidate" for row in rows) == 0, "focused items")
    pending = [row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"]
    check(pending == ["DREQ-0048", "DREQ-0223"], "both original evidence scopes still pending")
    summary = {
        "baseline": BASELINE,
        "input_registry_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "reviewed_rows": len(rows),
        "sources": len(sources),
        "anchor_count": len(anchors),
        "by_domain_and_evidence_state": {
            domain: {state: count for (d, state), count in sorted(domain_states.items()) if d == domain}
            for domain in ("A02", "A06")
        },
        "disposition_changes": changes,
        "pending_evidence": pending,
        "followup_ids": followups,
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
    parser.add_argument("--field-file", type=Path, help="also check the original ENA field list")
    args = parser.parse_args()
    if args.field_file:
        verify_archival_field_list(args.field_file)
    output = json.dumps(run(), ensure_ascii=False, indent=2) + '\n'
    if args.write:
        (BATCH / "verification.json").write_text(output, encoding="utf-8")
    else:
        check((BATCH / "verification.json").read_text(encoding="utf-8") == output, "stored summary differs")
    print(output, end="")
