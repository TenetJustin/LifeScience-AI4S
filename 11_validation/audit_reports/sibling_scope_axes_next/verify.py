#!/usr/bin/env python3
"""Replay the 14.05 food-sibling study against fixed local evidence."""

import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
BASE = "6e311a712dc98ae163c56b5e1f15ceda26a44e16"
TREE = "02_taxonomy/m1/candidate_nodes.json"
HASH = re.compile(r"[0-9a-f]{64}")
SCOPE = json.loads((AUDIT / "scope_axes.json").read_bytes())
CAPTURES = json.loads((AUDIT / "official_source_receipts.json").read_bytes())


@lru_cache(maxsize=None)
def fixed_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=None)
def fixed(path):
    return json.loads(fixed_bytes(path))


def value_at(record, path):
    assert path.startswith("/")
    for segment in path[1:].split("/"):
        key = segment.replace("~1", "/").replace("~0", "~")
        record = record[int(key)] if isinstance(record, list) else record[key]
    return record


def locate(reference):
    return value_at(fixed(reference["path"]), reference["pointer"])


def judge(located, outputs):
    if not located:
        return "identity_pending"
    if not outputs:
        return "purpose_pending"
    axis = SCOPE["review_axis"]
    if any(item["role"] == axis["pending_role"] for item in outputs):
        return "sibling_boundary_pending"
    checks = axis["role_checks"]
    if any(item["role"] not in checks for item in outputs):
        return "purpose_pending"
    if any(item["unit"] == "unknown" for item in outputs):
        return "unit_pending"
    if any(item["unit"] not in checks[item["role"]]["units"] for item in outputs):
        return "unit_role_conflict"
    decisions = {checks[item["role"]]["disposition"] for item in outputs}
    if len(decisions - {"reference_only"}) > 1:
        return "competition_pending"
    return next(iter(decisions - {"reference_only"}), "reference_only")


def check_groups():
    tree = fixed(TREE)
    assert SCOPE["status"] == "partial_bounded_candidate" and SCOPE["auto_apply"] is False
    assert tree["version"] == SCOPE["version"] and SCOPE["g2"] == tree["g2"] == "open"
    assert SCOPE["candidate_tree_sha256"] == sha256(fixed_bytes(TREE)).hexdigest()
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    checked = {}
    for group in SCOPE["groups"]:
        parent = locate(group["parent"])
        key = group["node_id"]
        assert parent == nodes[key] and len(parent["child_ids"]) == 3
        assert parent["child_ids"] == list(group["siblings"])
        for child_id, ref in group["siblings"].items():
            row = locate(ref)
            assert row == nodes[child_id] and row["parent_id"] == key
            assert row["classification_basis"] == group["shared_structure_label"]
        assert all(node_id in group["siblings"] for node_id in group["bounded_child_roles"].values())
        assert group["pending_scope"] in group["siblings"]
        assert group["pending_scope"] not in group["bounded_child_roles"].values()
        assert "营养属性" in nodes[group["pending_scope"]]["name_zh"]
        assert "营养组成" in nodes[group["bounded_child_roles"]["food_composition"]]["name_zh"]
        assert "理化" in nodes[group["bounded_child_roles"]["food_physical_property"]]["name_zh"]
        assert group["bounded_child_roles"]["food_physical_property"] == group["bounded_child_roles"]["food_sensory_profile"]
        checked[key] = {"children_checked": len(group["siblings"]), "same_structural_axis_label": True,
                        "pending_sibling": group["pending_scope"]}
    assert set(checked) == {"A14.01","E04.06.01"}
    assert {record["id"] for record in SCOPE["boundary_findings"]} == {"AX-01", "AX-02", "AX-03"}
    return checked


def check_current_evidence():
    located = {key for key, row in CAPTURES.items() if row["status"] == "located"}
    assert located == {"CDC-DR1TOT","USDA-WWEIA-TABLES","FDA-FOOD-CLAIMS"}
    for key in located:
        receipt = CAPTURES[key]
        assert receipt["http_status"] == 200
        requested, effective = urlsplit(receipt["url"]), urlsplit(receipt["effective_url"])
        assert requested.scheme == effective.scheme == "https" and requested.hostname == effective.hostname
        if key == "FDA-FOOD-CLAIMS":
            assert effective.path == "/food/nutrition-food-labeling-and-critical-foods/label-claims-conventional-foods-and-dietary-supplements"
        else:
            assert receipt["url"] == receipt["effective_url"]
        assert receipt["url"].startswith("https://") and receipt["retrieved_utc"] and receipt["response_bytes"] > 0
        assert receipt["anchors"] and all(receipt["anchors"].values())
        assert HASH.fullmatch(receipt["response_sha256"])
    unavailable = SCOPE["official_unavailable"]
    receipt = CAPTURES[unavailable["receipt"]]
    assert receipt["status"] == "blocked" and receipt["http_status"] == unavailable["status"] == 403
    assert "response_sha256" not in receipt
    return {key: row["http_status"] for key, row in CAPTURES.items()}


def check_public_cases(groups):
    outcomes = {}
    for case in SCOPE["public_cases"]:
        assert case["id"] not in outcomes and case["anchors"] and case["scope"]
        source = case["source"]
        if "current_receipt" in source:
            row = CAPTURES[source["current_receipt"]]
            assert row["status"] == "located"
        else:
            row = locate(source["prior_case"])
            for prior in source.get("prior_receipts", []):
                receipt = locate(prior)
                assert receipt["status"] == 200 and HASH.fullmatch(receipt["sha256"])
                assert receipt["locators_found"] and all(receipt["locators_found"].values())
        if "response_sha256" in row:
            assert HASH.fullmatch(row["response_sha256"]) and row["http_status"] == 200
        for pointer, expected in case["anchors"].items():
            assert value_at(row, pointer) == expected
        result = judge(case["scope_located"], case["primary_outputs"])
        assert result == case["expected"]
        if result == "composition_candidate":
            assert groups["A14.01"]["pending_sibling"] != row["candidate_a"] == "A14.01.01"
            assert groups["E04.06.01"]["pending_sibling"] != row["candidate_e"] == "E04.06.01.01"
        outcomes[case["id"]] = result
    assert Counter(outcomes.values()) == {"composition_candidate":1,"reference_only":3,"outside_sibling_group":2}
    return outcomes


def check_shadow():
    results = {}
    for case in SCOPE["shadow_cases"]:
        ident = case["id"]
        assert ident not in results
        decision = judge(case["scope_located"], case["primary_outputs"])
        assert decision == case["expected"]
        assert judge(case["scope_located"], list(reversed(case["primary_outputs"]))) == decision
        results[ident] = decision
    assert Counter(results.values()) == {
        "composition_candidate":2,"quality_candidate":3,"unit_role_conflict":2,
        "outside_sibling_group":2,"reference_only":1,"sibling_boundary_pending":2,
        "competition_pending":2,"identity_pending":1,"unit_pending":1,"purpose_pending":1,
    }
    return results


def main():
    assert SCOPE["baseline"] == BASE and SCOPE["task"] == "14.05"
    groups = check_groups()
    access = check_current_evidence()
    public = check_public_cases(groups)
    shadow = check_shadow()
    print(json.dumps({
        "baseline": BASE, "task":"14.05", "status":"partial_checks_reproduced",
        "g2":"open", "groups":groups, "new_source_statuses":access,
        "public_cases":public, "synthetic_cases":shadow, "checked_output_order_invariance":True,
        "public_quality_observation_instances_approved":0, "sibling_03_boundary_resolved":False,
        "tree_or_mapping_applied":False, "data_payloads_accessed":0, "network_calls_during_replay":0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
