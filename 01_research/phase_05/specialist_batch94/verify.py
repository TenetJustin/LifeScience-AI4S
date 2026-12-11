#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 curated release and nomenclatural voucher indexes review batch."""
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
                 for batch in range(2, 94))
BASELINE = "a2e57102682b81c0a940c65307bc0b5bb85c890a"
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


    def captured(source_id):
        return source_cache / f"{source_id}.fetch"
    published = list(csv.DictReader(captured("PROTEIN-OVAL-INDEX-REVIEW-AND-LENGTH")
                                    .read_text(encoding="utf-8").splitlines(), delimiter="\t"))
    check(len(published) == 1 and published[0]["Entry"] == "P01012" and published[0]["Entry version"] == "211" and
          published[0]["Organism (ID)"] == "9031" and published[0]["Reviewed"] == "reviewed" and
          published[0]["Length"].isdigit() and "Sequence" not in published[0], "restricted metadata only")
    history = list(csv.DictReader(captured("PROTEIN-OVAL-UNISAVE-METADATA")
                                  .read_text(encoding="utf-8").splitlines(), delimiter="\t"))
    check([(row["Entry version"], row["Sequence version"]) for row in history[:2]] ==
          [("211", "2"), ("210", "2")] and history[0]["Number"] == "2026_04/2026_04",
          "distinct counters in UniSave history")
    primary = captured("BOTANY-IPNI-ACCEPTED-INDEX").read_bytes()
    check(b"Herb. Linn. No. 144.1" in primary and b"lectotype" in primary, "IPNI names the actual lectotype")
    taxonomy = json.loads(captured("BOTANY-GBIF-SPECIES-ENTRY").read_text(encoding="utf-8"))
    check((taxonomy["key"], taxonomy["scientificName"]) == (3189767, "Plantago major L."), "GBIF taxonomy identity")
    aggregate = json.loads(captured("BOTANY-GBIF-VOUCHER-COUNTS-NO-ROWS").read_text(encoding="utf-8"))
    check(aggregate["count"] > 0 and aggregate["results"] == [], "aggregate endpoint returns no specimen rows")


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
    expected = {"DREQ-0052", "DREQ-0212"}
    check(set(sources_of_record) == expected and not receipts["payload_retrieved"] and
          not receipts["formal_admissions"], "documentary evidence only")
    index = sources_of_record["DREQ-0052"]
    check((index["accession"], index["entry_name"], index["taxon_id"], index["entry_version"]) ==
          ("P01012", "OVAL_CHICK", 9031, 211) and
          index["archival_reference_version_number"] == index["previous_archival_reference_version_number"] == 2 and
          index["previous_entry_version"] == 210 and index["database_release"] == "2026_04" and
          index["reviewed"] and index["length_metadata_attribute_verified"] and
          not index["specific_protein_sequence_or_function_retrieved"] and
          not index["per_residue_confirmation_or_formal_type_admission"], "registered object and separate revisions")
    release = sources["PROTEIN-OVAL-INDEX-REVIEW-AND-LENGTH"]
    check(release["verified_public_response_headers"] == {"x-uniprot-release": "2026_04",
                                                          "x-uniprot-release-date": "04-November-2026"} and
          release["header_probe_response_body_sha256"] == release["sha256"], "public release headers match the audited TSV")
    taxon = sources_of_record["DREQ-0212"]
    check((taxon["ipni_number"], taxon["type_voucher"], taxon["gbif_name_usage"], taxon["checklist_displayed_year"]) ==
          ("321286-2", "LINN 144.1", 3189767, 2026) and taxon["gbif_aggregate_has_no_occurrence_rows"] and
          not taxon["type_marker_or_marker_to_voucher_evidence_verified"] and
          not taxon["specific_marker_sequence_and_coordinates_retrieved"], "nomenclatural evidence is independent of molecular identification")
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
        check((demand_id, initial["domain"]) in {("DREQ-0052", "A02"), ("DREQ-0212", "A06")}, demand_id)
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
    check(len(rows) == 2 and not followups, "two new reviews")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          {"DREQ-0052"}, "one fully documented index scope")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          {"DREQ-0212"}, "nomenclatural evidence cannot substitute for specimen identification evidence")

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
