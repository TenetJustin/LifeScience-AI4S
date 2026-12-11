#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 direct tissue physiology and published comparison levels review batch."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import html
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BATCH = Path(__file__).resolve().parent
INPUT = BATCH.parent / "specialist" / "registry.jsonl"
PREVIOUS = tuple(BATCH.parent / f"specialist_batch{batch}" / "adjudications.psv"
                 for batch in range(2, 122))
BASELINE = "99b40298684e2d1bf35ca74f30259591c37f5e72"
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

    source = ET.fromstring(captured("TUMOUR-OXYGEN-PRIMARY-NCBI-EXACT"))
    pub = source.find(".//JournalIssue")
    check(source.findtext(".//PMID") == "2040005" and pub is not None
          and (pub.findtext("Volume"), pub.findtext("Issue")) == ("51", "12")
          and [pub.findtext(f"PubDate/{name}") for name in ("Year", "Month", "Day")] == ["1991", "Jun", "15"],
          "original journal issue and NCBI author abstract")
    abstract = " ".join(" ".join("".join(node.itertext()).split()) for node in source.findall(".//AbstractText")).lower()
    check("direct oxygen partial pressure (po2) readings in breast cancers" in abstract
          and "in fibrocystic disease, and in the normal breast" in abstract and "mm hg" in abstract
          and "tumor-to-tumor variability" in abstract and "intra-tumor heterogeneity" in abstract,
          "physiological pressure observations and separate group scope")
    second_index = json.loads(captured("TUMOUR-OXYGEN-PRIMARY-EUROPEPMC-PUBLISHER-RECORD"))["resultList"]["result"]
    check(any(row.get("pmid") == "2040005" and row.get("source") == "MED" and row.get("pageInfo") == "3316-3322"
              for row in second_index), "same journal article in the second official archive")
    comparator_raw = captured("TUMOUR-BRAIN-PERFUSION-INDUSTRY-INDEPENDENT-PUBLISHER").decode()
    comparator = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", comparator_raw)).split()).lower()
    citation = json.loads(captured("TUMOUR-BRAIN-PERFUSION-ORIGINAL-META"))["message"]
    check("tumor blood-flow measurement based on perfusion imaging" in comparator
          and "histopathologic vascular density" in comparator and citation["DOI"] == "10.3174/ajnr.a0903",
          "independent perfusion and histology reference is not the same tissue pressure observation")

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
          "previous pending candidate in the fixed queue")
    check(set(sources_of_record) == {"DREQ-0272"}
          and not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    record = sources_of_record["DREQ-0272"]
    check(record["original_pmid"] == "2040005"
          and record["primary_tissue_endpoint"] == "local tissue oxygen partial pressure"
          and record["endpoint_unit_category"] == "pressure" and record["published_unit"] == "mm Hg"
          and record["nonmalignant_and_normal_tissue_comparator_groups_defined"]
          and record["publication_aggregates_distinguished_from_observation_units_verified"]
          and record["direct_tissue_physiology_observation_verified"]
          and not record["per_person_linked_data_verified"] and not record["causal_mechanism_evidence_verified"],
          "evidence of local tissue physiological observation only")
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
        check((demand_id, initial["domain"]) in {("DREQ-0272", "A07")}, demand_id)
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
        {"demand_id": "DREQ-0272", "previous_batch": "specialist_batch99", "prior_state": "limited_evidence_pending",
         "new_state": "focused_scope_candidate"},
    ], "direct tissue observation fills only one branch of earlier evidence scope")
    check(rows[0]["type_disposition"] == "split_by_observation_unit_or_evidence"
          and rows[0]["evidence_state"] == "focused_scope_candidate",
          "bounded evidence only with unchanged type disposition")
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
