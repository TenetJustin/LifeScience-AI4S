#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 ordinary wood material measurements and manufacturing survey boundaries review batch."""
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
                 for batch in range(2, 80))
BASELINE = "6e311a712dc98ae163c56b5e1f15ceda26a44e16"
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
    main_article = captured("WOOD-SCIELO-PRIMARY-HTTPS").read_bytes()
    check(all(word in main_article for word in (b"All analyses were performed on each sample",
                                              b"the values from the two samples per disk were pooled",
                                              b"Hydraulic conductivity was calculated based on vessel diameter")),
          "article distinguishes the direct specimen and reported aggregate")
    supplement = json.loads(captured("WOOD-FIGSHARE-EXACT-META").read_text(encoding="utf-8"))
    check((supplement["id"], supplement["version"], supplement["doi"]) ==
          (14291142, 1, "10.6084/m9.figshare.14291142.v1") and
          bool(supplement["files"]) and all(item["name"].endswith(".jpg") for item in supplement["files"]),
          "fixed release lists figures only")
    report_page = subprocess.check_output(["pdftotext", "-f", "35", "-l", "35", "-layout",
                                           captured("FOOD-VOSLAUER-ESRS-REPORT"), "-"], text=True)
    check(all(term in report_page for term in ("Gesamtenergieverbrauch", "pro 100 abgefüllten Flaschen", "2025", "MWh")),
          "company report has same-period energy and output-based denominator")
    eia = subprocess.check_output(["pdftotext", "-layout", captured("FOOD-EIA-TABLE-MECS-6-1"), "-"], text=True)
    check(all(term in eia for term in ("RSE Table 6.1", "Relative standard errors for Table 6.1", "Food")),
          "public survey identifies separate survey-based uncertainty")
    model = captured("GLYCEROL-ACS-PMC-PRIMARY").read_bytes()
    check(all(term in model for term in (b"populations of the six unique backbone RIS", b"as a function of simulation time",
                                        b"each hydroxyl torsion angle displayed frequent transitions", b"data not shown")),
          "different state definitions underlie the population evidence and the statement about transitions")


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
    focused_ids = {"DREQ-0491", "DREQ-0501"}
    pending_id = "DREQ-0074"
    check(set(sources_of_record) == focused_ids | {pending_id} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    wood = sources_of_record["DREQ-0491"]
    check((wood["publication_doi"], wood["supplement_doi"], wood["supplement_record_version"]) ==
          ("10.1590/2175-7860201768406", "10.6084/m9.figshare.14291142.v1", 1) and
          wood["same_wood_specimen_measurement_roles"] == ["density", "parallel-to-grain shear", "anatomical observations"] and
          wood["hydraulic_conductivity_role"] == "derived from vessel geometry" and
          not wood["row_level_asset_or_individual_identity_verified"], "same specimen measurement and reported aggregate")
    manufacturing = sources_of_record["DREQ-0501"]
    check((manufacturing["report"], manufacturing["accounting_year"], manufacturing["energy_total_unit"]) ==
          ("Vöslauer Report 2026", 2025, "MWh") and
          manufacturing["reported_energy_intensity_unit"] == "kWh per 100 filled bottles" and
          manufacturing["report_energy_locator_pdf_pages"] == [34, 35] and
          manufacturing["survey_relative_standard_error_separate"] and
          not manufacturing["report_company_uncertainty_verified"] and
          not manufacturing["separate_site_production_denominator_verified"], "company accounting and separate survey error")
    rotamers = sources_of_record[pending_id]
    check((rotamers["model_paper_doi"], rotamers["nmr_populations_paper_doi"]) ==
          ("10.1021/jp710544s", "10.3390/ijms24032766") and
          rotamers["new_population_scope_identity_verified"] and
          rotamers["populations_defined_for"] != rotamers["named_transition_note_for"] and
          not rotamers["same_state_set_direct_transition_time_series_verified"],
          "noninterchangeable state definitions keep pendency")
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
        check((demand_id, initial["domain"]) in {("DREQ-0491", "A09"), ("DREQ-0501", "A09"), ("DREQ-0074", "A02")}, demand_id)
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
    check(len(rows) == 3 and followups == [{"demand_id": pending_id, "previous_batch": "specialist_batch78",
           "prior_state": "limited_evidence_pending", "new_state": "limited_evidence_pending"}],
          "retained observation versus transfer requirement")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          focused_ids, "two bounded documentary scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          {pending_id}, "temporal transition scope remains unverified")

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
