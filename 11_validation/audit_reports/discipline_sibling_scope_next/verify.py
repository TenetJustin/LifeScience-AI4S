#!/usr/bin/env python3
"""Reproduce the detached orchard and forest land-use scope checks."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

DIR = Path(__file__).resolve().parent
ROOT = DIR.parents[2]
BASE = "e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef"
M1 = "02_taxonomy/m1/"
CHECKSUM = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((DIR / "review.json").read_bytes())
SOURCES = json.loads((DIR / "source_receipts.json").read_bytes())


def pinned(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def resolved(ref):
    path, pointer = ref.split("#",1)
    target = pinned(path)
    for token in pointer[1:].split("/"):
        target = target[int(token)] if isinstance(target,list) else target[token]
    return target


def verdict(example):
    if not example["located"]:
        return "identity_pending"
    scope = {
        "crop_area_report":"horticultural_scope",
        "forest_extent_by_land_class":"forest_inventory_context",
        "orchard_confirmed_agricultural_use":"not_forest_by_authority_land_use",
        "other_woody_cover_reported":"other_land_context",
        "forestry_production_result":"forestry_production_scope",
        "vegetation_ecology_only":"ecological_neighbor",
        "joint_deliverables_unseparated":"competition_pending",
    }
    return scope.get(example["role"],"primary_scope_pending")


def verify_public_sources():
    confirmed = {"NASS-CENSUS-2022-TABLE-37","FAO-FRA-2025-REPORT","FAO-FRA-2025-TERMS"}
    for key in confirmed:
        source = SOURCES[key]
        assert source["status"] == "located" and source["http_status"] == 200
        assert source["url"] == source["effective_url"] and source["url"].startswith("https://")
        assert CHECKSUM.fullmatch(source["response_sha256"]) and source["retrieved_utc"] and source["response_bytes"] > 0
    for key in ("FAO-FRA-TERMS-LEGACY","FAO-FRA-REPORT-MARKETING"):
        assert SOURCES[key]["status"] == "unavailable" and SOURCES[key]["http_status"] == 403

    official = REVIEW["authority_boundaries"]
    terms = SOURCES[official["source"]]
    original_terms = resolved(official["historical_terms_receipt"])
    original_report = resolved(official["historical_report_receipt"])
    assert original_terms["id"] == "FAO_FRA_TERMS" and original_terms["effective_url"] == terms["effective_url"]
    assert original_terms["sha256"] == terms["response_sha256"]
    assert original_report["id"] == "FAO_FRA_DIGITAL"
    assert original_report["sha256"] == SOURCES["FAO-FRA-2025-REPORT"]["response_sha256"]
    excerpts = terms["scope_excerpts"]
    assert excerpts["forest_agricultural_land_exclusion"]["pdf_page"] == official["forest_pdf_page"] == 9
    assert "predominantly under agricultural" in excerpts["forest_agricultural_land_exclusion"]["excerpt"]
    assert excerpts["forest_fruit_tree_exclusion"]["pdf_page"] == 9
    assert excerpts["forest_fruit_tree_exclusion"]["excerpt"].startswith("Excludes tree stands")
    assert excerpts["other_tree_cover_section"]["pdf_page"] == official["other_woody_cover_pdf_page"] == 15
    assert excerpts["other_tree_cover_section"]["excerpt"] == "1e Other land with tree cover"
    assert excerpts["other_tree_cover_fruit_tree_scope"]["pdf_page"] == 15
    assert excerpts["other_tree_cover_fruit_tree_scope"]["excerpt"].startswith("Includes tree stands")
    assert all("fruit tree plantations" in excerpts[key]["excerpt"]
               for key in ("forest_fruit_tree_exclusion","other_tree_cover_fruit_tree_scope"))
    return {key:receipt["http_status"] for key,receipt in SOURCES.items()}


def verify_existing_paths():
    tree = pinned(M1 + "candidate_nodes.json")
    nodes = {row["node_id"]:row for row in tree["nodes"]}
    assert tree["version"] == REVIEW["version"] and tree["g2"] == REVIEW["g2"] == "open"
    peers = {}
    for block in REVIEW["candidate_peers"]:
        side = block["track"]
        parent = nodes[block["parent"]]
        first = tree["nodes"][block["crop_index"]]
        second = tree["nodes"][block["forest_index"]]
        assert first["node_id"] == block["crop_node"] and second["node_id"] == block["forest_node"]
        assert parent["scheme"] == first["scheme"] == second["scheme"] == side
        assert parent["node_id"] == first["parent_id"] == second["parent_id"]
        assert parent["parent_id"] == f"{side}-ROOT"
        assert second["node_id"] in first["peer_ids"] and first["node_id"] in second["peer_ids"]
        peers[side] = [first["node_id"],second["node_id"]]
    assert set(peers) == {"A","E"}

    crosswalk = pinned(M1 + "crosswalk.json")["mappings"]
    for item in REVIEW["existing_mapping_anchors"]:
        assert item["row"] == item["index"]+1
        retained = crosswalk[item["index"]]
        assert (retained["a_node_id"],retained["e_node_id"]) == (item["a"],item["e"])
        assert retained["m1_disposition"] == item["history"] == "phase03_conditional_carried"
    return peers


def check_cases(field):
    checked = {}
    for case in REVIEW[field]:
        key = case["id"]
        assert key not in checked
        if field == "primary_release_cases":
            source = SOURCES[case["source"]]
            assert case["identity"] and case["limit"] and case["direct_output"] and case["settled_identity"]
            assert source["status"] == "located"
            assert case["markers"] and all(source["anchors"][marker] for marker in case["markers"])
        observed = verdict(case)
        assert observed == case["expected"]
        checked[key] = observed
    return checked


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["task"] == "14.05" and REVIEW["apply_to_tree"] is False
    sources = verify_public_sources()
    peers = verify_existing_paths()
    releases = check_cases("primary_release_cases")
    tests = check_cases("shadow_cases")
    assert Counter(releases.values()) == {"horticultural_scope":1,"forest_inventory_context":1}
    assert len(tests) == 10 and len(set(tests.values())) == 9
    print(json.dumps({
        "baseline":BASE,"task":"14.05","status":"bounded_peer_scope_reproduced","g2":"open",
        "public_source_statuses":sources,"same_parent_candidate_pairs":peers,
        "published_primary_case_results":releases,"synthetic_cases":tests,
        "new_project_mappings_applied":False,"statistical_payloads_opened":0,"replay_network_requests":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
