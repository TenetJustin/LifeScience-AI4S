#!/usr/bin/env python3
"""Reproduce the detached agricultural resource boundary review."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "a2e57102682b81c0a940c65307bc0b5bb85c890a"
M1 = "02_taxonomy/m1/"
HEX = re.compile(r"[0-9a-f]{64}")
SCOPE = json.loads((HERE / "review.json").read_bytes())
SOURCES = json.loads((HERE / "source_receipts.json").read_bytes())


def committed(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def node_at(tree, pointer):
    assert pointer.startswith("/nodes/")
    return tree["nodes"][int(pointer.split("/")[-1])]


def adjudicate(case):
    if not case["located"]:
        return "identity_pending"
    role = case["role"]
    if role in {"agricultural_resource_result","agricultural_ecosystem_result"}:
        if not case["agricultural_scope_verified"]:
            return "agricultural_scope_pending"
        return "bounded_ag_resource_candidate" if case["result_established"] else "validation_pending"
    if role in {"physical_climate_context","physical_model_input_only","natural_ecology_only"}:
        return "environmental_context"
    if role in {"policy_only","implementation_administration"}:
        return "administrative_context"
    return {
        "potential_application_claim":"validation_pending",
        "method_performance":"method_scope",
        "multiple_primary_results":"competition_pending",
    }.get(role,"purpose_pending")


def check_active_tree():
    tree = committed(M1 + "candidate_nodes.json")
    audit = committed(M1 + "node_audit.json")
    crosswalk = committed(M1 + "crosswalk.json")["mappings"]
    assert tree["version"] == SCOPE["candidate_version"] and tree["g2"] == SCOPE["g2"] == "open"
    parent = node_at(tree,SCOPE["target_pointer"])
    current_audit = node_at(audit,SCOPE["target_pointer"])
    assert parent["node_id"] == current_audit["node_id"] == SCOPE["target"] == "E04.05"
    assert parent["parent_id"] == "E04" and parent["scientific_containment_status"] == "open_boundary_conflict"
    assert current_audit["scientific_review"].endswith("pending_independent_signoff")
    focus = SCOPE["focused_child"]
    branch = node_at(tree,focus["parent_pointer"])
    leaf = node_at(tree,focus["pointer"])
    assert (branch["node_id"],leaf["node_id"]) == (focus["parent"],focus["node"])
    assert branch["parent_id"] == parent["node_id"] and leaf["parent_id"] == branch["node_id"]
    assert branch["node_id"] in parent["child_ids"] and leaf["node_id"] in branch["child_ids"]
    assert "纯物理环境" in parent["candidate_exclusion"]
    for reference in SCOPE["preserved_mapping_rows"]:
        assert reference["index"] == reference["number"]-1
        line = crosswalk[reference["index"]]
        assert (line["a_node_id"],line["e_node_id"],line["m1_disposition"]) == (
            reference["a"],reference["e"],reference["state"])
    return [row["number"] for row in SCOPE["preserved_mapping_rows"]]


def check_current_sources():
    expected = {
        "NASS-IWMS-2023":{"publication_edition","survey_unit_area","table7_estimated_use"},
        "NOAA-2023-ANNUAL-REVIEW":{"expressed_reporting_year","published_date","global_physical_result"},
    }
    for key, markers in expected.items():
        record = SOURCES[key]
        assert record["http_status"] == 200 and record["status"] == "scope_located"
        assert record["requested_url"] == record["effective_url"] and record["requested_url"].startswith("https://")
        assert record["retrieved_utc"] and record["response_bytes"] > 0 and HEX.fullmatch(record["response_sha256"])
        assert record["markers"].keys() == markers and all(record["markers"].values())
    alternative = SOURCES["NCEI-ANNUAL-ALTERNATIVE"]
    assert alternative["http_status"] == 200 and alternative["status"] == "scope_unconfirmed"
    assert not any(alternative["markers"].values())
    assert SOURCES["USGS-WATER-ALTERNATIVE"]["http_status"] == 403
    assert SOURCES["NASS-UNCONFIRMED-NEWSROUTE"]["http_status"] == 404
    first_probe = json.loads((HERE / "initial_marker_receipt.json").read_bytes())["observation"]
    assert first_probe["requested_url"] == SOURCES["NOAA-2023-ANNUAL-REVIEW"]["requested_url"]
    assert first_probe["http_status"] == 200 and first_probe["status"] == "scope_unconfirmed"
    assert first_probe["markers"]["expressed_reporting_year"] is False
    assert first_probe["markers"]["published_date"] and first_probe["markers"]["global_physical_result"]
    return {key:{"http_status":row["http_status"],"scope_status":row["status"]} for key,row in SOURCES.items()}


def verify_cases(field):
    result = {}
    for case in SCOPE[field]:
        assert case["id"] not in result
        if field == "public_cases":
            reviewed = SOURCES[case["receipt"]]
            assert reviewed["status"] == "scope_located"
            assert case["locator"] and case["version_note"] and case["limit"]
            assert case["unit_semantics"]
        outcome = adjudicate(case)
        assert outcome == case["expected"]
        result[case["id"]] = outcome
    return result


def main():
    assert SCOPE["baseline"] == BASE and SCOPE["apply_to_tree"] is False
    rows = check_active_tree()
    sources = check_current_sources()
    public = verify_cases("public_cases")
    shadow = verify_cases("shadow_cases")
    assert public == {"IWMS_2023_TABLE_7":"bounded_ag_resource_candidate",
                       "NOAA_GLOBAL_CLIMATE_2023":"environmental_context"}
    assert Counter(shadow.values()) == {
        "bounded_ag_resource_candidate":2,"agricultural_scope_pending":1,"environmental_context":3,
        "administrative_context":2,"validation_pending":3,"method_scope":1,
        "identity_pending":1,"competition_pending":1,"purpose_pending":1,
    }
    print(json.dumps({
        "baseline":BASE,"target":SCOPE["target"],"status":"partial_resource_boundary_reproduced","g2":"open",
        "preserved_existing_mapping_rows":rows,"public_source_statuses":sources,"public_cases":public,
        "shadow_cases":shadow,"agroecological_effect_or_policy_efficacy_verified":False,
        "data_files_opened":0,"tree_or_mapping_modified":False,"replay_network_calls":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
