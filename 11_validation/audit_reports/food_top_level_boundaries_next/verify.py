#!/usr/bin/env python3
"""Recheck the A14 boundary proposal without substituting a same-level E node."""

import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

AUDIT_DIR = Path(__file__).resolve().parent
ROOT = AUDIT_DIR.parents[2]
BASE = "e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4"
TREE = "02_taxonomy/m1/candidate_nodes.json"
PRIOR = "02_taxonomy/science_review/proposal_scope.json"
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
HEX = re.compile(r"[0-9a-f]{64}")
SCOPE = json.loads((AUDIT_DIR / "scope_candidates.json").read_bytes())


@lru_cache(maxsize=None)
def blob(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=None)
def document(path):
    return json.loads(blob(path))


def select(value, path):
    assert path.startswith("/")
    for segment in path[1:].split("/"):
        key = segment.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def fixed(ref):
    return select(document(ref["path"]), ref["pointer"])


def check_historical_source(spec):
    row = fixed(spec["receipt"])
    assert spec["id"] == row.get("id", spec["receipt"]["pointer"].split("/")[-1])
    assert spec["retrieved_at"] == (row.get("retrieved_at") or row["retrieved_utc"])
    assert spec["url"].startswith("https://")
    assert spec["url"] == (row.get("requested_url") or row.get("source_url") or row["url"])
    assert spec["http_status"] == row.get("http_status", row.get("status_code", row.get("status"))) == 200
    assert spec["sha256"] == (row.get("source_sha256") or row.get("sha256"))
    assert HEX.fullmatch(spec["sha256"])
    return row


def classify(located, roles):
    if not located:
        return "identity_pending"
    rules = SCOPE["rule"]
    food = set(rules["food_roles"])
    references = set(rules["reference_roles"])
    adjacent = set(rules["neighbor_roles"])
    assert not (food & references or food & adjacent or references & adjacent)
    roles = set(roles)
    if not roles or roles - food - references - adjacent:
        return "role_pending"
    if roles & food and roles & adjacent:
        return "competition_pending"
    if roles & food:
        return "local_food_support"
    if roles & adjacent:
        return "domain_or_context"
    return "reference_role"


def compare_clues(case):
    if case["item_identity"] != "exact_item":
        return "identity_pending"
    if case["quantity_kind"] != "same_nutrient":
        return "quantity_role_incompatible"
    if case["basis"] != "same_edible_mass" and not case["conversion_evidence"]:
        return "basis_pending"
    return "context_comparable"


def check_taxonomy(nodes):
    assert set(SCOPE["fixed_inputs"]) == {TREE, PRIOR}
    for path, expected in SCOPE["fixed_inputs"].items():
        assert sha256(blob(path)).hexdigest() == expected
    assert document(PRIOR)["status"] == "candidate_only"
    assert len(SCOPE["proposals"]) == 1
    proposal = SCOPE["proposals"][0]
    original = fixed(proposal["current_node"])
    earlier = fixed(proposal["earlier_unadopted_proposal"])
    assert original["candidate_definition"] == original["candidate_exclusion"]
    assert original == nodes["A14"] and proposal["node_id"] == earlier["node_id"] == "A14"
    assert original["parent_id"] == "A-ROOT"
    assert earlier["source_comment"] == proposal["earlier_proposal_comment"]
    assert all(earlier["previous"][field] == original[field] for field in FIELDS)
    assert earlier["proposed"]["candidate_exclusion"] != original["candidate_exclusion"]
    draft = proposal["eligible_for_field_review"]
    assert draft.keys() == FIELDS and all(value.strip() for value in draft.values())
    test = original | draft
    assert {field for field in original if original[field] != test[field]} == FIELDS
    assert test["candidate_definition"] != test["candidate_exclusion"]
    assert proposal["apply_policy"] == "detached_scientific_review_only"

    see_also = SCOPE["read_only_see_also"]
    second = fixed(see_also["node"])
    parent = fixed(see_also["parent"])
    assert second == nodes["E04.06"] and parent == nodes["E04"]
    assert parent["parent_id"] == "E-ROOT" and second["parent_id"] == "E04"
    assert second["node_id"] in parent["child_ids"]
    assert see_also["retained_relation"] == "related" and see_also["formal_mapping_changed"] is False
    crosswalk = fixed(see_also["historical_leaf_crosswalk"])
    assert crosswalk["a_node_id"] == "A14.01.01" and crosswalk["e_node_id"] == "E04.06.01.01"
    assert crosswalk["m1_disposition"] == see_also["historical_leaf_disposition"] == "phase03_conditional_carried"
    assert crosswalk["previous_status"] == see_also["historical_leaf_previous_status"] == "conditional_shared_scope"
    assert all(crosswalk[key] == "equivalent" for key in ("a_to_e", "e_to_a"))
    assert all(nodes[child]["parent_id"] == record["node_id"]
               for record in (original, second) for child in record["child_ids"])
    return {original["node_id"]:len(original["child_ids"]), second["node_id"]:len(second["child_ids"])}


