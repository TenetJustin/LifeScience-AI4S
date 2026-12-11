#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 natural stage-driven redox and field shelter observations review batch."""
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
                 for batch in range(2, 86))
BASELINE = "522949b5f52a1d10c98dbf1425697962caf42350"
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
    redox = json.loads(captured("SOIL-REDOX-SEMANTIC-PUBLICATION").read_text(encoding="utf-8"))
    text = redox["abstract"]
    phrases = ("continuous, three-dimensional monitoring of redox potential", "over a storm event",
               "following river water infiltration during the storm", "mV")
    check(redox["externalIds"]["DOI"].lower() == "10.1016/j.jhydrol.2021.126035" and
          all(phrase in text for phrase in phrases), "observed electrical potential evaluated within actual storm event")
    record = json.loads(captured("SOIL-RIPARIAN-DOI-META").read_text(encoding="utf-8"))["data"]["attributes"]
    check(record["doi"] == "10.4211/hs.4d3f5cbbc1cd480cb9ca4f0d56240e4f" and
          not record["relatedIdentifiers"] and record["version"] is None,
          "independent HydroShare identity, no numbered version or explicit article-row connection")
    wind = captured("FARM-FS-METASEQUOIA-PUBLISHER-STABLE").read_bytes()
    check(b"Wind speed was measured within each plot and at different distances windward and leeward" in wind and
          b"relative wind speed" in wind, "same field plots and directional baseline documented in original abstract")
    primary = json.loads(captured("FARM-FS-METASEQUOIA-REGISTERED-RETRY").read_text(encoding="utf-8"))["message"]
    check(primary["DOI"] == "10.1007/s10457-012-9540-6" and primary["published"]["date-parts"] == [[2012, 6, 23]],
          "field paper identity and online-publication date separated from issue year")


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
    focused_ids = {"DREQ-0091", "DREQ-0412"}
    check(set(sources_of_record) == focused_ids and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    natural_event = sources_of_record["DREQ-0091"]
    check((natural_event["publication_doi"], natural_event["observed_response"], natural_event["reported_unit"]) ==
          ("10.1016/j.jhydrol.2021.126035", "direct redox potential", "mV") and
          natural_event["natural_event_stage_matching_in_author_abstract"] and
          natural_event["independently_registered_archive_doi"] == "10.4211/hs.4d3f5cbbc1cd480cb9ca4f0d56240e4f" and
          natural_event["archive_coverage_as_registered"] == ["2020-01-29", "2020-07-15"] and
          not natural_event["archive_numbered_release_verified"] and not natural_event["paper_to_exact_archive_row_link_verified"] and
          not natural_event["exact_sample_time_or_coordinates_retrieved"] and not natural_event["direct_physical_causation_verified"],
          "natural event pairing and separately fixed archive scope")
    field_shelter = sources_of_record["DREQ-0412"]
    check((field_shelter["publication_doi"], field_shelter["early_publication_date"], field_shelter["issue_year"]) ==
          ("10.1007/s10457-012-9540-6", "2012-06-23", 2013) and
          field_shelter["observed_wind_locations"] == ["within plot", "windward", "leeward"] and
          field_shelter["reported_relative_unit"] == "dimensionless" and
          field_shelter["plot_level_directional_reference_and_reviewed_relative_outcome"] and
          not field_shelter["absolute_velocity_unit_confirmed_from_abstract"] and
          not field_shelter["second_level_clock_or_randomized_control_verified"] and
          not field_shelter["standalone_joinable_data_asset_verified"], "stand-level directional matching only")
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
        check((demand_id, initial["domain"]) in {("DREQ-0091", "A02"), ("DREQ-0412", "A08")}, demand_id)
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
    check(len(rows) == 2 and followups == [{"demand_id": "DREQ-0412", "previous_batch": "specialist_batch84",
           "prior_state": "limited_evidence_pending", "new_state": "focused_scope_candidate"}],
          "new field study resolves the plot-level reference gap")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          focused_ids, "two bounded documentary scopes")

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
