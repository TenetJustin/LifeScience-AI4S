#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 archived review tasks and research record metadata review batch."""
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
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 28))
BASELINE = "84eaf727bad9cda65232a0d6c3aee89d8f3a2bd4"
DISPOSITIONS = {
    "independent_data_type_candidate",
    "linked_composite_if_independently_delivered",
    "split_by_observation_unit_or_evidence",
    "metadata_or_reference_entity",
    "semantic_or_evidence_relation",
}
EVIDENCE_STATES = {"focused_scope_candidate", "limited_evidence_pending"}


def check(condition, label):
    if not condition:
        raise ValueError(label)


def check_cached_sources(sources, source_cache):
    for source in sources:
        path = source_cache / f"{source['source_id']}.fetch"
        payload = path.read_bytes()
        check(len(payload) == source["bytes"], f"received byte count: {path.name}")
        digest = hashlib.sha256(payload).hexdigest()
        check(digest == source["sha256"], f"received SHA-256: {path.name}")


def run():
    base_bytes = INPUT.read_bytes()
    original = {row["demand_id"]: row for row in map(json.loads, base_bytes.splitlines())}
    with (BATCH / "adjudications.psv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="|"))
    with (BATCH / "baseline_rechecks.psv").open(encoding="utf-8", newline="") as file:
        rechecks = list(csv.DictReader(file, delimiter="|"))
    previous = {}
    earlier_rechecks = set()
    for path in PREVIOUS:
        with path.open(encoding="utf-8", newline="") as file:
            previous.update({row["demand_id"]: row for row in csv.DictReader(file, delimiter="|")})
        recheck_path = path.with_name("baseline_rechecks.psv")
        if recheck_path.exists():
            with recheck_path.open(encoding="utf-8", newline="") as file:
                earlier_rechecks.update(row["demand_id"] for row in csv.DictReader(file, delimiter="|"))
    check(previous.keys().isdisjoint(row["demand_id"] for row in rows), "earlier adjudicated IDs")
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
        check((attempt["http_status"] is not None or attempt["diagnostic"]) and attempt["result"],
              "actual retrieval limitation")
    anchor_ids_used = set()
    domain_states = Counter()
    changes = []
    for row in rows:
        demand_id = row["demand_id"]
        check(all(value and value.strip() for value in row.values()), f"empty field {demand_id}")
        check(row["observation_unit"] != row["evaluation_unit"], f"distinct field scope {demand_id}")
        check(row["reference_and_partition_scope"].strip(), f"explicit reference and partition {demand_id}")
        initial = original[demand_id]
        check(initial["domain"] == "A10", demand_id)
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
    rechecked = []
    for row in rechecks:
        demand_id = row["demand_id"]
        check(all(value and value.strip() for value in row.values()), f"empty recheck field {demand_id}")
        check(demand_id not in rechecked and demand_id not in earlier_rechecks and demand_id not in previous,
              f"repeated recheck {demand_id}")
        check(demand_id not in {entry["demand_id"] for entry in rows}, f"distinct review metrics {demand_id}")
        initial = original[demand_id]
        check(initial["domain"] in {"A06", "A10"} and initial["admission"] == "candidate_only", demand_id)
        check(initial["evidence_state"] == row["prior_evidence_state"] == "focused_source_interpretation", demand_id)
        references = row["source_anchor_ids"].split(",")
        check(len(references) == len(set(references)) and set(references) <= anchors.keys(), demand_id)
        anchor_ids_used.update(references)
        rechecked.append(demand_id)
    check(len(rechecked) == 6, "already focused review coverage")
    version_check = receipts["cordex_version_check"]
    check(version_check["api_response_source_id"] in sources and version_check["concept_doi"], "version API")
    versions = version_check["versions"]
    check(len(versions) == 2 and len({version["doi"] for version in versions}) == 2, "two version records")
    check(all(version["doi"] != version_check["concept_doi"] for version in versions), "concept DOI separate")
    check([version["api_version"] for version in versions] == [None, "v2"], "observed version field")
    check([version["display_version"] for version in versions] == ["v1", "v2"], "observed version displays")
    check(all(version["landing_page_source_id"] in sources for version in versions), "version landing page receipts")
    check(anchor_ids_used == set(anchors), "all anchors mapped to questions")
    check({entry["source_id"] for entry in anchors.values()} == set(sources), "all sources used")
    check(len(rows) == 2, "review batch size")
    check(sum(row["evidence_state"] == "focused_scope_candidate" for row in rows) == 1, "focused items")
    summary = {
        "baseline": BASELINE,
        "input_registry_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "reviewed_rows": len(rows),
        "total_current_batch_reviews": len(rows) + len(rechecked),
        "previously_focused_independent_rechecks": rechecked,
        "sources": len(sources),
        "anchor_count": len(anchors),
        "by_domain_and_evidence_state": {
            domain: {state: count for (d, state), count in sorted(domain_states.items()) if d == domain}
            for domain in ("A10",)
        },
        "disposition_changes": changes,
        "pending_evidence": [row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"],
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
    parser.add_argument("--source-cache", type=Path,
                        help="verify downloaded bytes named SOURCE_ID.fetch in this directory")
    args = parser.parse_args()
    if args.source_cache:
        receipts = json.loads((BATCH / "evidence_receipts.json").read_text(encoding="utf-8"))
        check_cached_sources(receipts["sources"], args.source_cache)
    output = json.dumps(run(), ensure_ascii=False, indent=2) + '\n'
    if args.write:
        (BATCH / "verification.json").write_text(output, encoding="utf-8")
    else:
        check((BATCH / "verification.json").read_text(encoding="utf-8") == output, "stored summary differs")
    print(output, end="")
