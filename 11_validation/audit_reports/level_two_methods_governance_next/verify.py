#!/usr/bin/env python3
"""Confirm the detached methods-and-governance scope audit."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
BASE = "a7e434fe8f1184a7651a98f993ca2a2826a3c628"
PREFIX = "02_taxonomy/m1/"
CHECKSUM = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((WORK / "review.json").read_bytes())
SOURCES = json.loads((WORK / "source_receipts.json").read_bytes())


def frozen(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASE}:{path}"],cwd=ROOT))


def select(value, path):
    assert path.startswith("/")
    for token in path[1:].split("/"):
        key = token.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value,list) else value[key]
    return value


def selected_ref(reference):
    file, path = reference.split("#",1)
    return select(frozen(file),path)


def decide(case):
    if not case["located"]:
        return "identity_pending"
    role = case["role"]
    evaluations = {
        "implementation_evaluation":"bounded_implementation_evaluation",
        "scientific_method_evaluation":"method_evaluation_candidate",
    }
    if role in evaluations:
        return evaluations[role] if case.get("observed_comparison") else "evaluation_evidence_pending"
    if role in {"workflow_description","workflow_run_log","per_asset_conformance_receipt","metadata_fields_only"}:
        return "provenance_context_only"
    roles = {
        "formal_standard":"normative_representation_context",
        "governance_guidance":"normative_governance_context",
        "domain_research_content":"domain_content",
        "mixed_primary_deliveries":"competition_pending",
    }
    return roles.get(role,"purpose_pending")


def check_hierarchy():
    tree = frozen(PREFIX + "candidate_nodes.json")
    audit = frozen(PREFIX + "node_audit.json")
    maps = frozen(PREFIX + "crosswalk.json")["mappings"]
    assert tree["version"] == REVIEW["candidate_version"] and tree["g2"] == REVIEW["g2"] == "open"
    nodes = {record["node_id"]:record for record in tree["nodes"]}
    for node in REVIEW["targets"]:
        active = select(tree,node["record"])
        status = select(audit,node["audit"])
        assert active["node_id"] == status["node_id"] == node["node"]
        assert active["parent_id"] == node["parent"] and active["classification_basis"] == node["axis"]
        assert nodes[node["parent"]]["parent_id"] == f"{active['scheme']}-ROOT"
        assert active["scientific_containment_status"] == status["prior_containment_status"] == "open_boundary_conflict"
        assert status["scientific_review"].endswith("pending_independent_signoff")
        assert all(nodes[child]["parent_id"] == node["node"] for child in active["child_ids"])
    assert len(nodes["A10.06"]["child_ids"]) == 3 and len(nodes["E06.04"]["child_ids"]) == 2
    for row in REVIEW["inherited_relationships"]:
        assert row["number"] == row["index"] + 1
        original = maps[row["index"]]
        assert (original["a_node_id"],original["e_node_id"]) == (row["a"],row["e"])
        assert original["a_to_e"] == original["e_to_a"] == row["relation"]
        assert original["m1_disposition"] == row["state"]
    return [row["number"] for row in REVIEW["inherited_relationships"]]


def check_sources():
    originals = {"SHACL-RECOMMENDATION","SHACL-IMPLEMENTATION-REPORT",
                 "RDA-RECOMMENDATION-REGISTRY","RDA-NATIVE-EDITION"}
    assert {key for key, data in SOURCES.items() if data["status"] == "located"} == originals
    for origin in originals:
        snapshot = SOURCES[origin]
        assert snapshot["http_status"] == 200 and snapshot["url"] == snapshot["effective_url"]
        assert snapshot["url"].startswith("https://") and snapshot["retrieved_utc"] and snapshot["response_bytes"] > 0
        assert CHECKSUM.fullmatch(snapshot["response_sha256"]) and all(snapshot["scope_markers"].values())
    rec = SOURCES["SHACL-RECOMMENDATION"]
    impl = SOURCES["SHACL-IMPLEMENTATION-REPORT"]
    assert rec["fields"] == {"publication_date":"2017-07-20","publication_stage":"W3C Recommendation"}
    assert rec["scope_markers"]["linked_implementation_report"]
    assert impl["fields"]["edition"] is None and impl["scope_markers"]["outcome_rows"]
    rda = SOURCES["RDA-RECOMMENDATION-REGISTRY"]["fields"]
    archive = SOURCES["RDA-NATIVE-EDITION"]["fields"]
    assert rda["doi"] == archive["doi"] == "10.15497/rda00050"
    assert (rda["version"],archive["version"]) == ("1","1.0")
    assert rda["publication_year"] == 2020 and archive["publication_date"] == "2020-06-25"
    assert rda["type"] == "Recommendation" and rda["publisher"] == "Research Data Alliance"
    assert SOURCES["INITIAL-SHACL-REPORT-SLUG"]["http_status"] == 404
    assert SOURCES["NIST-ADJACENT-DOI"]["http_status"] == 403
    return {key:record["http_status"] for key,record in SOURCES.items()}


def verify_public():
    checked = {}
    for case in REVIEW["public_cases"]:
        assert case["id"] not in checked and case["identity"] and case["limit"]
        if "supports" in case:
            assert case["supports"] and all(SOURCES[key]["status"] == "located" for key in case["supports"])
            if case["role"] == "implementation_evaluation":
                assert case["observed_comparison"]
                assert SOURCES["SHACL-IMPLEMENTATION-REPORT"]["scope_markers"]["actual_submitted_results"]
        else:
            prior = selected_ref(case["prior_record"])
            if case["id"] == "SR_LEGACY_FOOD_CONTENT":
                assert prior["edition_month"] == "2018-04"
                assert (prior["candidate_a"],prior["candidate_e"]) == ("A14.01.01","E04.06.01.01")
                assert prior["actual_file_rows_verified"] is False
            if case["id"] == "RO_CRATE_EXECUTION_CONTEXT":
                assert prior["edition"] == "Workflow Run RO-Crate 0.6"
                assert prior["status"] == 200 and CHECKSUM.fullmatch(prior["sha256"])
        result = decide(case)
        assert result == case["expected"]
        checked[case["id"]] = result
    assert len(checked) == len(set(checked.values())) == 5
    return checked


def verify_shadow():
    outcomes = {}
    for case in REVIEW["shadow_cases"]:
        result = decide(case)
        assert case["id"] not in outcomes and result == case["expected"]
        outcomes[case["id"]] = result
    assert Counter(outcomes.values()) == {
        "normative_representation_context":1,"normative_governance_context":1,
        "bounded_implementation_evaluation":1,"evaluation_evidence_pending":2,
        "method_evaluation_candidate":1,"provenance_context_only":4,"domain_content":1,
        "identity_pending":1,"competition_pending":1,"purpose_pending":1,
    }
    return outcomes


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["no_tree_or_mapping_change"] is True
    preserved = check_hierarchy()
    sources = check_sources()
    cases = verify_public()
    shadow = verify_shadow()
    print(json.dumps({
        "baseline":BASE,"status":"partial_scope_reproduced","g2":"open",
        "target_nodes":[row["node"] for row in REVIEW["targets"]],
        "existing_mapping_conditions_preserved":preserved,"public_source_statuses":sources,
        "public_case_results":cases,"shadow_case_results":shadow,
        "scientific_data_or_logs_downloaded":0,"external_tests_run":0,
        "project_nodes_changed":False,"replay_http_requests":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
