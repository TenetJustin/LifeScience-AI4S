#!/usr/bin/env python3
"""Verify the detached welfare-coverage finding and its bounded contrasts."""

import json
import re
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
BASE = "189c36aead0c1144cc37990d8d80852997cb765a"
M1 = "02_taxonomy/m1/"
DIGEST = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((WORK / "review.json").read_bytes())
SOURCES = json.loads((WORK / "source_receipts.json").read_bytes())


def original(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def resolve(link):
    path, pointer = link.split("#",1)
    item = original(path)
    for part in pointer[1:].split("/"):
        item = item[int(part)] if isinstance(item,list) else item[part]
    return item


def classify(record):
    if not record["located"]:
        return "identity_pending"
    role = record["role"]
    if role == "observed_group_welfare_proxy":
        established = record.get("role_confirmed") and record["level"] == "group_and_time"
        return "bounded_welfare_result" if established else "welfare_evidence_pending"
    return {
        "institutional_advice":"reference_context",
        "production_context":"production_context",
        "annual_husbandry_summary":"production_context",
        "ordinary_macro_behavior":"ordinary_behavior_context",
        "multiple_primary_outcomes":"competition_pending",
    }.get(role,"purpose_pending")


def check_scope():
    tree = original(M1 + "candidate_nodes.json")
    index = {node["node_id"]:node for node in tree["nodes"]}
    assert tree["version"] == REVIEW["candidate_version"] and tree["g2"] == REVIEW["g2"] == "open"
    for entry in REVIEW["candidate_paths"]:
        node = tree["nodes"][entry["tree_index"]]
        assert node["node_id"] == entry["node"] and node["parent_id"] == entry["parent"]
        assert node["node_id"] in index[entry["parent"]]["child_ids"]
        assert "福利" in node["name_zh"] and "生产" in node["name_zh"]
    retained = REVIEW["retained_historical_mapping"]
    crosswalk = original(M1 + "crosswalk.json")["mappings"]
    row = crosswalk[retained["index"]]
    assert retained["index"] == retained["row"]-1
    assert [row["a_node_id"],row["e_node_id"]] == [p["node"] for p in REVIEW["candidate_paths"]]
    assert row["m1_disposition"] == retained["review_status"] and row["previous_status"] == retained["scope"]
    assert retained["new_equivalence_claim"] is False

    authority = REVIEW["authority"]
    earlier = resolve(authority["previous_gap_record"])
    assert earlier["code"] == authority["code"].split(":")[-1] and earlier["coverage"] == authority["previous_gap"]
    receipt = resolve(authority["receipt"])["cells"]
    assert receipt[authority["locator"]] == authority["label"] and receipt["Table 3!C42"] == 300306
    assert receipt["Table 3!B36"] == 3003 and authority["parent"] == "ANZSRC-FOR:3003"
    return retained["row"]


def check_sources():
    names = {"WELFARE-PUBLISHER-CITATION","WELFARE-PUBLISHER-DEPOSIT","UK-AWC-ADVICE",
             "USDA-MILK-PRODUCTION-SERIES","USDA-MILK-PRODUCTION-EDITION"}
    assert SOURCES.keys() == names
    for key in names:
        record = SOURCES[key]
        assert record["http_status"] == 200 and record["status"] == "located"
        assert record["url"].startswith("https://") and record["effective_url"].startswith("https://")
        assert record["retrieved_utc"] and record["bytes_read"] > 0 and DIGEST.fullmatch(record["response_sha256"])
        assert record["markers"] and all(record["markers"].values())
        if key != "WELFARE-PUBLISHER-CITATION":
            assert record["url"] == record["effective_url"] and record["hash_scope"] == "complete_metadata_response"
    citation = SOURCES["WELFARE-PUBLISHER-CITATION"]
    deposit = SOURCES["WELFARE-PUBLISHER-DEPOSIT"]
    assert citation["effective_url"].endswith("/full") and citation["url"].endswith("/abstract")
    assert citation["bytes_read"] == 65_536 and citation["hash_scope"] == "citation_prefix_bytes"
    assert citation["safe_fields"]["citation_title"] == deposit["safe_fields"]["title"]
    assert citation["safe_fields"]["citation_doi"] == deposit["safe_fields"]["doi"] == "10.3389/fanim.2026.1807554"
    assert deposit["safe_fields"]["type"] == "journal-article"
    issued = date(*deposit["safe_fields"]["issued"][0])
    assert issued.isoformat() == citation["safe_fields"]["citation_publication_date"].replace("/","-") == "2026-04-17"
    assert deposit["markers"]["observed_group"] and deposit["markers"]["reported_scores_change"]
    assert SOURCES["USDA-MILK-PRODUCTION-EDITION"]["safe_fields"]["issue_date"] == "2026-11-20"
    return {key:row["http_status"] for key,row in SOURCES.items()}


def check_cases(field):
    statuses = {}
    for row in REVIEW[field]:
        assert row["id"] not in statuses
        if field == "public_cases":
            assert row["observational_support"] and row["limits"] and row["identity"]
            if "evidence" in row:
                assert row["evidence"] and all(SOURCES[key]["status"] == "located" for key in row["evidence"])
            else:
                archive = resolve(row["prior_proof"])
                assert archive["doi"] == "10.5281/zenodo.17691992" and archive["version"] == "6"
                assert archive["role"] == "naturally_observed_group_movement_event"
                assert archive["paths"] == ["A04.03.01","E01.08.02.01"]
        seen = classify(row)
        assert seen == row["expected"]
        statuses[row["id"]] = seen
    return statuses


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["task"] == "14.01" and not REVIEW["tree_or_mapping_change"]
    mapping = check_scope()
    http = check_sources()
    actual = check_cases("public_cases")
    assert Counter(actual.values()) == {
        "bounded_welfare_result":1,"reference_context":1,"production_context":1,"ordinary_behavior_context":1,
    }
    shadow = check_cases("role_examples")
    assert Counter(shadow.values()) == {
        "bounded_welfare_result":1,"welfare_evidence_pending":2,"reference_context":1,
        "production_context":2,"ordinary_behavior_context":1,"identity_pending":1,
        "competition_pending":1,"purpose_pending":1,
    }
    print(json.dumps({
        "baseline":BASE,"task":REVIEW["task"],"status":"bounded_welfare_observation_coverage_reproduced",
        "g2":"open","historical_mapping_preserved":mapping,"exact_source_statuses":http,"public_observations":actual,
        "synthetic_role_checks":shadow,"published_observed_group_scope_examples":1,
        "independent_dataset_identity_confirmed":False,"full_scientific_coverage_confirmed":False,
        "data_or_individual_records_opened":0,"network_requests_during_replay":0,"active_tree_changed":False,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
