#!/usr/bin/env python3
"""Verify the detached A10/E06 proposals with immutable local inputs."""

import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

LOCAL = Path(__file__).resolve().parent
ROOT = LOCAL.parents[2]
BASE = "a691ee78eeceeec18eac2111050a41e596e02d50"
TREE = "02_taxonomy/m1/candidate_nodes.json"
PRIOR = "02_taxonomy/science_review/proposal_scope.json"
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
TOPS = ("A10", "E06")
CHECKSUM = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((LOCAL / "scope_candidates.json").read_bytes())


@lru_cache(maxsize=None)
def git_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=None)
def fixed(path):
    return json.loads(git_bytes(path))


def get_pointer(record, pointer):
    assert pointer.startswith("/")
    for raw in pointer[1:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        record = record[int(key)] if isinstance(record, list) else record[key]
    return record


def locate(link):
    return get_pointer(fixed(link["path"]), link["pointer"])


def historical_origin(reference):
    row = locate(reference["receipt"])
    assert reference["id"] == row.get("id", reference["receipt"]["pointer"].split("/")[-1])
    assert reference["url"].startswith("https://")
    assert reference["url"] == (row.get("requested_url") or row.get("source_url") or row["url"])
    assert reference["retrieved_at"] == (row.get("retrieved_at") or row["retrieved_utc"])
    assert reference["http_status"] == row.get("http_status", row.get("status"))
    assert reference["sha256"] == (row.get("source_sha256") or row.get("sha256"))
    if reference["http_status"] == 200:
        assert CHECKSUM.fullmatch(reference["sha256"])
    else:
        assert reference["http_status"] == 401 and reference["sha256"] is None
        assert "Unauthorized" in row["error"]
    return row


def disposition(located, roles):
    if not located:
        return "identity_pending"
    policy = REVIEW["rule"]
    methods, science, support = (set(policy[name]) for name in (
        "methods_roles", "science_roles", "support_roles"
    ))
    assert not (methods & science or methods & support or science & support)
    roles = set(roles)
    if not roles or roles - methods - science - support:
        return "role_pending"
    if roles & methods and roles & science:
        return "competition_pending"
    if roles & methods:
        return "local_methods_support"
    if roles & science:
        return "domain_or_context"
    return "supporting_role"


def check_fields(nodes):
    assert set(REVIEW["preserved_files"]) == {TREE, PRIOR}
    for path, recorded in REVIEW["preserved_files"].items():
        assert sha256(git_bytes(path)).hexdigest() == recorded
    assert fixed(PRIOR)["status"] == "candidate_only"
    assert tuple(p["node_id"] for p in REVIEW["proposals"]) == TOPS
    result = {}
    for proposal in REVIEW["proposals"]:
        assert proposal["current_node"]["path"] == TREE
        assert proposal["earlier_unadopted_proposal"]["path"] == PRIOR
        node = locate(proposal["current_node"])
        prior = locate(proposal["earlier_unadopted_proposal"])
        node_id = proposal["node_id"]
        assert node == nodes[node_id] and prior["node_id"] == node_id
        assert node["candidate_exclusion"] == node["candidate_definition"]
        assert prior["proposed"]["candidate_exclusion"] != node["candidate_exclusion"]
        assert proposal["earlier_proposal_comment"] == prior["source_comment"]
        assert all(prior["previous"][k] == node[k] for k in FIELDS)
        draft = proposal["eligible_for_field_review"]
        assert set(draft) == FIELDS and all(value.strip() for value in draft.values())
        detached = {**node, **draft}
        assert set(k for k in node if node[k] != detached[k]) == FIELDS
        assert detached["candidate_exclusion"] != detached["candidate_definition"]
        assert all(nodes[c]["parent_id"] == node_id for c in node["child_ids"])
        assert node["parent_id"] == f"{node['scheme']}-ROOT"
        assert proposal["apply_policy"] == "detached_scientific_review_only"
        result[node_id] = {"reviewable_fields": sorted(draft),
                           "child_links_checked": len(node["child_ids"]),
                           "baseline_duplicate_verified": True,
                           "prior_proposal_retained": True}
    return result


def check_authority():
    seen = set()
    for item in REVIEW["authority_references"]:
        audit = locate(item["audit"])
        initial = (item["node_id"], item["endpoint"])
        assert initial not in seen and initial == (audit["node_id"], audit["endpoint"])
        assert item["relation"] == audit["relation"] == "related"
        assert item["locator"] == audit["source_locator"]
        assert item["source_version"] == audit["source_version"]
        assert audit["m1_source_check"] == "source_fields_reproduced"
        assert audit["m1_scope_check"] == "candidate_related_pending_semantic_review"
        assert historical_origin(item["source"])["id"] == audit["authority_evidence_id"]
        seen.add(initial)
    assert len(seen) == 8 and {node: sum(key == node for key, _ in seen) for node in TOPS} == {"A10": 4, "E06": 4}
    return len(seen)


def check_publications():
    captures = json.loads((LOCAL / "publication_source_receipts.json").read_bytes())
    checks = {
        "EDDY4R": {"release_in_title", "method_development", "evaluation_is_part_of_article", "citation_doi"},
        "TARGETS": {"pipeline_toolkit", "reproducibility_in_title", "citation_doi"},
    }
    assert captures.keys() == checks.keys()
    for key, record in captures.items():
        assert record["status"] == "publication_metadata_verified"
        assert record["article_markers"].keys() == checks[key]
        assert all(record["article_markers"].values())
        for branch in ("publisher", "deposit"):
            page = record[branch]
            assert page["requested_url"] == page["final_url"] and page["requested_url"].startswith("https://")
            assert page["http_status"] == 200 and page["response_bytes"] > 0 and page["retrieved_utc"]
            assert CHECKSUM.fullmatch(page["response_sha256"]) and page["locator"]
    initial = json.loads((LOCAL / "initial_publication_probe.json").read_bytes())
    assert initial["EDDY4R"]["status"] == "pending"
    assert initial["EDDY4R"]["article_markers"]["citation_doi"] is False
    assert initial["EDDY4R"]["publisher_receipt"]["http_status"] == 200
    return captures


def check_public_cases(captures, nodes):
    answers, source_statuses = {}, {}
    for case in REVIEW["public_cases"]:
        case_id = case["id"]
        assert case_id not in answers and case["public_identity"] and case["limit"]
        guard = case["guard"]
        if "publication" in guard:
            evidence = captures[guard["publication"]]
            assert not case["sources"]
        else:
            evidence = locate(guard["receipt"])
            assert case["sources"]
            for link in case["sources"]:
                historical_origin(link)
                source_statuses[link["id"]] = link["http_status"]
        for pointer, expected in guard["values"].items():
            assert get_pointer(evidence, pointer) == expected
        result = disposition(True, [case["primary_role"]])
        assert result == case["expected"]
        if "primary_a" in evidence:
            for node in (evidence["primary_a"], evidence["primary_e"]):
                assert node in nodes and node.split(".")[0] in TOPS
        if "paths" in evidence:
            assert all(path in nodes and path.split(".")[0] not in TOPS for path in evidence["paths"])
        answers[case_id] = result
    assert Counter(answers.values()) == {"local_methods_support":3, "supporting_role":2, "domain_or_context":2}
    assert Counter(source_statuses.values()) == {200:6, 401:1}
    return answers, source_statuses


def main():
    candidate = fixed(TREE)
    nodes = {node["node_id"]: node for node in candidate["nodes"]}
    assert REVIEW["baseline"] == BASE and REVIEW["candidate_version"] == candidate["version"]
    assert REVIEW["g2"] == candidate["g2"] == "open" and REVIEW["apply_to_active_tree"] is False
    top_results = check_fields(nodes)
    authority = check_authority()
    for item in REVIEW["provenance_scope"]:
        origin = historical_origin(item["source"])
        assert origin["edition"] == item["expected_edition"] and item["limit"] and origin["anchors"]
    answers, source_statuses = check_public_cases(check_publications(), nodes)
    shadow = {}
    for item in REVIEW["shadow_cases"]:
        result = disposition(item["scope_located"], item["roles"])
        assert result == item["expected"] and item["id"] not in shadow
        shadow[item["id"]] = result
    assert Counter(shadow.values()) == {"local_methods_support":4, "domain_or_context":2, "supporting_role":4,
                                        "competition_pending":2,"identity_pending":1,"role_pending":3}
    print(json.dumps({
        "baseline": BASE, "status": "bounded_detached_fields_reproduced", "g2": "open",
        "top_level_nodes": top_results, "authority_rows_kept_related": authority,
        "scientific_workflow_specifications_checked": len(REVIEW["provenance_scope"]),
        "new_publisher_and_doi_metadata_receipts": 4,
        "previous_public_case_receipt_statuses": source_statuses,
        "public_case_outcomes": answers, "shadow_outcomes": shadow,
        "data_payloads_used": 0, "network_requests_during_replay": 0, "fields_applied_to_tree": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
