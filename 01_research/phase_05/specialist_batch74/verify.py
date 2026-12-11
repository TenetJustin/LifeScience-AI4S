#!/usr/bin/env python3
"""Verify the evidence-only Phase 05 natural frost observations and non-biological reference simulation metadata review batch."""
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
                 for batch in range(2, 74))
BASELINE = "a691ee78eeceeec18eac2111050a41e596e02d50"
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
    paper = captured("FROST-CULTIVARS-PUBLISHER").read_bytes()
    check(b"two natural frost episodes in 2026" in paper and
          b"The data are not publicly available" in paper, "article exposure and data access wording")
    check(b"Flower bud damage in nine sweet cherry cultivars" in paper and
          b"Flower and young fruitlet damage in nine sweet cherry cultivars" in paper,
          "article separates organ endpoints")
    archived = json.loads(captured("NIST-SRD-PUBLISHER-RECORD-V101").read_text(encoding="utf-8"))
    registered_srd = json.loads(captured("NIST-SRD-DATACITE").read_text(encoding="utf-8"))["data"]["attributes"]
    registered_archive = json.loads(captured("NIST-MDS2-232-DATACITE").read_text(encoding="utf-8"))["data"]["attributes"]
    check((archived["doi"], archived["version"]) == ("doi:10.18434/mds2-232", "1.0.1") and
          (registered_srd["doi"], registered_srd["version"]) == ("10.18434/t4m88q", "1.0.0") and
          (registered_archive["doi"], registered_archive["version"]) == ("10.18434/mds2-232", "1.0.1"),
          "read fixed NIST and DOI metadata separately")
    check(any(release["version"] == "1.0.1" and release["description"] == "metadata update"
              for release in archived["releaseHistory"]["hasRelease"]), "archive revision explanation")
    index = captured("NIST-LJ-FLUID").read_bytes()
    check(b"saturation pressure and coexisting liquid and vapor densities" in index and
          b"empirical fit of a large amount of simulation data" in index,
          "reference and fitted values have different documented provenance")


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
    check(set(sources_of_record) == {"DREQ-0410", "DREQ-0530"} and
          not receipts["payload_retrieved"] and receipts["formal_admissions"] == 0,
          "documentary evidence only")
    frost = sources_of_record["DREQ-0410"]
    check(frost["doi"] == "10.3390/agronomy16161604" and frost["publication_date"] == "2026-08-19" and
          (frost["natural_frost_events"], frost["cultivars"], frost["orchards"]) == (2, 9, 2) and
          not frost["designated_unexposed_control_verified"] and not frost["public_record_level_asset_verified"],
          "published natural event groups with no verified unexposed control or record-level release")
    physical_model = sources_of_record["DREQ-0530"]
    check(physical_model["srd_project_doi"] == "10.18434/t4m88q" and
          physical_model["srd_project_datacite_version"] == "1.0.0" and
          physical_model["srd_project_data_update_as_displayed"] == "2024-09" and
          physical_model["archive_doi"] == "10.18434/mds2-232" and
          physical_model["archive_record_id"] == "ark:/88434/mds002gn2f/pdr:v/1.0.1" and
          physical_model["archive_record_version"] == "1.0.1" and
          physical_model["archive_record_version_change"] == "metadata update" and
          physical_model["reference_output_role_verified"] and not physical_model["doi_equivalence_proven"] and
          not physical_model["component_numbered_version_proven"] and not physical_model["benchmark_recomputed"],
          "NIST record, project and component version distinctions")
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
        check((demand_id, initial["domain"]) in {("DREQ-0410", "A08"), ("DREQ-0530", "A10")}, demand_id)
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
    check(len(rows) == 2 and not followups, "two previously unreviewed demand scopes")
    check({row["demand_id"] for row in rows if row["evidence_state"] == "focused_scope_candidate"} ==
          {"DREQ-0410", "DREQ-0530"}, "two bounded documentary scopes")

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
