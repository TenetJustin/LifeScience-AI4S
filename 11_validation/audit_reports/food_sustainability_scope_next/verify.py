#!/usr/bin/env python3
"""Verify food system indicator scopes and the detached discovery proposal."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "db01baf63706ad4f15d064243b1edd306586d7ed"
TREE = "02_taxonomy/m1/candidate_nodes.json"
AUDIT = "02_taxonomy/m1/authority_audit.json"
DIGEST = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((HERE / "review.json").read_bytes())
SOURCES = json.loads((HERE / "source_receipts.json").read_bytes())


def committed(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT))


def classify(example):
    if not example["scope_located"]:
        return "identity_pending"
    role = example["role"]
    if role == "context_only":
        return "context_only"
    if role == "mixed_indicators":
        return "keep_series_semantics_separate"
    units = {
        "food_loss_index": "base_index",
        "food_loss_percentage": "percentage",
        "food_waste_index": "base_index",
        "food_waste_per_capita": "per_capita_amount",
    }
    if role not in units or not example["basis_known"] or example["stage"] == "unknown":
        return "pending_role_or_scope"
    stage = example["stage"]
    if role in {"food_loss_index", "food_loss_percentage"}:
        if stage == "harvest_country_exception" and example["unit"] == units[role]:
            return "country_scope_only"
        permitted = {"postharvest_pre_retail"}
    else:
        permitted = {"retail", "food_service", "household"}
    if stage not in permitted:
        return "stage_outside_indicated_scope"
    if example["unit"] != units[role]:
        return "unit_role_conflict"
    return "bounded_aggregate_candidate"


def verify_source_scope():
    assert {record["id"] for record in REVIEW["indicators"]} == {"12.3.1(a)", "12.3.1(b)"}
    for indicator in REVIEW["indicators"]:
        receipt = SOURCES[indicator["authority_receipt"]]
        assert receipt["status"] == "official_definition_located"
        assert receipt["http_status"] == 200 and receipt["content_type"] == "application/pdf"
        assert receipt["effective_url"] == receipt["requested_url"]
        assert receipt["requested_url"].startswith("https://unstats.un.org/sdgs/metadata/files/")
        assert receipt["response_bytes"] > 0 and receipt["retrieved_utc"]
        assert DIGEST.fullmatch(receipt["response_sha256"])
        assert receipt["document_last_updated"] == indicator["metadata_last_updated"]
        assert receipt["scope_markers"] == {key: {"page": page, "found": True}
                                            for key, page in indicator["source_anchors"].items()}
        assert indicator["dataset_identity"] == "indicator_definition_only"
        assert indicator["semantic_coverage"] == "direct_bounded_subtopic"
    for key in ("FAO-INDICATOR-PAGE", "UNEP-2024-LANDING"):
        assert SOURCES[key]["http_status"] == 403 and SOURCES[key]["status"] == "http_unavailable"
        assert "response_sha256" not in SOURCES[key]
    return sum(len(SOURCES[item["authority_receipt"]]["scope_markers"]) for item in REVIEW["indicators"])


def verify_parent_scope():
    before = committed(TREE)
    assert before["version"] == REVIEW["version"] and before["g2"] == REVIEW["g2"] == "open"
    nodes = {record["node_id"]: record for record in before["nodes"]}
    assert set(REVIEW["existing_scope"]) == {"A14", "E04.06", "A14.03.03", "E04.06.03.03"}
    for node_id, entry in REVIEW["existing_scope"].items():
        index = int(entry["locator"].split("/")[-1])
        assert before["nodes"][index] == nodes[node_id]
        assert entry["supported"] and entry["gap"]
    assert nodes["A14"]["parent_id"] == "A-ROOT" and nodes["E04.06"]["parent_id"] == "E04"
    assert nodes[nodes["A14.03.03"]["parent_id"]]["parent_id"] == "A14"
    assert nodes[nodes["E04.06.03.03"]["parent_id"]]["parent_id"] == "E04.06"
    for node_id in ("A14", "E04.06"):
        assert REVIEW["existing_scope"][node_id]["status"] == "partially_applicable"
        for expression in ("食品", "品质"):
            assert expression in nodes[node_id]["candidate_definition"]
        assert "供应链损失" not in nodes[node_id]["candidate_definition"]
    for node_id in ("A14.03.03", "E04.06.03.03"):
        assert REVIEW["existing_scope"][node_id]["status"] == "adjacent_stage"
        assert all(word in nodes[node_id]["candidate_definition"] for word in ("包装", "储藏"))
    discover = REVIEW["candidate_discovery_entry"]
    assert discover["suggested_reference_paths"] == ["A14", "E04.06"]
    assert discover["status"] == "candidate_only" and discover["kind"] == "cross_track_discovery_reference"
    assert discover["official_code_assigned"] is False
    assert all(discover["label_zh"] not in node["name_zh"] for node in nodes.values())
    return {node_id: entry["status"] for node_id, entry in REVIEW["existing_scope"].items()}


def verify_related_authority():
    anchor = REVIEW["prior_authority"]
    origin = committed(anchor["source"])
    assert origin["authority_id"] == "ANZSRC-FOR-XLSX"
    assert origin["selected_cells"][anchor["locator"]] == anchor["title"]
    assert origin["selected_cells"]["Table 3!C74"] == 300606 and anchor["code"] == "ANZSRC-FOR:300606"
    assert origin["selected_cells"]["Table 4!B16"] == 3006 and anchor["group"] == "ANZSRC-FOR:3006"
    assert anchor["whole_topic_equivalence"] is False
    assert not any(row["endpoint"] == anchor["code"] for row in committed(AUDIT)["mappings"])


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["task"] == "14.02"
    assert REVIEW["no_automatic_tree_change"] is True
    verify_related_authority()
    source_checks = verify_source_scope()
    coverage = verify_parent_scope()
    results = {}
    for example in REVIEW["role_examples"]:
        result = classify(example)
        assert example["id"] not in results and result == example["expected"]
        results[example["id"]] = result
    assert Counter(results.values()) == {
        "bounded_aggregate_candidate": 4, "stage_outside_indicated_scope": 3, "country_scope_only": 1,
        "unit_role_conflict": 1, "context_only": 2, "pending_role_or_scope": 2, "identity_pending": 1,
        "keep_series_semantics_separate": 1,
    }
    print(json.dumps({
        "baseline": BASE, "task":"14.02", "status":"partial_discovery_scope_reproduced", "g2": REVIEW["g2"],
        "official_definition_anchors_confirmed": source_checks,
        "source_statuses": {key: receipt["http_status"] for key, receipt in SOURCES.items()},
        "existing_parent_coverage": coverage, "role_example_results": results,
        "independent_indicator_datasets_checked": 0, "data_payloads_accessed": 0,
        "classification_paths_applied": False, "network_requests_during_replay": 0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
