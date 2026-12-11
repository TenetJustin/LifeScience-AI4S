#!/usr/bin/env python3
"""Verify the detached horticulture peer-range review."""

import gzip
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
BASE = "522949b5f52a1d10c98dbf1425697962caf42350"
STANDARD = "01_research/classification_standards/normalized/"
DIGEST = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((WORK / "review.json").read_bytes())
SOURCES = json.loads((WORK / "source_receipts.json").read_bytes())


def git_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def committed(path):
    return json.loads(git_bytes(path))


def decision(role, located, linked_object_scope=False):
    if not located:
        return "identity_pending"
    if role == "postharvest_change":
        return "bounded_postharvest_candidate" if linked_object_scope else "relation_pending"
    dispositions = {
        "production_aggregate": "production_context",
        "documented_horticulture_production": "bounded_horticultural_result",
        "quality_standard": "reference_only",
        "documented_quality_observation": "bounded_quality_candidate",
        "inventory_aggregate": "inventory_context",
        "multiple_direct_outcomes": "competition_pending",
        "food_packaging": "neighbor_food_scope",
        "stock_context_and_grade_descriptions": "context_without_outcome",
    }
    return dispositions.get(role, "purpose_pending")


def verify_source_receipts():
    located = set(SOURCES) - {"INITIAL-VEGETABLE-ISSUE","INITIAL-POTATO-ISSUE"}
    assert len(located) == 6
    for key, receipt in SOURCES.items():
        assert receipt["retrieved_utc"] and receipt["url"].startswith("https://")
        if key in located:
            assert receipt["status"] == "located" and receipt["http_status"] == 200
            assert receipt["url"] == receipt["effective_url"]
            assert DIGEST.fullmatch(receipt["response_sha256"]) and receipt["response_bytes"] > 0
        else:
            assert receipt["status"] == "unavailable" and receipt["http_status"] == 404
            assert "response_sha256" not in receipt
    return {key: receipt["http_status"] for key, receipt in SOURCES.items()}


def verify_peer():
    tree = committed("02_taxonomy/m1/candidate_nodes.json")
    assert tree["version"] == REVIEW["version"] and tree["g2"] == REVIEW["g2"] == "open"
    nodes = {row["node_id"]:row for row in tree["nodes"]}
    crosswalk = committed("02_taxonomy/m1/crosswalk.json")["mappings"]
    ranges = REVIEW["peer_anchor"]
    for case in ("current_neighbor","unreopened_comparator"):
        marker = ranges[case]
        index = int(marker["pointer"].split("/")[-1])
        row = crosswalk[index]
        assert index == marker["row"] - 1
        assert (row["a_node_id"],row["e_node_id"]) == (marker["a"],marker["e"])
        assert row["m1_disposition"] == marker["baseline_status"]
    for side, parent in {"a":"A08.02","e":"E04.02.01"}.items():
        peer = ranges["current_neighbor"][side]
        comparator = ranges["unreopened_comparator"][side]
        assert nodes[peer]["parent_id"] == nodes[comparator]["parent_id"] == parent
        assert all(item in nodes[parent]["child_ids"] for item in (peer,comparator))
    assert set(REVIEW["peer_objects"]) == {"production","quality","postharvest"}


def verify_authority():
    anchor = REVIEW["authority"]
    fresh = SOURCES[anchor["source_id"]]
    cells = fresh["cells"]
    registry = committed("07_evidence/evidence_registry.json")["evidence"]
    original = next(row for row in registry if row["id"] == "ANZSRC-FOR-XLSX")
    assert fresh["response_sha256"] == original["source_sha256"]
    assert fresh["effective_url"] == original["source_url"] and fresh["response_bytes"] == original["source_bytes"]
    assert anchor["version"] == original["version"]
    assert cells["Contents!A4"].endswith("24 October 2025")
    assert str(cells[anchor["locator"]["code"]]) == anchor["scope_id"].split(":")[-1]
    assert cells[anchor["locator"]["title"]] == anchor["label"]
    assert cells["Table 4!B18"] == 3008 and cells["Table 4!B16"] == 3006
    excluded = cells[anchor["locator"]["bounded_exclusion"]]
    assert "included in Group 3006 Food sciences" in excluded["bounded_clause"]
    assert DIGEST.fullmatch(excluded["body_sha256"])
    rows = gzip.decompress(git_bytes(STANDARD + "nodes.jsonl.gz")).splitlines()
    norm = json.loads(rows[anchor["normalized_node_line"] - 1])
    assert norm["id"] == anchor["scope_id"] and norm["label"] == anchor["label"]
    assert norm["definition"] == cells[anchor["locator"]["group_definition"]]
    edges = gzip.decompress(git_bytes(STANDARD + "edges.jsonl.gz")).splitlines()
    edge = json.loads(edges[anchor["normalized_edge_line"] - 1])
    assert edge["child_id"] == anchor["scope_id"] and edge["parent_id"] == "ANZSRC-FOR:30"
    audit = committed("02_taxonomy/m1/authority_audit.json")["mappings"]
    for reference in anchor["existing_related_references"]:
        record = audit[reference["index"]]
        assert record["node_id"] == reference["node"] and record["endpoint"] == anchor["scope_id"]
        assert record["relation"] == "related"
    return len(anchor["existing_related_references"])


def verify_cases():
    public = {}
    for case in REVIEW["public_cases"]:
        assert case["id"] not in public and case["unit_semantics"] and case["limitation"]
        assert set(case["anchors"]) == {case["identity_source"],case["scope_source"]}
        for key, markers in case["anchors"].items():
            assert SOURCES[key]["status"] == "located"
            assert markers and all(SOURCES[key]["markers"][marker] for marker in markers)
        if "publication_date" in case:
            assert case["publication_date"] in SOURCES[case["identity_source"]]["effective_url"]
        result = decision(case["role"],True)
        assert result == case["expected"]
        public[case["id"]] = result
    assert Counter(public.values()) == {"production_context":1,"inventory_context":1,"reference_only":1}
    shadow = {}
    for case in REVIEW["shadow_cases"]:
        answer = decision(case["role"],case["located"],case.get("linked_object_scope",False))
        assert case["id"] not in shadow and answer == case["expected"]
        shadow[case["id"]] = answer
    assert len(shadow) == 12 and len(set(shadow.values())) == 12
    return public, shadow


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["classification_change_applied"] is False
    receipts = verify_source_receipts()
    verify_peer()
    authorities = verify_authority()
    public, shadow = verify_cases()
    print(json.dumps({
        "baseline": BASE, "status":"partial_peer_ranges_reproduced","g2":REVIEW["g2"],
        "peer_row_reviewed":163,"comparator_row_untouched":162,
        "fixed_source_statuses":receipts,"scope_marker_existing_references_kept_related":authorities,
        "public_scope_results":public,"shadow_results":shadow,
        "direct_quality_and_postharvest_change_releases_verified":0,
        "scientific_asset_data_files_downloaded":0,"network_calls_during_replay":0,
        "changes_to_project_tree_or_mapping":False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
