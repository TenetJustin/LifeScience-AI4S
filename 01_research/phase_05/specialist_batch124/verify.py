#!/usr/bin/env python3
"""Verify FDA source roles and the bounded Phase 05 review without admitting a type."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

BATCH = Path(__file__).resolve().parent
ROOT = BATCH.parents[2]
BASELINE = "259425eca2ebca0a92549eccad01e071161d861f"
DEMAND = "DREQ-0493"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def document(name):
    return json.loads((BATCH / name).read_text())


def rows(path):
    with path.open(newline="") as source:
        return list(csv.reader(source, delimiter="|"))


def verify_cache(cache, evidence):
    for source in evidence["sources"]:
        body = cache / (source["cache_key"] + ".fetch")
        require(body.stat().st_size == source["bytes"] and digest(body) == source["sha256"],
                f"Source receipt mismatch for {source['source_id']}")

    def pdf_page(key, page):
        return subprocess.run(
            ["pdftotext", "-f", str(page), "-l", str(page), "-layout",
             str(cache / (key + ".fetch")), "-"],
            capture_output=True, text=True, check=True,
        ).stdout

    prior = pdf_page("prior_s", 6)
    supplement = pdf_page("summary", 8)
    require(all(text in prior for text in (
        "Biocompatibility Testing", "Table S-3", "BIOCOMPATIBILITY", "RESULT", "P990013")),
        "Original PDF page 6 must contain archived evaluation results and earlier material reference")
    require(not re.search(r"\b(?:lots?|batch(?:es)?)\b", prior, re.I),
            "The material-lot limitation must be reconsidered against the cited table page")
    block = " ".join(supplement.split())
    require("The Biocompatibility studies were reported in the Summary of Safety and Effectiveness Data (SSED) for PMA P030016." in block,
            "Supplement p. 8 must explicitly reference original P030016 evaluation")
    old = (cache / "priorpma.fetch").read_text()
    new = (cache / "decision.fetch").read_text()
    require(all(text in old for text in ("12/22/2005", "P030016B.pdf")),
            "Historical PMA date and report link")
    require(all(text in new for text in ("03/25/2022", "P030016S035B.pdf")),
            "PMA supplement date and report link")
    guidance = (cache / "fda_bio.fetch").read_text()
    rule = (cache / "rule.fetch").read_text()
    require("September 2023" in guidance and "biocompatibility" in guidance.lower(),
            "FDA guidance is a separately dated comparator")
    require("notice of approval" in rule and "which was the basis for the order approving the PMA" in rule,
            "Public summary and approval have different regulatory roles")


def verify():
    evidence = document("evidence_receipts.json")
    notes = document("retrieval_notes.json")
    require(evidence["baseline"] == notes["baseline"] == BASELINE, "Fixed baseline")
    queue = ROOT / evidence["input_queue"]["path"]
    require(digest(queue) == evidence["input_queue"]["sha256"], "Fixed input queue digest")
    entry = [item for line in queue.read_text().splitlines()
             if (item := json.loads(line))["demand_id"] == DEMAND]
    require(len(entry) == 1 and entry[0]["scope_status"] == "awaits_focused_review", "Demand is in the original unresolved queue")
    registry = ROOT / "01_research/phase_05/specialist/registry.jsonl"
    source = [item for line in registry.read_text().splitlines()
              if (item := json.loads(line))["demand_id"] == DEMAND]
    require(len(source) == 1 and "材料及批号" in source[0]["required_scientific_context"]
            and source[0]["type_disposition"] == "split_by_observation_unit_or_evidence",
            "Preserve original scientific context and disposition")
    prior_overlap = []
    for number in range(2, 124):
        path = BATCH.parent / f"specialist_batch{number}" / "adjudications.psv"
        if path.exists() and any(row[0] == DEMAND for row in rows(path)[1:]):
            prior_overlap.append(number)
    require(not prior_overlap, "Demand was absent from earlier adjudications")
    header, row = rows(BATCH / "adjudications.psv")
    require(len(header) == len(row) == 14, "Expected 14 aligned columns in adjudication")
    review = dict(zip(header, row))
    require(review["demand_id"] == DEMAND and review["evidence_state"] == "limited_evidence_pending"
            and review["type_disposition"] == source[0]["type_disposition"], "Bounded status and disposition")
    source_ids = {item["source_id"] for item in evidence["sources"]}
    anchor_ids = {item["id"] for item in evidence["anchors"]}
    require(len(source_ids) == len(evidence["sources"]) == 6 and len(anchor_ids) == len(evidence["anchors"]) == 6,
            "Unique expected sources and anchors")
    require(set(review["source_anchor_ids"].split(",")) == anchor_ids
            and {item["source_id"] for item in evidence["anchors"]} == source_ids, "All six source anchors are aligned")
    require(all(item["status_code"] == 200 and item["bytes"] > 0
                and re.fullmatch("[0-9a-f]{64}", item["sha256"])
                and item["url"].startswith("https://") for item in evidence["sources"]), "Successful source receipts")
    identity = evidence["recorded_identities"][0]
    require(identity["demand_id"] == DEMAND and identity["prior_evaluation_result_summary_verified"]
            and identity["supplement_explicitly_cites_prior_evaluation_summary"]
            and not identity["original_lot_observation_or_specimen_linkage_verified"],
            "Published evidence layers do not fill the original linkage requirement")
    require(notes["attempt_count"] == 6 and not notes["failed_http_attempts"]
            and len(notes["actual_limitations"]) == 3 and not notes["full_observation_requirement_met"],
            "Domain limitations persist despite successful retrieval")
    require(evidence["formal_admissions"] == 0 and not evidence["payload_retrieved"], "No data admission or payload")
    return {
        "baseline": BASELINE, "input_registry_sha256": digest(registry),
        "reviewed_rows": 1, "sources": 6, "anchor_count": 6,
        "rejected_source_attempts": 0, "scientific_scope_limitations": 3,
        "focused_scopes_added": 0, "pending_demands": [DEMAND],
        "formal_admissions": 0, "g2": "open",
        "status": "structure_ids_receipts_cross_references_verified",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.source_cache:
        verify_cache(args.source_cache, document("evidence_receipts.json"))
    result = json.dumps(verify(), ensure_ascii=False, indent=2) + "\n"
    if args.write:
        (BATCH / "verification.json").write_text(result)
    else:
        require((BATCH / "verification.json").read_text() == result, "Saved receipt reproduces")
        print(result, end="")
