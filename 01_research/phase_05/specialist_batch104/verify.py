#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 sea-ice observation and joint marine model metadata review batch."""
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
                 for batch in range(2, 104))
BASELINE = "e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef"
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
        return (source_cache / f"{source_id}.fetch").read_bytes()

    def document_text(source_id):
        return subprocess.run(
            ["pdftotext", "-raw", str(source_cache / f"{source_id}.fetch"), "-"],
            check=True, capture_output=True, text=True,
        ).stdout

    fischer = document_text("SEAICE-FISCHER-AWI-AUTHOR-PAPER")
    check("10.1017/S0954102012001150" in fischer and "Table II. Physico-chemical properties" in fischer
          and "Ikaite values are from ice cores" in fischer and "ice cores adjacent to the sackholes" in fischer
          and "DON35 DOC35 Ikaite TA35" in fischer, "source caption and chemical-role columns")
    other_study = document_text("SEAICE-RYSGAARD-OFFICIAL-PAPER")
    check("Triplicate separate cores" in other_study and "three separate cores collected" in other_study,
          "independent natural field samples in the comparison")
    separate = captured("OCEAN-JOINT-FIG2-PUBLISHER-TEXT").decode()
    combined = captured("OCEAN-JOINT-FIG3-PUBLISHER-TEXT").decode()
    check("single-objective prioritization" in separate and
          "joint biodiversity–food provisioning prioritization" in combined and
          "same weight as food provisioning" in combined, "published comparisons include both objective sets")
    doi = json.loads(captured("OCEAN-JOINT-DRYAD-DOI-META"))["data"]["attributes"]
    release = json.loads(captured("OCEAN-JOINT-DRYAD-V5-FIXED"))
    check(doi["doi"] == "10.25349/d9n89m" and str(doi["version"]) == str(release["versionNumber"]) == "5"
          and release["publicationDate"] == "2021-05-18" and release["versionStatus"] == "submitted"
          and release["versionChanges"] == "metadata_changed"
          and any(ref["relatedIdentifier"] == "10.1038/s41586-021-03371-z" for ref in doi["relatedIdentifiers"]),
          "Dryad fixed version and linked publication")
    files = json.loads(captured("OCEAN-JOINT-DRYAD-V5-FILES-OFFICIAL"))["_embedded"]["stash:files"]
    paths = {record["path"] for record in files}
    check({"biodiversity_ranking.tif", "food_ranking.tif", "multiobjective_ranking_equal_weights.tif"} <= paths,
          "pinned archive declares individually and jointly ranked assets")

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
          "previously unresolved candidate ids on fixed queue")
    check(set(sources_of_record) == {"DREQ-0078", "DREQ-0690"}
          and not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    ice = sources_of_record["DREQ-0078"]
    check(ice["field_observation_doi"] == "10.1017/S0954102012001150"
          and ice["within_sampling_event_context_and_mineral_verified"]
          and ice["alkalinity_is_context_proxy_confirmed"]
          and not ice["physical_specimen_equivalence_verified"]
          and not ice["direct_substrate_identity_and_quantity_paired_verified"],
          "direct field co-event without a specific precursor assay")
    ocean = sources_of_record["DREQ-0690"]
    check((ocean["archive_doi"], ocean["archive_version"], ocean["archive_version_api_id"]) ==
          ("10.25349/d9n89m", 5, 120376)
          and ocean["plausible_separate_primary_domain_candidates"] == {"A": ["A06", "A08"], "E": ["E02", "E04"]}
          and ocean["cross_layer_scientific_output_verified"]
          and ocean["ecology_fishery_single_vs_joint_scenario_comparison_verified"]
          and not ocean["science_loss_on_relation_preserving_split_verified"]
          and not ocean["auxiliary_category_eligibility_verified"], "scope of published joint output and R01 limit")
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
        check((demand_id, initial["domain"]) in {("DREQ-0078", "A02"), ("DREQ-0690", "A00")}, demand_id)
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
    check(len(rows) == 2 and followups == [
        {"demand_id": "DREQ-0078", "previous_batch": "specialist_batch98", "prior_state": "limited_evidence_pending",
         "new_state": "limited_evidence_pending"},
        {"demand_id": "DREQ-0690", "previous_batch": "specialist_batch100", "prior_state": "limited_evidence_pending",
         "new_state": "limited_evidence_pending"},
    ], "both earlier unresolved decisions are kept")
    check(not any(row["evidence_state"] == "focused_scope_candidate" for row in rows),
          "material new original evidence does not satisfy all original scope requirements")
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
