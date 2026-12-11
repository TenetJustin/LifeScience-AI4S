#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 public water-quality field and restoration evidence review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 84))
BASELINE = "db01baf63706ad4f15d064243b1edd306586d7ed"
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
    def chapter_text(first_page, last_page):
        return subprocess.check_output(["pdftotext", "-f", str(first_page), "-l", str(last_page), "-layout",
                                       captured("WETLAND-SFWMD-2026-CH5B"), "-"], text=True)

    check("Autosampler data are preferentially used" in chapter_text(7, 7),
          "official chapter documents sampled water data for summaries")
    values = chapter_text(14, 14)
    check(all(label in values for label in ("Flow-weighted Mean Inflow TP (µg/L)",
                                           "Flow-weighted Mean Outflow TP (µg/L)")),
          "same aggregate scale and separately labelled inlet and outlet")
    published = json.loads(captured("RESTORE-KISSIMMEE-DO-REGISTERED").read_text(encoding="utf-8"))["message"]
    check(published["DOI"] == "10.1111/rec.12058" and
          all(label in published["abstract"] for label in ("3 years before construction", "up to 8 years after",
                                                           "seven relatively unimpacted streams", "mg/L")),
          "publisher-deposited author abstract confirms windows, unit and comparator")
    author = captured("FARM-FIELD-WIND-2014-PUB").read_bytes()
    check(b"Live shelterbelts are common elements" in author and b"wind speed reduction efficiency" in author,
          "publisher-available abstract confirms outcome only")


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
    focused_ids = {"DREQ-0503", "DREQ-0505"}
    pending_id = "DREQ-0412"
    check(set(sources_of_record) == focused_ids | {pending_id} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    wetlands = sources_of_record["DREQ-0503"]
    check((wetlands["report"], wetlands["chapter"], wetlands["observation_water_year"]) ==
          ("2026 South Florida Environmental Report", "5B", 2025) and
          (wetlands["water_year_start"], wetlands["water_year_end"]) == ("2024-05-01", "2025-04-30") and
          (wetlands["medium"], wetlands["measurement"], wetlands["reported_unit"]) ==
          ("surface water", "total phosphorus concentration", "µg/L") and
          wetlands["surface_sample_inputs_documented"] and not wetlands["raw_sample_concentrations_or_coordinates_retrieved"],
          "measured water origin and explicitly aggregated annual concentration")
    event = sources_of_record["DREQ-0505"]
    check(event["publication_doi"] == "10.1111/rec.12058" and event["reported_unit"] == "mg/L" and
          (event["pre_project_observation_years"], event["post_project_observation_years_up_to"],
           event["external_reference_stream_count"]) == (3, 8, 7) and
          not event["pre_channelization_local_values_documented"] and
          not event["individual_samples_or_exact_site_join_verified"] and not event["causal_result_recomputed_or_signed_off"],
          "before and after periods, external reference and historical limits")
    shelter = sources_of_record[pending_id]
    check(shelter["publication_doi"] == "10.1007/s10457-013-9671-4" and
          not shelter["exact_matched_open_control_verified"] and not shelter["cataloged_release_for_paired_site_results_verified"],
          "same-window independent field reference remains pending")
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
        check((demand_id, initial["domain"]) in {("DREQ-0503", "A09"), ("DREQ-0505", "A09"), ("DREQ-0412", "A08")}, demand_id)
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
    check(len(rows) == 3 and not followups, "three new demand reviews")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          focused_ids, "two bounded scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          {pending_id}, "field comparison reference remains pending")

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
