#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 non-biological simulation trajectories and historical wolf–moose observations review batch."""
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
                 for batch in range(2, 76))
BASELINE = "e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4"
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
    raw_metadata = json.loads(captured("WATER-MOS2-ARCHIVE-METADATA").read_text(encoding="utf-8"))
    check(raw_metadata["id"] == 6963217 and raw_metadata["doi"] == "10.5281/zenodo.6963217" and
          raw_metadata["metadata"]["relations"]["version"][0]["index"] == 1,
          "fixed source release and its recorded version index")
    raw_document = captured("WATER-MOS2-EXACT-DOCUMENTATION").read_bytes()
    check(b"time evolution of the forces, atomic positions and energies" in raw_document,
          "documented raw trajectory fields")
    bulk_paper = captured("WATER-BURST-NATURE-ARTICLE").read_bytes()
    check(b"10.5281/zenodo.7646486" in bulk_paper and b"trajectory was outputted every" in bulk_paper and
          b"time step" in bulk_paper, "article records both clocks and the precise linked archive")
    bulk_release = json.loads(captured("WATER-BURST-ARCHIVE-V1").read_text(encoding="utf-8"))
    later_release = json.loads(captured("WATER-BURST-ARCHIVE-V2").read_text(encoding="utf-8"))
    check((bulk_release["id"], later_release["id"]) == (7646486, 8152491) and
          bulk_release["conceptdoi"] == later_release["conceptdoi"] and
          {"original_dp_space_1.mat", "original_hh_space_1.mat"} <= {entry["key"] for entry in bulk_release["files"]},
          "outputs are in the exact cited release metadata")
    authors = captured("WOLF-TOP-DOWN-PMC").read_bytes()
    check(b"40 consecutive years" in authors and b"unmanipulated, terrestrial systems" in authors,
          "original monitored series provenance")
    jost = json.loads(captured("WOLF-JOST-OPENALEX").read_text(encoding="utf-8"))
    words = {index: token for token, positions in jost["abstract_inverted_index"].items() for index in positions}
    abstract = " ".join(words[index] for index in sorted(words))
    check("to the observed kill rates" in abstract and "functional response is clearly ratio-dependent" in abstract,
          "observed predation rate and separately identified fitted relationship")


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
    check(set(sources_of_record) == {"DREQ-0072", "DREQ-0075", "DREQ-0623"} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    trajectory = sources_of_record["DREQ-0072"]
    check((trajectory["archive_doi"], trajectory["record_id"], trajectory["archive_zero_based_version_index"]) ==
          ("10.5281/zenodo.6963217", 6963217, 1) and
          trajectory["documented_timeseries_fields"] == ["atomic positions", "forces", "energies"] and
          trajectory["ordinary_physical_system_only"] and not trajectory["latest_release_claimed"] and
          not trajectory["raw_snapshot_or_sampling_step_verified"], "fixed documented coordinate-state scope")
    bulk = sources_of_record["DREQ-0075"]
    check((bulk["article_doi"], bulk["article_cited_record_id"], bulk["later_record_id"]) ==
          ("10.1038/s41467-023-37069-9", 7646486, 8152491) and
          bulk["article_data_availability_doi"] == "10.5281/zenodo.7646486" and
          bulk["article_cited_zero_based_version_index"] == 0 and
          bulk["integration_clock_and_output_clock_documented_separately"] and
          not bulk["full_position_trajectory_from_this_release_verified"], "configuration and measured outputs")
    ecology = sources_of_record["DREQ-0623"]
    check(ecology["natural_population_analysis_pmcid"] == "PMC1691575" and
          ecology["concurrent_monitoring_years"] == 40 and
          ecology["predation_observation_model_doi"] == "10.1111/j.1365-2656.2005.00977.x" and
          ecology["predation_model_hal_version"] == "hal-00093186v1" and
          ecology["official_later_series_has_reintroduction"] and
          not ecology["cross_publication_row_join_verified"] and
          not ecology["causal_tensor_or_original_series_retrieved"], "historical observations and analytical join limit")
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
        check((demand_id, initial["domain"]) in {("DREQ-0072", "A02"), ("DREQ-0075", "A02"), ("DREQ-0623", "A12")}, demand_id)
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
    check(len(rows) == 3 and followups == [{"demand_id": "DREQ-0623", "previous_batch": "specialist_batch72",
           "prior_state": "limited_evidence_pending", "new_state": "focused_scope_candidate"}],
          "new historical case for one previously pending demand")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          {"DREQ-0072", "DREQ-0075", "DREQ-0623"}, "three bounded documentary scopes")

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
