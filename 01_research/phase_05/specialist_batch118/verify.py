#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 same-object external hatching observations with separate dated windows review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import html
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 118))
BASELINE = "0bc80a715e31709b5e26daa6e50b83fb62ab3d00"
DISPOSITIONS = {
    "independent_data_type_candidate",
    "hold_type_boundary",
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


    def source_text(source_id):
        payload = (source_cache / f"{source_id}.fetch").read_text(encoding="utf-8")
        return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", payload)).split())

    barred = source_text("OBS-CORNELL-BARRED-OWL-TEXTUAL-TIMELINE")
    match = re.search(
        r"April 8, 2017: Egg #2 Pips and Hatches Overnight (.*?) April 6, 2017:",
        barred,
    )
    check(match is not None, "fixed historical event entry")
    entry = match.group(1)
    check("The first visible pip on egg #2 was spotted late at night on April 7th" in entry
          and "the second chick fully emerged from its shell in the early morning of April 8th" in entry,
          "same ordinal and separate calendar-day parts for two actual visible stages")
    check("Third Owlet Pipping and hatches" in barred and "The youngest chick hatched out later in the day" in barred,
          "separate within-program check")
    horned = source_text("OBS-CORNELL-GREAT-HORNED-OWL-TEXTUAL-TIMELINE")
    hawk = source_text("OBS-CORNELL-REDTAILED-HAWK-TEXTUAL-TIMELINE")
    check("the first pip, or break in the egg, was noticed on February 17" in horned
          and "completed the hatching process on the morning on February 19" in horned,
          "distinct program documents actually seen stage and completion")
    check("After its egg began pipping on April 24" in hawk and "revealed in full" in hawk,
          "first fully seen is separated from precise onset")
    for source in sources:
        payload = (source_cache / f"{source['source_id']}.fetch").read_text(encoding="utf-8")
        stamp = re.search(r'article:modified_time" content="([^"]+)"', payload)
        check(stamp is not None and stamp.group(1) == source["page_modified_at_as_displayed"],
              "captured archive revision metadata")

def run():
    base_bytes = INPUT.read_bytes()
    original = {row["demand_id"]: row for row in map(json.loads, base_bytes.splitlines())}
    with (BATCH / "adjudications.psv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="|"))
    previous = {}
    previously_focused = set()
    for path in PREVIOUS:
        with path.open(encoding="utf-8", newline="") as file:
            for record in csv.DictReader(file, delimiter="|"):
                demand_id = record["demand_id"]
                previous[demand_id] = dict(record, previous_batch=path.parent.name)
                if record["evidence_state"] == "focused_scope_candidate":
                    previously_focused.add(demand_id)
    check(previously_focused.isdisjoint(row["demand_id"] for row in rows),
          "earlier focused IDs cannot be counted again")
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
    sources_of_record = {entry["demand_id"]: entry for entry in receipts["recorded_identities"]}
    inputs = receipts["input_queue"]
    queue = BATCH.parents[2] / inputs["path"]
    raw_queue = queue.read_bytes()
    check(hashlib.sha256(raw_queue).hexdigest() == inputs["sha256"], "fixed unresolved queue bytes")
    pending_queue = {entry["demand_id"]: entry for entry in map(json.loads, raw_queue.splitlines())}
    check(all(pending_queue[row["demand_id"]]["scope_status"] == inputs["candidate_status"] for row in rows),
          "previously unresolved candidate ID on fixed queue")
    check(set(sources_of_record) == {"DREQ-0130"}
          and not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    record = sources_of_record["DREQ-0130"]
    check(record["decisive_source_id"] == "OBS-CORNELL-BARRED-OWL-TEXTUAL-TIMELINE"
          and record["decisive_entry_year"] == 2017
          and record["distinctive_object_ordinal_links_both_external_stages"]
          and record["both_external_observation_windows_independently_located_in_same_record"]
          and not record["exact_event_transition_instant_verified"]
          and not record["complete_continuous_individual_record_verified"]
          and not record["individual_raw_observations_or_media_retrieved"]
          and not record["internal_embryo_or_lineage_evidence_verified"],
          "bounded and linked macro observation")
    attempts = json.loads((BATCH / "retrieval_notes.json").read_text(encoding="utf-8"))
    for attempt in attempts:
        check(attempt["source_id"] not in sources, "ineligible responses excluded")
        check(set(attempt["substitute_anchor_ids"]) <= set(anchors), "alternate evidence to locate")
        check((attempt["http_status"] is not None or attempt["diagnostic"]) and attempt["result"],
              "actual retrieval limitation")
    anchor_ids_used = set()
    domain_states = Counter()
    changes = []
    followups = []
    for row in rows:
        demand_id = row["demand_id"]
        check(all(value and value.strip() for value in row.values()), f"empty field {demand_id}")
        check(row["observation_unit"] != row["evaluation_unit"], f"distinct field scope {demand_id}")
        check(row["reference_and_partition_scope"].strip(), f"explicit reference and partition {demand_id}")
        initial = original[demand_id]
        check((demand_id, initial["domain"]) in {("DREQ-0130", "A03")}, demand_id)
        prior = previous.get(demand_id)
        if prior is not None:
            check(prior["evidence_state"] == "limited_evidence_pending", demand_id)
            followups.append({"demand_id": demand_id, "previous_batch": prior["previous_batch"],
                              "prior_state": prior["evidence_state"], "new_state": row["evidence_state"]})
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
    check(len(rows) == 1 and followups == [
        {"demand_id": "DREQ-0130", "previous_batch": "specialist_batch116", "prior_state": "limited_evidence_pending",
         "new_state": "focused_scope_candidate"},
    ], "history and new branch review both remain traceable")
    check(rows[0]["type_disposition"] == "split_by_observation_unit_or_evidence"
          and rows[0]["evidence_state"] == "focused_scope_candidate",
          "only the bounded externally visible temporal branch is verified")
    summary = {
        "baseline": BASELINE,
        "input_registry_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "reviewed_rows": len(rows),
        "sources": len(sources),
        "anchor_count": len(anchors),
        "by_domain_and_evidence_state": {
            domain: {state: count for (d, state), count in sorted(domain_states.items()) if d == domain}
            for domain in sorted({domain for domain, _ in domain_states})
        },
        "disposition_changes": changes,
        "previous_pending_followups": followups,
        "newly_focused_demands": [row["demand_id"] for row in rows
                                  if row["evidence_state"] == "focused_scope_candidate"],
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
