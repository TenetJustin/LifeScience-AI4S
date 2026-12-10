#!/usr/bin/env python3
"""Reproduce the detached A01 boundary audit from frozen files and receipts."""

import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TREE = "02_taxonomy/m1/candidate_nodes.json"
PRIOR = "02_taxonomy/science_review/proposal_scope.json"
BASE = "a7c91780fdef17815ab50d9ad371e945faea3957"
DIGEST = re.compile(r"[0-9a-f]{64}")
SCOPE = json.loads((HERE / "scope_candidates.json").read_bytes())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_bytes())


@lru_cache(maxsize=None)
def committed(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=None)
def document(path):
    return json.loads(committed(path))


def at(item, path):
    assert path.startswith("/")
    for raw_token in path[1:].split("/"):
        key = raw_token.replace("~1", "/").replace("~0", "~")
        item = item[int(key)] if isinstance(item, list) else item[key]
    return item


def resolve(ref):
    return at(document(ref["path"]), ref["pointer"])


def disposition(identity_located, role):
    if not identity_located:
        return "identity_pending"
    if role == "documented_natural_relationship":
        return "local_discovery_candidate"
    if role in {"social_group_context", "population_aggregate", "taxonomy_hierarchy", "demographic_outcome"}:
        return "context_or_neighbor"
    if role in {"historical_carrier", "referenced_relationship_archive"}:
        return "provenance_only"
    if role == "multiple_primary_outcomes":
        return "competition_pending"
    return "role_pending"


def classify_identity(obj_type, evidence):
    if (obj_type, evidence) in {
        ("publication", "same_verified_publication"),
        ("archival_component", "same_verified_archive_release"),
    }:
        return "same_verified_object"
    if obj_type == "archival_component":
        if evidence == "referenced_by_publication":
            return "separate_role_identity_pending"
        if evidence == "verified_distinct_release":
            return "separate_releases_same_collection"
    return "identity_pending"


def check_field_fragment():
    assert set(SCOPE["fixed_input_sha256"]) == {TREE, PRIOR}
    for path, expected in SCOPE["fixed_input_sha256"].items():
        assert sha256(committed(path)).hexdigest() == expected
    tree = document(TREE)
    assert SCOPE["candidate_version"] == tree["version"]
    assert tree["g2"] == SCOPE["g2"] == "open" and SCOPE["apply_to_active_tree"] is False
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    assert len(SCOPE["proposals"]) == 1 and document(PRIOR)["status"] == "candidate_only"
    proposal = SCOPE["proposals"][0]
    original = resolve(proposal["current_node"])
    older = resolve(proposal["earlier_unadopted_proposal"])
    assert original == nodes["A01"] and proposal["node_id"] == older["node_id"] == "A01"
    assert original["parent_id"] == "A-ROOT"
    assert original["candidate_definition"] == original["candidate_exclusion"]
    assert older["source_comment"] == proposal["earlier_proposal_comment"]
    assert older["proposed"]["candidate_exclusion"] != original["candidate_exclusion"]
    for key in ("candidate_definition", "candidate_inclusion", "candidate_exclusion"):
        assert original[key] == older["previous"][key]
    fragment = proposal["eligible_for_field_review"]
    assert fragment.keys() == {"candidate_inclusion", "candidate_exclusion"}
    assert all(fragment[key].strip() and original[key] != fragment[key] for key in fragment)
    assert proposal["definition_policy"] == "retain_existing_definition_without_restatement"
    assert proposal["apply_policy"] == "additive_scope_fragment_no_full_field_replacement"
    assert set(original["child_ids"]) == {"A01.01", "A01.02", "A01.03", "A01.04"}
    assert all(nodes[child]["parent_id"] == "A01" for child in original["child_ids"])
    return len(original["child_ids"])


