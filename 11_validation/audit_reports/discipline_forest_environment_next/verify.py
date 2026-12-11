#!/usr/bin/env python3
"""Replay the fixed forest governance versus observation metadata audit."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
BASE = "6860dccbf508e705a2187e552bc996d23d164296"
PREFIX = "02_taxonomy/m1/"
HEX = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((WORK / "review.json").read_bytes())
RECEIPTS = json.loads((WORK / "source_receipts.json").read_bytes())


def frozen(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def classify(case):
    if not case["located"]:
        return "identity_pending"
    role = case["role"]
    if role == "direct_natural_forest_condition":
        if case.get("natural_forest_scope_verified"):
            return "bounded_ecological_observation"
        return "forest_scope_pending"
    return {
        "management_and_certification_indicators":"governance_coverage_context",
        "independent_certification_only":"governance_coverage_context",
        "direct_vegetation_structure":"vegetation_observation_context",
        "reported_biomass_aggregate":"biophysical_measure_distinct",
        "forest_production_result":"forestry_production_context",
        "mixed_direct_outputs":"competition_pending",
    }.get(role,"purpose_pending")


def verify_current_paths():
    tree = frozen(PREFIX + "candidate_nodes.json")
    assert tree["version"] == REVIEW["candidate_version"] and tree["g2"] == REVIEW["g2"] == "open"
    index = {row["node_id"]:row for row in tree["nodes"]}
    for known in REVIEW["existing_ranges"]:
        row = tree["nodes"][known["index"]]
        assert row["node_id"] == known["node"] and row["parent_id"] == known["parent"]
        assert row["node_id"] in index[row["parent_id"]]["child_ids"]
        if known["role"] == "production_forest_context":
            assert "生产" in row["candidate_definition"]
    held = REVIEW["preserved_project_pair"]
    current = frozen(PREFIX + "crosswalk.json")["mappings"][held["index"]]
    assert held["row"] == held["index"]+1
    assert (current["a_node_id"],current["e_node_id"]) == (held["a"],held["e"])
    assert current["m1_disposition"] == held["candidate_state"]
    return held["row"]


def verify_source_proofs():
    located = {key for key,value in RECEIPTS.items() if value["status"] == "located"}
    assert located == {"NEON-VEGETATION-R2025","UNSD-1521"}
    for key in located:
        entry = RECEIPTS[key]
        assert entry["http_status"] == 200 and entry["requested_url"] == entry["effective_url"]
        assert entry["retrieved_utc"] and entry["response_bytes"] > 0 and HEX.fullmatch(entry["response_sha256"])
        assert entry["scope_markers"] and all(value["located"] for value in entry["scope_markers"].values())
    definitions = RECEIPTS["UNSD-1521"]
    assert definitions["document_last_updated"] == "2026-03-27"
    marks = definitions["scope_markers"]
    for key in ("management_plan_series","certification_series","area_change_series","biomass_series"):
        assert marks[key]["page"] == 1
    assert marks["indicator_references_area"]["page"] == 5
    assert marks["plan_reported"]["page"] == 6
    vegetation = RECEIPTS["NEON-VEGETATION-R2025"]["fields"]
    assert vegetation["doi"] == "10.48443/653k-mf13" and vegetation["version"] == "RELEASE-2025"
    assert vegetation["publication_year"] == 2025 and vegetation["title"] == "Vegetation structure (DP1.10098.001)"
    alt = REVIEW["nonqualifying_alternative"]
    registry = RECEIPTS[alt["receipt"]]
    assert registry["http_status"] == 200 and registry["status"] == "identity_only"
    assert registry["fields"]["scope_abstract_present"] is False
    assert registry["fields"]["doi"] == "10.2737/wo-gtr-97"
    assert RECEIPTS[alt["publisher_endpoint"]]["http_status"] == 403
    return {key:{"http_status":value["http_status"],"status":value["status"]} for key,value in RECEIPTS.items()}


def check_records(key):
    observed = {}
    for case in REVIEW[key]:
        ident = case["id"]
        assert ident not in observed
        if key == "public_cases":
            assert case["identity"] and case["direct_scope"] and case["basis"]
            assert RECEIPTS[case["receipt"]]["status"] == "located"
        outcome = classify(case)
        assert outcome == case["expected"]
        observed[ident] = outcome
    return observed


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["task"] == "14.02" and REVIEW["apply_to_tree"] is False
    pair = verify_current_paths()
    source = verify_source_proofs()
    actual = check_records("public_cases")
    shadow = check_records("shadow_cases")
    assert Counter(actual.values()) == {"governance_coverage_context":1,"vegetation_observation_context":1}
    assert len(shadow) == 10 and len(set(shadow.values())) == 9
    print(json.dumps({
        "baseline":BASE,"task":"14.02","status":"bounded_scope_distinction_reproduced","g2":"open",
        "retained_mapping_number":pair,"official_receipts":source,"public_qualifications":actual,
        "shadow_outcomes":shadow,"verified_release_natural_forest_subset":False,"underlying_data_opened":0,
        "network_requests_during_replay":0,"project_classification_applied":False,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
