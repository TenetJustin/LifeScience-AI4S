#!/usr/bin/env python3
"""Reproduce the limited negative-scope A12.04 check from immutable evidence."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
BASE = "ba93acc0241adab029fa39d63a191a3f1f374402"
M1 = "02_taxonomy/m1/"
HEX = re.compile(r"[a-f0-9]{64}")
REVIEW = json.loads((AUDIT / "review.json").read_bytes())
SOURCES = json.loads((AUDIT / "source_receipts.json").read_bytes())


def original(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def select(record, pointer):
    assert pointer.startswith("/")
    for part in pointer[1:].split("/"):
        record = record[int(part)] if isinstance(record,list) else record[part]
    return record


def read_reference(ref):
    path, pointer = ref.split("#",1)
    return select(original(path),pointer)


def disposition(case):
    if not case["located"]:
        return "identity_pending"
    roles = {
        "macroscopic_survey_observation": "outside_macro_scope",
        "listed_crop_production": "outside_production_scope",
        "environment_context": "context_only",
        "bibliographic_scope_only": "context_only",
        "mixed_major_outputs": "competition_pending",
        "unreviewed_target_scope": "target_positive_not_adjudicated",
    }
    return roles.get(case["role"],"role_pending")


def check_baseline():
    tree = original(M1 + "candidate_nodes.json")
    node = select(tree,REVIEW["target_pointer"])
    assert tree["version"] == REVIEW["candidate_version"] and tree["g2"] == REVIEW["g2"] == "open"
    assert node["node_id"] == REVIEW["target"] == "A12.04" and node["parent_id"] == "A12"
    assert node["candidate_definition"] and node["candidate_exclusion"]
    assert node["scientific_containment_status"] == "open_boundary_conflict"
    assert len(node["child_ids"]) == 3
    prior = REVIEW["prior_records"]
    audit = select(original(M1 + "node_audit.json"),prior["node_audit_pointer"])
    assert audit["node_id"] == node["node_id"]
    assert audit["scientific_review"] == "inherited_scope_pending_independent_signoff"
    conflict = select(original(M1 + "conflict_review.json"),prior["conflict_pointer"])
    assert conflict["issue_id"] == prior["conflict_id"] == "S12" and conflict["state"] == prior["conflict_state"]
    assert REVIEW["target"] in conflict["nodes"].split("|")
    trace = select(original("02_taxonomy/science_review/phase03_issue_trace_next/ledger.json"),prior["trace_pointer"])
    assert trace["issue_id"] == prior["conflict_id"] and trace["evidence_trace_state"] == prior["trace_state"]
    assert trace["formal_acceptance"] is False
    authorities = original(M1 + "authority_audit.json")["mappings"]
    for item in prior["authorities"]:
        row = authorities[item["index"]]
        assert row["node_id"] == node["node_id"] and row["endpoint"] == item["endpoint"]
        assert row["relation"] == item["relation"] == "related"
        assert row["m1_source_check"] == "source_fields_reproduced"
        assert row["m1_scope_check"] == "candidate_related_pending_semantic_review"
    mappings = original(M1 + "crosswalk.json")["mappings"]
    for item in prior["historical_pairs"]:
        assert item["number"] == item["i"]+1
        row = mappings[item["i"]]
        assert (row["a_node_id"],row["e_node_id"],row["m1_disposition"]) == (item["a"],item["e"],item["state"])
    return [item["number"] for item in prior["historical_pairs"]]


def check_sources():
    marks = {
        "NEON-RELEASE-2025":{"specific_release","bird_point_counts","observation_description"},
        "USDA-2024-ISSUE":{"series_title","issue_date"},
        "USDA-CROP-SERIES":{"series_title","production_scope"},
    }
    assert SOURCES.keys() == marks.keys()
    for source_id, expected in marks.items():
        source = SOURCES[source_id]
        assert source["http_status"] == 200 and source["status"] == "scope_located"
        assert source["effective_url"] == source["url"] and source["url"].startswith("https://")
        assert HEX.fullmatch(source["response_sha256"]) and source["retrieved_utc"] and source["response_bytes"] > 0
        assert source["markers"].keys() == expected and all(source["markers"].values())
    neon = SOURCES["NEON-RELEASE-2025"]["safe_fields"]
    assert neon["doi"] == "10.48443/3nka-yg96"
    assert neon["version"] == "RELEASE-2025" and neon["publication_year"] == 2025
    assert SOURCES["USDA-2024-ISSUE"]["safe_fields"]["publication_date"] == "2025-01-10"
    return {key:record["http_status"] for key,record in SOURCES.items()}


def check_cases(field):
    answers = {}
    for case in REVIEW[field]:
        key = case["id"]
        assert key not in answers
        if field == "public_cases":
            source = SOURCES[case["identity_proof"]]
            assert case["direct_output"] and case["limit"] and source["status"] == "scope_located"
            prior = read_reference(case["prior_scope"])
            if key == "NEON_RELEASE_2025":
                assert prior["role"] == "fixed_observed_survey_release" and prior["event_non_detection_verified"] is False
                assert prior["version"] == source["safe_fields"]["version"]
                assert prior["paths"] == ["A06.03.03","E02.02.01.03"]
            if key == "USDA_CROP_PRODUCTION_2024":
                assert prior["scope"] == "crop_production_indicator"
                assert prior["publication_version"] == source["safe_fields"]["publication_date"]
                assert SOURCES[case["scope_proof"]]["markers"]["production_scope"]
                assert prior["nodes"] == ["A08.01.02","E04.02.01.01"]
        result = disposition(case)
        assert result == case["expected"]
        answers[key] = result
    return answers


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["apply_to_tree"] is False
    pairs = check_baseline()
    sources = check_sources()
    public = check_cases("public_cases")
    assert Counter(public.values()) == {"outside_macro_scope":1,"outside_production_scope":1}
    bounded = check_cases("shadow_cases")
    assert Counter(bounded.values()) == {
        "outside_macro_scope":1,"outside_production_scope":1,"context_only":2,"identity_pending":2,"role_pending":2,
        "competition_pending":1,"target_positive_not_adjudicated":1,
    }
    print(json.dumps({
        "baseline":BASE,"target":REVIEW["target"],"status":"partial_safe_bounded_results_reproduced","g2":"open",
        "conflict_preserved":"S12","historical_mapping_rows_kept":pairs,"authority_related_anchors_preserved":3,
        "public_metadata_source_statuses":sources,"public_contrasts":public,"synthetic_boundaries":bounded,
        "positive_target_asset_scopes_verified":0,"data_payloads_opened":0,"tree_changed":False,
        "network_requests_during_replay":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
