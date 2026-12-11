#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 raw signal, validation and conformer evidence in non-biological physical samples review batch."""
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
                 for batch in range(2, 78))
BASELINE = "a7c91780fdef17815ab50d9ad371e945faea3957"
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
    study = captured("CRYSTAL-SUCROSE-ISIS-OFFICIAL").read_bytes()
    part = captured("CRYSTAL-SUCROSE-ISIS-PART").read_bytes()
    check(all(token in study for token in (b"10.5286/ISIS.E.84802292", b"26 March 2020", b"SXD")) and
          all(token in part for token in (b"10.5286/ISIS.E.RB1710484", b"16 March 2017", b"RAW/Nexus")),
          "study and part both publish independent identity and dates")
    citation = json.loads(captured("CRYSTAL-MGSULFATE-CIF-CROSSREF").read_text(encoding="utf-8"))["message"]
    links = citation["relation"]["is-component-of"]
    check(citation["DOI"] == "10.1107/s1600536807036355/br2051sup1.cif" and
          any(relation["id"].lower() == "10.1107/s1600536807036355" for relation in links),
          "component DOI explicitly belongs to this paper")
    report = captured("CRYSTAL-HIGH-MGSULFATE-CHECKCIF").read_bytes()
    check(all(token in report for token in (b"br2051sup1.cif", b"checkCIF/PLATON results",
                                           b"PLAT062_ALERT_4_C", b"PLAT199_ALERT_1_G")),
          "actual UI nominal result and warnings are present for the matching component")
    cdms = captured("ETHANOL-CDMS-PRIMARY-DOC").read_bytes()
    check(all(token in cdms for token in (b"046524", b"Nov. 2016", b"gauche", b"conformer",
                                         b"experimental lines", b"uncertainties, and their residuals")),
          "CDMS document distinguishes the observed lines and conformer assignment")
    primary = json.loads(captured("ETHANOL-PEARSON-REGISTERED-PRIMARY").read_text(encoding="utf-8"))["message"]
    check((primary["DOI"], primary["volume"], primary["page"]) == ("10.1016/j.jms.2008.05.007", "251", "394-409"),
          "experiment article matches the cited spectroscopy literature")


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
    focused_ids = {"DREQ-0065", "DREQ-0066", "DREQ-0073"}
    pending_id = "DREQ-0074"
    check(set(sources_of_record) == focused_ids | {pending_id} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    diffraction = sources_of_record["DREQ-0065"]
    check((diffraction["study_doi"], diffraction["part_doi"], diffraction["part_number"]) ==
          ("10.5286/isis.e.rb1710484", "10.5286/isis.e.84802292", 1) and
          (diffraction["experimental_date"], diffraction["public_release_date"]) == ("2017-03-16", "2020-03-26") and
          (diffraction["instrument"], diffraction["format_as_displayed"]) == ("SXD", "RAW/Nexus") and
          not diffraction["calibration_or_frame_verified"] and not diffraction["signal_file_retrieved"],
          "raw part, observation date, release date and calibration limit")
    validation = sources_of_record["DREQ-0066"]
    check((validation["article_id"], validation["publication_doi"], validation["coordinate_component_doi"]) ==
          ("BR2051", "10.1107/s1600536807036355", "10.1107/s1600536807036355/br2051sup1.cif") and
          validation["result_alert_levels_present"] == ["C", "G"] and
          not validation["coordinate_file_retrieved"] and not validation["report_recomputed"] and
          not validation["validation_as_scientific_approval"], "checkCIF result and separate model component")
    conformers = sources_of_record["DREQ-0073"]
    check((conformers["experimental_article_doi"], conformers["jpl_species_tag"], conformers["jpl_version"]) ==
          ("10.1016/j.jms.2008.05.007", "46004", "4") and
          (conformers["cdms_species_tag"], conformers["cdms_version_as_displayed"]) == ("046524", "1*") and
          not conformers["spectrum_or_prediction_file_retrieved"] and not conformers["time_resolved_exchange_verified"],
          "independent official spectral documentation versions and limited interpretation")
    transitions = sources_of_record[pending_id]
    check(transitions["static_spectroscopic_assignment_verified"] and
          not transitions["independent_population_fraction_observations_verified"] and
          not transitions["directed_conformation_transition_series_verified"], "separate pendency retained")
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
        check(demand_id in sources_of_record and initial["domain"] == "A02", demand_id)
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
    check(len(rows) == 4 and not followups, "previously unreviewed four demand scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          focused_ids, "three bounded documentary scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          {pending_id}, "population and time transition evidence remains pending")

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
