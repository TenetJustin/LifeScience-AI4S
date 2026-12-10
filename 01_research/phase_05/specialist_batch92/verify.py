#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 scientific graph governance and commercial aggregate evidence bounds review batch."""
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
                 for batch in range(2, 92))
BASELINE = "a7e434fe8f1184a7651a98f993ca2a2826a3c628"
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
    eco = json.loads(captured("KG-DESERT-FIXED-ZENODO").read_text(encoding="utf-8"))
    description = eco["metadata"]["description"]
    check((eco["id"], eco["metadata"]["version"]) == (24705822, "1.1.1") and
          all(phrase in description for phrase in ("adoption decisions", "MODIS quality screening", "regional estimates")),
          "dated archive states a specific joint research governance role")
    tag = json.loads(captured("KG-DESERT-AUTHOR-TAG-API").read_text(encoding="utf-8"))
    check(tag["ref"] == "refs/tags/v1.1.1" and tag["object"]["sha"] == "c788e70f0ffb58d557f1456bd3a4fd3626e91a66",
          "actual author tag, distinct from separate Release")
    food_record = json.loads(captured("KG-FOOD-HEALTH-FIXED-DATACITE").read_text(encoding="utf-8"))["data"]["attributes"]
    published = " ".join(part["description"] for part in food_record["descriptions"])
    check(food_record["doi"] == "10.5281/zenodo.23764845" and food_record["version"] is None and
          all(phrase in published for phrase in ("empirical food records", "synthetic demonstration", "qualified semantic mappings")),
          "publisher distinguishes real measurement, qualified relation and synthetic component")
    scope = json.loads(captured("RETAIL-2022-YOGURT-REGISTERED").read_text(encoding="utf-8"))["message"]
    check(scope["DOI"] == "10.15316/sjafs.2022.056" and "commercial probiotic yogurts" in scope["abstract"] and
          "Commercial Probiotic Yogurts and Freeze-Dried Yogurt Starter Mixes" in scope["title"][0],
          "author metadata keeps groups distinct")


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
    expected = {"DREQ-0690", "DREQ-0674"}
    check(set(sources_of_record) == expected and not receipts["payload_retrieved"] and
          not receipts["formal_admissions"], "documentary evidence only")
    graph = sources_of_record["DREQ-0690"]
    check((graph["eco_numbered_archive_doi"], graph["eco_archive_version"], graph["eco_author_tag_commit"]) ==
          ("10.5281/zenodo.24705822", "1.1.1", "c788e70f0ffb58d557f1456bd3a4fd3626e91a66") and
          (graph["food_numbered_archive_doi"], graph["food_title_version"]) == ("10.5281/zenodo.23764845", "0.4.0") and
          not graph["food_independent_version_field_verified"] and not graph["verified_substantive_cross_root_A_and_E"] and
          not graph["tested_preserved_links_split_comparison"] and not graph["signed_off_joint_release"],
          "fixed release identities and outstanding independent classification and split evidence")
    food = sources_of_record["DREQ-0674"]
    check(food["publication_doi"] == "10.15316/sjafs.2022.056" and food["commercial_product_group_abstract_verified"] and
          not food["original_traceable_same_sample_identity_verified"] and
          not food["independent_sample_link_confidence_verified"] and not food["read_or_recorded_measurement_or_culture_method"],
          "retail aggregate only, no specimen or methodological inference")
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
        check((demand_id, initial["domain"]) in {("DREQ-0690", "A00"), ("DREQ-0674", "A14")}, demand_id)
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
    check(len(rows) == 2 and followups == [{"demand_id": "DREQ-0690", "previous_batch": "specialist_batch85",
           "prior_state": "limited_evidence_pending", "new_state": "limited_evidence_pending"}],
          "new documentary evidence preserves outstanding cross-domain review")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "limited_evidence_pending"} ==
          expected, "documentary results do not add a fully evidenced scope")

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