def check_authorities():
    pairs = set()
    for edge in SCOPE["authority"]:
        registered = fixed(edge["audit"])
        pair = (edge["node_id"], edge["endpoint"])
        assert pair not in pairs and pair == (registered["node_id"], registered["endpoint"])
        assert edge["relation"] == registered["relation"] == "related"
        assert edge["version"] == registered["source_version"] and edge["locator"] == registered["source_locator"]
        assert registered["m1_source_check"] == "source_fields_reproduced"
        assert registered["m1_scope_check"] == "candidate_related_pending_semantic_review"
        assert check_historical_source(edge["source"])["id"] == registered["authority_evidence_id"]
        pairs.add(pair)
    assert Counter(node for node, _ in pairs) == {"A14":4, "E04.06":3}
    return len(pairs)


def check_new_sources():
    captures = json.loads((AUDIT_DIR / "official_source_receipts.json").read_bytes())
    required = {
        "AMS-APPLE": {"grade_listing","class_label"},
        "FDA-LABEL": {"label_purpose","serving_basis","declared_daily_value"},
        "EFSA-LIVE": {"scheme","identity_function"},
        "EFSA-DOI": {"registered_doi","classification_and_version"},
    }
    for key, survey in required.items():
        capture = captures[key]
        assert capture["status"] == "metadata_verified" and capture["http_status"] == 200
        assert capture["requested_url"] == capture["effective_url"] and capture["requested_url"].startswith("https://")
        assert capture["response_bytes"] > 0 and capture["retrieved_utc"]
        assert HEX.fullmatch(capture["sha256"]) and capture["markers"].keys() == survey
        assert all(capture["markers"].values())
    split = SCOPE["known_references"]
    revision = captures[split["foodeX2_deposit"]]["fields"]
    assert revision["published"] == [[2015, 5]]
    assert revision["doi"] == "10.2903/sp.efsa.2015.en-804"
    assert "revision 2" in revision["title"][0]
    assert captures[split["blocked_direct"]]["http_status"] == 403
    assert captures[split["initial_apple_slug"]]["http_status"] == 404
    assert captures[split["usable_apple_reference"]]["http_status"] == 200
    return captures


def check_cases(captures, nodes):
    results, sources = {}, set()
    for case in SCOPE["public_cases"]:
        assert case["id"] not in results and case["unit"] and case["limit"]
        anchor = case["anchor"]
        evidence = fixed(anchor["historical_case"]) if "historical_case" in anchor else captures[anchor["new_source"]]
        assert anchor["values"]
        for pointer, expected in anchor["values"].items():
            assert select(evidence, pointer) == expected
        for origin in case["historical_sources"]:
            record = check_historical_source(origin)
            sources.add(origin["id"])
            if "locators_found" in record:
                assert all(record["locators_found"].values())
        result = classify(True, [case["role"]])
        assert result == case["expected"]
        if result == "local_food_support":
            assert evidence["candidate_a"].startswith("A14.") and evidence["candidate_e"].startswith("E04.06.")
            assert all(evidence[key] in nodes for key in ("candidate_a", "candidate_e"))
        if result == "domain_or_context":
            paths = evidence.get("candidate_paths", evidence.get("nodes"))
            assert all(path in nodes and not path.startswith(("A14.","E04.06.")) for path in paths)
        results[case["id"]] = result
    assert Counter(results.values()) == {"local_food_support":1,"reference_role":3,"domain_or_context":2}
    assert len(sources) == 7
    return results, len(sources)


def shadow_results(key, operation, counts):
    results = {}
    for record in SCOPE[key]:
        finding = operation(record)
        assert record["id"] not in results and finding == record["expected"]
        results[record["id"]] = finding
    assert Counter(results.values()) == counts
    return results


def main():
    existing = document(TREE)
    assert SCOPE["baseline"] == BASE and SCOPE["candidate_version"] == existing["version"]
    assert SCOPE["g2"] == existing["g2"] == "open" and SCOPE["apply_to_active_tree"] is False
    nodes = {node["node_id"]: node for node in existing["nodes"]}
    taxonomy = check_taxonomy(nodes)
    authority = check_authorities()
    captures = check_new_sources()
    public_cases, past_sources = check_cases(captures, nodes)
    shadows = shadow_results("shadow_cases", lambda case: classify(case["scope_located"], case["roles"]),
                             {"local_food_support":3,"reference_role":3,"domain_or_context":3,
                              "competition_pending":2,"identity_pending":1,"role_pending":2})
    comparisons = shadow_results("comparability_cases", compare_clues,
                                  {"context_comparable":2,"identity_pending":1,"basis_pending":1,
                                   "quantity_role_incompatible":1})
    print(json.dumps({
        "baseline": BASE, "status": "detached_food_boundaries_reproduced", "g2": "open",
        "candidate_field_nodes": {"A14": sorted(FIELDS)}, "see_also_read_only": ["E04", "E04.06"],
        "child_edges_checked": taxonomy, "authority_references_kept_related": authority,
        "public_capture_statuses": {key: source["http_status"] for key, source in captures.items()},
        "previous_case_source_receipts": past_sources, "public_case_results": public_cases,
        "shadow_results": shadows, "comparability_context_results": comparisons,
        "scientific_payloads_used": 0, "network_calls_during_replay": 0, "changes_applied_to_tree": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
