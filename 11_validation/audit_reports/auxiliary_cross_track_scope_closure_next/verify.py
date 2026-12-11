#!/usr/bin/env python3
"""Replay the role and cross-domain qualification audit without asset contents."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
BASE = "8a125893bb43afdc23e9fa00577d64372306365a"
M1 = "02_taxonomy/m1/"
HEX = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((WORK / "review.json").read_bytes())
RECEIPTS = json.loads((WORK / "source_receipts.json").read_bytes())


def committed(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT))


def at(record, locator):
    for raw in locator[1:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        record = record[int(key)] if isinstance(record,list) else record[key]
    return record


def resolve(path):
    file, pointer = path.split("#",1)
    return at(committed(file),pointer)


def adjudicate(sample, science_roots):
    # A source can establish a catalogue or publisher role without proving a distinct corpus.
    use = sample["role"]
    if use in {"bibliographic_index","controlled_vocabulary","journal_title"}:
        return "reference_role"
    if use == "thematic_synthesis":
        return "domain_scope"
    if use == "evaluation_asset":
        return "independent_evaluation"
    if use not in {"fact_graph","research_corpus","joint_synthesis"}:
        return "purpose_pending"
    if not sample.get("located"):
        return "identity_pending"
    roots = set(sample.get("roots",[]))
    if not sample.get("roots_are_verified") or not any(roots <= track_roots for track_roots in science_roots.values()):
        return "coverage_pending"
    if len(roots) < 2:
        return "domain_scope"
    need = sample.get("joint")
    if need is None:
        return "joint_purpose_pending"
    if not need:
        return "no_joint_scientific_use"
    split = sample.get("split")
    if split == "restored":
        return "components_separable"
    if split == "lost":
        return "local_aux_candidate"
    return "split_test_pending"


def verify_scope():
    tree = committed(M1 + "candidate_nodes.json")
    node_audit = committed(M1 + "node_audit.json")
    mapping = committed(M1 + "crosswalk.json")["mappings"]
    assert tree["version"] == REVIEW["candidate_version"] and tree["g2"] == REVIEW["g2"] == "open"
    roots = {"A":set(),"E":set()}
    index = {row["node_id"]:row for row in tree["nodes"]}
    for row in tree["nodes"]:
        track = row["scheme"]
        if row["parent_id"] == f"{track}-ROOT" and row["node_id"] != f"{track}00":
            roots[track].add(row["node_id"])
    assert [len(roots[track]) for track in ("A","E")] == [14,6]
    for target in REVIEW["targets"]:
        node = at(tree,target["current_pointer"])
        audit = at(node_audit,target["audit_pointer"])
        assert node == index[target["node"]] and audit["node_id"] == node["node_id"]
        assert node["parent_id"] == target["parent"] and len(node["child_ids"]) == 3
        assert all(index[child]["parent_id"] == node["node_id"] for child in node["child_ids"])
        assert node["scientific_containment_status"] == audit["prior_containment_status"] == "open_boundary_conflict"
        assert audit["scientific_review"].endswith("pending_independent_signoff")
        assert node["authority"] == [] and "inherited_sibling_scope_question" in audit["flags"]
    assert "有明确主问题" in index["E00.01"]["candidate_exclusion"]
    expected_pairs = set()
    for pair in REVIEW["inherited_conditional_pairs"]:
        assert pair["number"] == pair["index"] + 1
        row = mapping[pair["index"]]
        assert (row["a_node_id"],row["e_node_id"]) == (pair["a"],pair["e"])
        assert row["m1_disposition"] == "phase03_conditional_carried" and row["previous_status"] == "conditional"
        assert row["a_to_e"] == row["e_to_a"] == "equivalent"
        assert pair["role"] not in expected_pairs
        expected_pairs.add(pair["role"])
    assert expected_pairs == {"fact_graph","research_corpus","joint_synthesis"}
    old_fields = REVIEW["earlier_r01"]
    changes = committed(old_fields["path"])["changes"]
    targets = [changes[position] for position in old_fields["second_level_positions"]]
    assert Counter(item["id"] for item in targets) == {"A00.01":2,"E00.01":2}
    assert REVIEW["scope_axis"]["new_parent_or_mapping_changes"] is False
    return roots


def verify_receipts():
    confirmed = {key for key,row in RECEIPTS.items() if row["status"] == "role_located"}
    assert confirmed == {"NLM-CATALOG","MESH-HOME","PLOS-ABOUT","PLOS-ISSN","CROSSREF-CATALOGUE-SCOPE"}
    for source in confirmed:
        row = RECEIPTS[source]
        assert row["http_status"] == 200 and row["requested_url"] == row["effective_url"]
        assert row["retrieved_utc"] and row["response_bytes"] > 0 and HEX.fullmatch(row["response_sha256"])
        assert row["markers"] and all(row["markers"].values())
    assert RECEIPTS["PLOS-ISSN"]["journal_fields"]["ISSN"] == ["1932-6203"]
    assert RECEIPTS["PLOS-ISSN"]["journal_fields"]["title"].casefold() == "plos one"
    for key in REVIEW["known_no_access"]:
        assert RECEIPTS[key]["http_status"] == 403 and RECEIPTS[key]["status"] == "unavailable"
    return {key:row["http_status"] for key,row in RECEIPTS.items()}


def verify_public(science_roots):
    results = {}
    for case in REVIEW["public_cases"]:
        case_id = case["id"]
        assert case_id not in results and case["limit"] and case["public_identity"]
        if "source_ids" in case:
            assert case["source_ids"]
            assert all(RECEIPTS[key]["status"] == "role_located" for key in case["source_ids"])
        else:
            prior = resolve(case["prior_record"])
            if case_id == "NAP_DRI_ENERGY":
                assert prior["id"] == case_id and prior["version"]["doi"] == "10.17226/26818"
                assert prior["disposition"] == "specialized_scientific_center"
            elif case_id == "GEOLIFECLEF_SCORING":
                assert prior["m1_disposition"] == "targeted_source_confirmed"
                assert (prior["primary_a"],prior["primary_e"]) == ("A10.04.02","E06.03.01.02")
                assert "M1-GEO" in prior["additional_evidence_ids"]
                proof = committed("07_evidence/m1/source_observations.json")["sources"][2]
                assert proof["version"] == "GeoLifeCLEF 2024" and proof["id"] == "M1-GEO"
                assert proof["http_status"] == 200 and HEX.fullmatch(proof["sha256"])
            elif case_id == "IPBES_NEXUS_V5":
                assert prior["version"] == {"doi":"10.5281/zenodo.15673657","version":"v5","issued":"2025-06-16"}
                assert all(prior["track_scope"][track]["verified_qualifying_roots"] is None for track in ("A","E"))
                assert all(prior["track_scope"][track]["division_recovery_result"] is None for track in ("A","E"))
        current = adjudicate(case,science_roots)
        assert current == case["expected"]
        results[case_id] = current
    assert Counter(results.values()) == {"reference_role":4,"domain_scope":1,"independent_evaluation":1,"coverage_pending":1}
    return results


def verify_synthetic(science_roots):
    results = {}
    for case in REVIEW["shadow_fixtures"]:
        status = adjudicate(case,science_roots)
        assert case["id"] not in results and case["expected"] == status
        results[case["id"]] = status
    assert Counter(results.values()) == {
        "local_aux_candidate":2,"components_separable":1,"identity_pending":1,"joint_purpose_pending":1,
        "split_test_pending":1,"domain_scope":2,"independent_evaluation":1,"reference_role":2,
        "no_joint_scientific_use":1,"coverage_pending":3,"purpose_pending":1,
    }
    return results


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["apply_to_tree"] is False
    science_roots = verify_scope()
    http = verify_receipts()
    public = verify_public(science_roots)
    synthetic = verify_synthetic(science_roots)
    print(json.dumps({
        "baseline":BASE,"status":"partial_aux_role_adjudication_reproduced","g2":"open",
        "target_ids":[target["node"] for target in REVIEW["targets"]],
        "source_http_statuses":http,"public_cases":public,"real_auxiliary_qualifications_confirmed":0,
        "conditional_mapping_history_unchanged":[224,225,226],"synthetic_results":synthetic,
        "active_tree_or_mapping_modified":False,"data_payloads_opened":0,"network_during_replay":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