def check_authorities():
    endpoints = set()
    for link in SCOPE["authority_references"]:
        registered = resolve(link["audit"])
        origin = resolve(link["source"])
        assert registered["node_id"] == "A01"
        assert registered["relation"] == link["relation"] == "related"
        assert registered["source_label"] == link["concept_heading"]
        assert registered["source_version"] == link["source_version"]
        assert registered["source_locator"] == link["source_locator"]
        assert registered["authority_evidence_id"] == origin["id"]
        assert registered["m1_source_check"] == "source_fields_reproduced"
        assert registered["m1_scope_check"] == "candidate_related_pending_semantic_review"
        assert origin["http_status"] == 200 and origin["source_url"] == link["url"]
        assert DIGEST.fullmatch(origin["source_sha256"]) and origin["source_sha256"] == link["source_sha256"]
        assert link["reception"] == origin["retrieved_at"]
        assert registered["endpoint"] == link["endpoint"] and link["endpoint"] not in endpoints
        endpoints.add(link["endpoint"])
    assert endpoints == {"ANZSRC-FOR:31","ANZSRC-FOR:3105","GB-T-13745:180","NSFC:C06","OECD-FORD:1.6"}
    return len(endpoints)


def check_capture():
    positive = {key for key, row in RECEIPTS.items() if row["state"] == "located"}
    assert positive == {"NOAA-MATRILINE","PMC-ARTICLE","CROSSREF-ARTICLE","CENSUS-ACS-B11001"}
    for key in positive:
        record = RECEIPTS[key]
        assert record["http_status"] == 200 and record["retrieved_utc"] and record["response_bytes"] > 0
        assert record["url"] == record["effective_url"] and record["url"].startswith("https://")
        assert DIGEST.fullmatch(record["response_sha256"]) and all(record["metadata_checks"].values())
    absent = RECEIPTS["PNAS-ARTICLE"]
    assert absent["state"] == "source_unavailable" and absent["http_status"] == 403

    work = SCOPE["corroborated_public_work"]
    bibliographic = RECEIPTS["CROSSREF-ARTICLE"]["safe_fields"]
    assert work["doi"] == bibliographic["doi"] and work["year"] == bibliographic["published"][0][0]
    assert work["pmcid"] in RECEIPTS["PMC-ARTICLE"]["effective_url"]
    assert all(RECEIPTS[key]["metadata_checks"]["article_doi"] for key in work["identity_receipts"])
    assert work["identity_kind"] == "publication_only" and work["independence_claims"] == 1
    assert work["archive_release"] == "pending"
    return {key: receipt["http_status"] for key, receipt in RECEIPTS.items()}


def check_case_results(cases, counter):
    checks = {}
    for case in cases:
        key = case["id"]
        assert key not in checks
        result = disposition(case["identity_located"], case["role"])
        assert result == case["expected"]
        if "receipt_ids" in case:
            assert case["limit"] and set(case["receipt_ids"]) == case["anchors"].keys()
            for origin, anchors in case["anchors"].items():
                assert RECEIPTS[origin]["state"] == "located"
                for pointer, expected in anchors.items():
                    assert at(RECEIPTS[origin], pointer) == expected
        checks[key] = result
    assert Counter(checks.values()) == counter
    return checks


def main():
    assert SCOPE["baseline"] == BASE
    edges = check_field_fragment()
    authority = check_authorities()
    public_status = check_capture()
    public = check_case_results(SCOPE["public_cases"], {"context_or_neighbor":3,"identity_pending":1})
    shadow = check_case_results(SCOPE["shadow_cases"], {
        "local_discovery_candidate":2, "context_or_neighbor":4, "identity_pending":2,
        "provenance_only":2,"role_pending":1,"competition_pending":1,
    })
    identity = {}
    for case in SCOPE["identity_cases"]:
        result = classify_identity(case["object_kind"], case["evidence_type"])
        assert case["id"] not in identity and result == case["expected"]
        identity[case["id"]] = result
    assert Counter(identity.values()) == {
        "same_verified_object":2, "identity_pending":2, "separate_role_identity_pending":1,
        "separate_releases_same_collection":1,
    }

    print(json.dumps({
        "baseline": BASE, "status":"bounded_safe_scope_fragment_reproduced", "g2":"open",
        "candidate_node":"A01", "fragment_fields":["candidate_exclusion","candidate_inclusion"],
        "retained_definition_and_earlier_proposal":True, "direct_child_edges":edges,
        "standard_titles_kept_related":authority, "official_receipt_statuses":public_status,
        "distinct_confirmed_public_work_for_two_receipts":1, "independent_archive_release":"pending",
        "public_case_results":public, "shadow_case_results":shadow, "historical_identity_results":identity,
        "active_fields_changed":False, "data_payloads_used":0, "network_calls_during_replay":0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
