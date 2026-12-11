#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 physical reservoir observations and historical assessment boundaries review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 82))
BASELINE = "9d5ff69bb835a343acfa7d506a5ed16bd2fafc14"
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
    reservoir = captured("HYDRO-RECLAMATION-POWELL-STATION-DOC").read_bytes()
    check(all(label in reservoir for label in (b"LAKE POWELL", b"Total Release", b"Release Volume", b"Period of Record Data")),
          "operator documentation states the release series during record periods")

    def verified_abstract(source_id, doi):
        source = json.loads(captured(source_id).read_text(encoding="utf-8"))
        check(source["doi"] == f"https://doi.org/{doi}", "mirrored author abstract publication identity")
        words = {index: term for term, positions in source["abstract_inverted_index"].items() for index in positions}
        return " ".join(words[index] for index in sorted(words))

    water = verified_abstract("HYDRO-USGS-DS251-OPENALEX", "10.3133/ds251")
    check("water-temperature dataset collected" in water and "from 1988 to 2005" in water,
          "independent field water temperature series")
    study = verified_abstract("HYDRO-USGS-JEMEZ-OPENALEX", "10.3133/sir20225081")
    check(all(phrase in study for phrase in ("four distinct reservoir management operation periods", "predam",
                                           "Suspended-sediment particle size data during")),
          "author assigns environmental samples to explicit observed operating intervals")
    proxy = captured("HYDRO-JINGHONG-ORIGINAL").read_bytes()
    check(b"the influence of the operation rules of the dam have not been directly assessed" in proxy,
          "discharge proxy counterexample states the original limitation")
    pubmed = ElementTree.parse(captured("GLUCOSE-NCBI-EFETCH")).getroot()
    check(pubmed.findtext(".//PMID") == "16471832" and
          any("reestimate the experimental ratio" in "".join(item.itertext()) and
              "time-frequency analysis on a reorientation" in "".join(item.itertext())
              for item in pubmed.findall(".//AbstractText")), "author abstract distinguishes two types of evidence")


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
    focused_ids = {"DREQ-0507", "DREQ-0508"}
    pending_id = "DREQ-0074"
    check(set(sources_of_record) == focused_ids | {pending_id} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    series = sources_of_record["DREQ-0507"]
    check(series["operation_series_metadata_roles"] == ["Total Release", "Release Volume"] and
          series["environmental_report_doi"] == "10.3133/ds251" and
          series["observational_period_as_documented"] == [1988, 2005] and
          series["operational_data_publisher"] != series["environmental_publisher"] and
          not series["cross_series_row_time_join_verified"] and not series["environmental_causal_effect_verified"],
          "separate public operational and receiving-water observation roles")
    pairing = sources_of_record["DREQ-0508"]
    check(pairing["report_doi"] == "10.3133/sir20225081" and pairing["declared_management_periods_count"] == 4 and
          pairing["explicit_predam_baseline_reported"] and
          pairing["named_environmental_result_roles"] == ["suspended-sediment concentration", "particle size"] and
          not pairing["operation_rate_or_site_coordinates_retrieved"] and
          not pairing["individual_release_join_verified"] and not pairing["causality_or_transport_mechanism_signed_off"],
          "disclosed period-level pairing only")
    rotamers = sources_of_record[pending_id]
    check((rotamers["article_doi"], rotamers["author_abstract_pmid"]) == ("10.1021/jp052993z", "16471832") and
          rotamers["same_group_population_estimate_and_modeled_reorientation_documented"] and
          not rotamers["explicit_start_and_end_conformation_label_verified"] and
          not rotamers["independently_locatable_time_event_verified"], "state endpoints and clock evidence still pending")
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
        check((demand_id, initial["domain"]) in {("DREQ-0507", "A09"), ("DREQ-0508", "A09"), ("DREQ-0074", "A02")}, demand_id)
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
    check(len(rows) == 3 and followups == [{"demand_id": pending_id, "previous_batch": "specialist_batch80",
           "prior_state": "limited_evidence_pending", "new_state": "limited_evidence_pending"}],
          "transfer endpoints and timing remain unverified")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          focused_ids, "two bounded documentary scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          {pending_id}, "same-group transition documentation insufficient for an identified event")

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
