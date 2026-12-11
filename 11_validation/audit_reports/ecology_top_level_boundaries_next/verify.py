#!/usr/bin/env python3
"""Replay the detached A06/E02 field audit against fixed local evidence receipts."""

import hashlib
import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
REPOSITORY = DIRECTORY.parents[2]
BASELINE = "07cb124ce765d277cece1598f916a35cef514774"
TREE = "02_taxonomy/m1/candidate_nodes.json"
PRIOR = "02_taxonomy/science_review/proposal_scope.json"
SCOPE = json.loads((DIRECTORY / "scope_candidates.json").read_bytes())
NODES = ("A06", "E02")
FIELDS = {"candidate_inclusion", "candidate_exclusion"}
SHA256 = re.compile(r"[0-9a-f]{64}")


@lru_cache(maxsize=None)
def original_bytes(path):
    """Load from the fixed commit even if other work advances the shared tree."""
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


@lru_cache(maxsize=None)
def original(path):
    return json.loads(original_bytes(path))


def pointer(value, location):
    assert location.startswith("/")
    for token in location[1:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def read_reference(reference):
    return pointer(original(reference["path"]), reference["pointer"])


def verify_source(reference):
    record = read_reference(reference["receipt"])
    assert record["id"] == reference["source_id"]
    assert record["http_status"] == 200
    assert (record.get("requested_url") or record.get("source_url") or record["url"]) == reference["official_url"]
    assert (record.get("retrieved_utc") or record.get("retrieved_at")) == reference["previous_retrieval"]
    assert reference["official_url"].startswith("https://") and reference["previous_retrieval"]
    checksum = record.get("source_sha256") or record["sha256"]
    assert SHA256.fullmatch(checksum) and checksum == reference["source_sha256"]
    assert record.get("locator") or record.get("version_basis")
    for field, expected in reference.get("identity_anchors", {}).items():
        assert pointer(record, field) == expected
    return record


def local_disposition(located, roles):
    """Evaluate single-group support, retaining uncertainty and competition."""
    if not located:
        return "identity_pending"
    ecology = set(SCOPE["rules"]["ecological_primary_roles"])
    neighbors = set(SCOPE["rules"]["other_primary_roles"])
    assert not ecology & neighbors
    if not roles or set(roles) - ecology - neighbors:
        return "role_pending"
    if not ecology.intersection(roles):
        return "neighbor_or_context"
    if neighbors.intersection(roles):
        return "competition_pending"
    return "local_ecological_support"


def verify_fields(nodes):
    assert hashlib.sha256(original_bytes(TREE)).hexdigest() == SCOPE["current_tree_sha256"]
    assert hashlib.sha256(original_bytes(PRIOR)).hexdigest() == SCOPE["prior_unadopted_proposal_sha256"]
    assert original(PRIOR)["status"] == "candidate_only"
    assert tuple(entry["node_id"] for entry in SCOPE["proposals"]) == NODES
    checked = {}
    for proposal in SCOPE["proposals"]:
        node_id = proposal["node_id"]
        assert proposal["current_node"]["path"] == TREE
        assert proposal["prior_unadopted_proposal"]["path"] == PRIOR
        node = read_reference(proposal["current_node"])
        earlier = read_reference(proposal["prior_unadopted_proposal"])
        assert node == nodes[node_id] and node["node_id"] == earlier["node_id"] == node_id
        assert earlier["source_comment"] == proposal["prior_proposal_source_comment"]
        assert all(node[field] == earlier["previous"][field] for field in FIELDS | {"candidate_definition"})
        assert node["candidate_definition"] == node["candidate_exclusion"]
        assert node["candidate_exclusion"] != earlier["proposed"]["candidate_exclusion"]
        assert node["classification_basis"] == proposal["current_classification_basis"]
        assert node["parent_id"] == f"{node['scheme']}-ROOT"
        assert all(nodes[child]["parent_id"] == node_id for child in node["child_ids"])

        draft = proposal["eligible_for_field_review"]
        assert draft.keys() == FIELDS and all(isinstance(value, str) and value.strip() for value in draft.values())
        shadow = {**node, **draft}
        assert set(field for field in node if node[field] != shadow[field]) == FIELDS
        assert shadow["candidate_definition"] != shadow["candidate_exclusion"]
        assert proposal["apply_policy"] == "separate_candidate_for_science_review_preserve_existing_proposal"
        checked[node_id] = {
            "original_definition_repeated_as_exclusion": True,
            "prior_unadopted_fields_preserved": True,
            "shadow_fields_checked": sorted(draft),
            "child_links_checked": len(node["child_ids"]),
        }
    return checked


def verify_authority():
    endpoints = {
        "GB-T-13745:18044", "NSFC:C03", "ANZSRC-FOR:3103",
        "ANZSRC-FOR:3104", "OECD-FORD:1.6",
    }
    checked = set()
    for reference in SCOPE["authority_references"]:
        audit = read_reference(reference["classification_audit"])
        pair = (reference["node_id"], reference["endpoint"])
        assert pair not in checked and pair == (audit["node_id"], audit["endpoint"])
        checked.add(pair)
        assert audit["relation"] == reference["relation"] == "related"
        assert audit["m1_source_check"] == "source_fields_reproduced"
        assert audit["m1_scope_check"] == "candidate_related_pending_semantic_review"
        assert audit["source_version"] == reference["source_version"]
        assert audit["source_locator"] == reference["source_locator"]
        assert verify_source(reference["source"])["id"] == audit["authority_evidence_id"]
    assert checked == {(node, endpoint) for node in NODES for endpoint in endpoints}
    return len(checked)


def verify_cases(nodes):
    checked = {}
    visits = set()
    identity_scopes = Counter()
    for case in SCOPE["metadata_cases"]:
        reference = read_reference(case["prior_case"])
        inherited_fields = reference.get("m1", reference)
        case_id = case["case_id"]
        assert case_id not in checked and case_id == (reference.get("id") or reference["case_id"])
        assert pointer(reference, case["role_pointer"]) == case["recorded_role"]
        assert case["identity_anchors"]
        for field, expected in case["identity_anchors"].items():
            assert pointer(reference, field) == expected
        path_fields = ("paths", "primary_paths", "nodes", "candidate_paths")
        actual = next((inherited_fields[key] for key in path_fields if key in inherited_fields), None)
        if actual is None:
            actual = [inherited_fields["primary_a"], inherited_fields["primary_e"]]
        assert actual == case["prior_candidate_paths"] and all(item in nodes for item in actual)
        original_ids = inherited_fields.get("source_ids", inherited_fields.get("additional_evidence_ids"))
        assert case["sources"] and case["limits"] and case["public_identity"]
        for source in case["sources"]:
            verify_source(source)
            assert source["source_id"] in original_ids
            visits.add(source["source_id"])

        disposition = local_disposition(True, [case["normalized_role"]])
        competing = case.get("prior_competing_descendant_paths", [])
        assert competing == inherited_fields.get("competition", [])
        assert all(item in nodes for item in competing)
        top_paths = {item.split(".")[0] for item in actual + competing}
        if disposition == "local_ecological_support":
            assert top_paths == set(NODES)
        else:
            assert disposition == "neighbor_or_context" and not top_paths.intersection(NODES)
        checked[case_id] = {"scope": case["identity_scope"], "result": disposition}
        identity_scopes[case["identity_scope"]] += 1

        if case["case_id"] == "USGS_STREAM_METABOLISM_2007_2017":
            assert reference["version"] is None
            assert reference["evidence_role"] == "modeled_biological_ecosystem_process"
        if case["case_id"] == "S17-FAO-ROUNDWOOD-PRODUCTION":
            assert case["identity_scope"] == "public_component_only"
        if case["case_id"] == "NHS_HES_INPATIENT_ACTIVITY_2023_24":
            assert reference["output_unit"] == "episodes_not_unique_patients"
    assert len(checked) == 10
    assert Counter(item["result"] for item in checked.values()) == {
        "local_ecological_support": 5, "neighbor_or_context": 5,
    }
    assert identity_scopes["public_release_without_version_string"] == 2
    return checked, len(visits)


def verify_shadow():
    results = {}
    for fixture in SCOPE["shadow_fixtures"]:
        result = local_disposition(fixture["scope_located"], fixture["primary_roles"])
        assert fixture["id"] not in results and result == fixture["expected"]
        results[fixture["id"]] = result
    assert len(results) == 14
    assert Counter(results.values()) == {
        "local_ecological_support": 4, "neighbor_or_context": 4,
        "competition_pending": 2, "identity_pending": 1, "role_pending": 3,
    }
    return results


def main():
    current = original(TREE)
    assert SCOPE["baseline"] == BASELINE
    assert SCOPE["candidate_version"] == current["version"] and SCOPE["g2"] == current["g2"] == "open"
    assert SCOPE["auto_apply"] is False and SCOPE["real_asset_payloads_fetched"] is False
    nodes = {row["node_id"]: row for row in current["nodes"]}
    checked_fields = verify_fields(nodes)
    authority_refs = verify_authority()
    checked_cases, evidence_count = verify_cases(nodes)
    shadow = verify_shadow()
    result = {
        "baseline": BASELINE,
        "status": "bounded_detached_fields_reproduced",
        "g2": current["g2"],
        "top_level_nodes": checked_fields,
        "authority_rows_kept_related": authority_refs,
        "public_metadata_case_outcomes": checked_cases,
        "previous_public_source_receipts_checked": evidence_count,
        "shadow_results": shadow,
        "formal_fields_applied": False,
        "network_requests": 0,
        "payloads_read": 0,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
