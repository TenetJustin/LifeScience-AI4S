#!/usr/bin/env python3
"""Reproduce the bounded CalEnviroScreen release and published reuse audit."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

BATCH = Path(__file__).resolve().parent
ROOT = BATCH.parents[2]
BASELINE = "50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7"
DEMAND = "DREQ-0690"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def read_json(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_cache(cache, evidence, notes):
    for source in evidence["sources"]:
        body = cache / f"{source['cache_key']}.fetch"
        require(body.stat().st_size == source["bytes"] and sha256(body) == source["sha256"],
                f"Response bytes match {source['source_id']}")
    catalog = read_json(cache / "statewide-api.fetch")["result"]
    item = read_json(cache / "gis-item.fetch")
    schema = read_json(cache / "gis-schema.fetch")
    paper = (cache / "la-pmc.fetch").read_text()
    original = ET.parse(cache / "la-abstract.fetch")
    identity = evidence["recorded_identities"][0]
    require(catalog["id"] == identity["official_package"] and catalog["title"] == "CalEnviroScreen 4.0"
            and "scores for every census tract" in catalog["notes"]
            and "CalEnviroScreen 4.0 Results and Data Dictionary" in {item["name"] for item in catalog["resources"]},
            "Government catalog identity, release and registered output")
    require(item["id"] == identity["official_gis_item"] and "October 2021" in item["snippet"]
            and "Maps of the CalEnviroScreen 4.0 Indicators" in item["description"],
            "Fixed edition and public component output")
    fields = {field["name"]: field["type"] for field in schema["fields"]}
    require(schema["id"] == 0 and fields["tract"] == "esriFieldTypeDouble"
            and fields["TractTXT"] == "esriFieldTypeString"
            and {"CIscore", "CIscoreP", "pm", "pmP", "asthma", "asthmaP"}.issubset(fields),
            "Same-release schema key, separate indicators and composite fields")
    require(all(term in paper for term in (
        "Health outcomes data", "CalEnviroScreen 4.0 dataset from",
        "CalEnviroScreen 4.0 provided asthma EDV rates per 10,000 population",
        "Count data was obtained by multiplying the provided asthma rates",
        "environmental exposures and socioeconomic factors",
    )), "Original paper documents versioned use and rate/count boundaries")
    require(original.findtext(".//PMID") == identity["original_reuse_pmid"]
            and any(identifier.attrib.get("IdType") == "doi" and identifier.text == "10.1186/s12940-026-01298-4"
                    for identifier in original.findall(".//ArticleId")), "Independent author record")
    for attempt in notes["rejected_or_blocked_attempts"]:
        if attempt["sha256"]:
            require(sha256(cache / f"{attempt['cache_key']}.fetch") == attempt["sha256"],
                    "Rejected response evidence retained in source cache")
        if "Incapsula" in attempt["reason"]:
            require(b"_Incapsula_Resource" in (cache / f"{attempt['cache_key']}.fetch").read_bytes(),
                    "HTTP 200 challenge is not classified as successful retrieval")


def verify():
    evidence = read_json(BATCH / "evidence_receipts.json")
    notes = read_json(BATCH / "retrieval_notes.json")
    require(evidence["baseline"] == notes["baseline"] == BASELINE, "Fixed baseline")
    queue = ROOT / evidence["input_queue"]["path"]
    require(sha256(queue) == evidence["input_queue"]["sha256"], "Fixed input queue digest")
    prior = next(item for line in queue.read_text().splitlines()
                 if (item := json.loads(line))["demand_id"] == DEMAND)
    require(prior["scope_status"] == "reviewed_pending" and any(x["batch"] == 121 for x in prior["review_history"]),
            "Separate disputed prior cases remain on record")
    registry = ROOT / "01_research/phase_05/specialist/registry.jsonl"
    original = next(item for line in registry.read_text().splitlines()
                    if (item := json.loads(line))["demand_id"] == DEMAND)
    with (BATCH / "adjudications.psv").open(newline="") as source:
        header, row = list(csv.reader(source, delimiter="|"))
    require(len(header) == len(row) == 14, "Expected 14 aligned columns")
    record = dict(zip(header, row))
    require(record["demand_id"] == DEMAND and record["evidence_state"] == "limited_evidence_pending"
            and record["type_disposition"] == original["type_disposition"], "Preserve original demand and hold")
    sources = {source["source_id"] for source in evidence["sources"]}
    anchors = {anchor["id"] for anchor in evidence["anchors"]}
    require(len(sources) == len(evidence["sources"]) == 5 and len(anchors) == len(evidence["anchors"]) == 7,
            "Expected unique source and anchor counts")
    require(anchors == set(record["source_anchor_ids"].split(","))
            and {anchor["source_id"] for anchor in evidence["anchors"]} == sources, "Exact anchor cross-references")
    require(all(source["status_code"] == 200 and source["bytes"] > 0
                and re.fullmatch("[0-9a-f]{64}", source["sha256"])
                and source["url"].startswith("https://") for source in evidence["sources"]), "Source receipt fields")
    identity = evidence["recorded_identities"][0]
    require(identity["later_published_use_for_separate_indicators_verified"]
            and not identity["same_purpose_split_with_keys_effect_verified"]
            and not identity["required_r01_scientific_two_axis_coverage_verified"],
            "Independent reuse does not pass the original same-purpose split or R01 condition")
    require(len(notes["rejected_or_blocked_attempts"]) == 8 and len(notes["actual_limitations"]) == 3
            and not evidence["payload_retrieved"] and not notes["payload_retrieved"]
            and evidence["formal_admissions"] == 0, "Actual limits and no data admission")
    return {
        "baseline": BASELINE, "input_registry_sha256": sha256(registry),
        "reviewed_rows": 1, "sources": 5, "anchor_count": 7,
        "rejected_or_blocked_attempts": 8, "focused_scopes_added": 0,
        "pending_demands": [DEMAND], "formal_admissions": 0, "g2": "open",
        "status": "structure_ids_receipts_cross_references_verified",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.source_cache:
        verify_cache(args.source_cache, read_json(BATCH / "evidence_receipts.json"), read_json(BATCH / "retrieval_notes.json"))
    receipt = json.dumps(verify(), ensure_ascii=False, indent=2) + "\n"
    stored = BATCH / "verification.json"
    if args.write:
        stored.write_text(receipt)
    else:
        require(receipt == stored.read_text(), "Saved receipt reproduces")
        print(receipt, end="")
