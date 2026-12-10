#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 aggregate wetland carbon and fruit quality evidence review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from xml.etree import ElementTree
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 88))
BASELINE = "8c36807a0e40f68a2c81b5d6d4cbb816a151fbec"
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
    paper = captured("PEAT-GCB-PMC-PRIMARY").read_bytes()
    check(all(phrase in paper for phrase in (b"NECB was determined from the sum of NEE", b"aquatic C export",
                                              b"negative and positive fluxes represent C input")),
          "authored carbon accounting and sign convention")
    archive = json.loads(captured("PEAT-DRYAD-FIXED-VERSION").read_text(encoding="utf-8"))
    check((archive["versionNumber"], archive["versionStatus"], archive["curationStatus"], archive["visibility"]) ==
          (3, "submitted", "Published", "public") and
          archive["relatedWorks"][0]["identifier"] == "https://doi.org/10.1111/gcb.70169",
          "version field distinctions and article relationship")
    xml = ElementTree.parse(captured("FOOD-CHERRY-PLAIN-CITATION-XML")).getroot()
    check(any(item.text == "10.3733/ca.v051n02p31" for item in xml.findall(".//article-id")),
          "publisher food-study identity")
    food = subprocess.check_output(["pdftotext", "-raw", captured("FOOD-CHERRY-OFFICIAL-ARTICLE-PDF"), "-"], text=True)
    food = " ".join(food.split())
    check(all(phrase in food for phrase in ("fruit damaged before and after packing",
                                            "percentage of undamaged fruit present before packing",
                                            "after the marker passed each", "bin-to-bin variation in fruit quality")),
          "publisher paper documents cohort-tracking and independent denominator")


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
    expected = {"DREQ-0504", "DREQ-0683"}
    check(set(sources_of_record) == expected and not receipts["payload_retrieved"] and
          not receipts["formal_admissions"], "documentary evidence only")
    peat = sources_of_record["DREQ-0504"]
    check((peat["publication_doi"], peat["archive_internal_version_id"], peat["archive_version"]) ==
          ("10.1111/gcb.70169", 357227, 3) and
          (peat["version_status"], peat["curation_status"], peat["visibility"]) == ("submitted", "Published", "public") and
          peat["net_formula_roles"] == ["NEE", "methane C flux", "aquatic C export"] and
          peat["net_positive_direction"] == "ecosystem C output" and peat["net_units"] == "g C m⁻² yr⁻¹" and
          not peat["net_estimate_is_direct_measurement"] and
          not peat["biochemical_mechanism_or_causal_restoration_effect_verified"], "original carbon-budget roles and status fields")
    food = sources_of_record["DREQ-0683"]
    check(food["publication_doi"] == "10.3733/ca.v051n02p31" and food["group_trace_documented"] and
          food["physical_quality_aggregate_verified"] and not food["per_fruit_longitudinal_pair_verified"] and
          not food["operational_settings_or_rows_retrieved"] and
          food["fraction_result"] == "(p_after - p_before) / (1 - p_before)" and
          food["fraction_denominator"] == "undamaged before packing", "cohort-level result and pre-packing denominator")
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
        check((demand_id, initial["domain"]) in {("DREQ-0504", "A09"), ("DREQ-0683", "A14")}, demand_id)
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
    check(len(rows) == 2 and not followups, "two new demand reviews")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          expected, "two documentary scopes")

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
