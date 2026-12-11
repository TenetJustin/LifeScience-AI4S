#!/usr/bin/env python3
"""Reproduce scoped 14.02 findings against frozen Phase 01 and M1 records."""

import argparse
import gzip
import json
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "9d5ff69bb835a343acfa7d506a5ed16bd2fafc14"
NORM = "01_research/classification_standards/normalized/"
PREFIX = "ANZSRC-FOR:"
REGISTRY = "07_evidence/evidence_registry.json"
TREE = "02_taxonomy/m1/candidate_nodes.json"
AUDIT = "02_taxonomy/m1/authority_audit.json"
REVIEW = json.loads((HERE / "review.json").read_bytes())
RECEIPT = json.loads((HERE / "authority_receipt.json").read_bytes())


def git_file(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def check_source(use_live):
    registry_rows = json.loads(git_file(REGISTRY))["evidence"]
    index = int(REVIEW["authority_registry_pointer"].split("/")[-1])
    archived = registry_rows[index]
    assert archived["id"] == RECEIPT["authority_id"] == "ANZSRC-FOR-XLSX"
    assert archived["version"] == RECEIPT["version"] == REVIEW["official_version"]
    source = RECEIPT["source"]
    assert source["http_status"] == archived["http_status"] == 200
    assert source["response_sha256"] == archived["source_sha256"]
    assert source["bytes"] == archived["source_bytes"] and source["retrieved_utc"]
    assert source["requested_url"] == source["effective_url"] == archived["source_url"]
    cells = RECEIPT["selected_cells"]
    assert cells["Contents!A2"].endswith("Classification, 2020")
    assert cells["Contents!A4"] == "Released at 11.30am (Canberra time) 24 October 2025"
    if use_live:
        from capture_authority import get_workbook, selected_cells

        body, replay_source = get_workbook()
        assert replay_source["http_status"] == 200 and replay_source["effective_url"] == source["effective_url"]
        assert sha256(body).hexdigest() == source["response_sha256"]
        extracted = selected_cells(body)
        assert all(value == RECEIPT[key] for key, value in extracted.items())
    return source["response_sha256"]


def check_exclusions():
    exclusions = RECEIPT["selected_exclusions"]
    food = exclusions["Table 4!E16"]["reviewed_clauses"]
    agriculture = exclusions["Table 4!E12"]["reviewed_clauses"]
    assert food == ["b) Human nutrition is included in Group 3210 Nutrition and dietetics."]
    assert len(agriculture) == 3
    for line, endpoint in zip(agriculture, ("4104", "4106", "3099")):
        assert f"Group {endpoint}" in line
    return len(food) + len(agriculture)


def check_entries():
    normalized = gzip.decompress(git_file(NORM + "nodes.jsonl.gz")).splitlines()
    edges = gzip.decompress(git_file(NORM + "edges.jsonl.gz")).splitlines()
    topic_tree = json.loads(git_file(TREE))
    assert topic_tree["version"] == REVIEW["taxonomy_version"] and topic_tree["g2"] == REVIEW["g2"] == "open"
    nodes = {item["node_id"]: item for item in topic_tree["nodes"]}
    audit = json.loads(git_file(AUDIT))["mappings"]
    audited_endpoints = {row["endpoint"] for row in audit}
    node_authority = {reference["endpoint"] for node in nodes.values() for reference in node.get("authority", [])}
    names = [
        name.casefold()
        for item in nodes.values()
        for name in [item.get("name_zh"), item.get("name_en"), *item.get("aliases", [])]
        if isinstance(name, str)
    ]
    cells = RECEIPT["selected_cells"]
    result = {}
    for row in REVIEW["entries"]:
        code = row["code"]
        key = PREFIX + code
        group = PREFIX + row["group"]
        assert key not in audited_endpoints and key not in node_authority
        assert key not in result
        source_code = row["source_cells"]["code"]
        source_label = row["source_cells"]["label"]
        assert str(cells[source_code]) == code
        assert cells[source_label].strip() == row["label"]
        location_number = int(source_code.split("!C")[-1])
        node = json.loads(normalized[row["phase01_node_line"] - 1])
        edge = json.loads(edges[row["phase01_edge_line"] - 1])
        assert node["id"] == edge["child_id"] == key
        assert node["source_code"] == code and node["label"] == row["label"]
        assert node["locator"] == edge["locator"] == f"Table 3 row {location_number} / {code}"
        assert edge["parent_id"] == group and edge["relation"] == "is_child_of"
        assert node.get("definition") is None and node["version"] == REVIEW["official_version"]
        group_row = json.loads(normalized[13 if row["group"] == "3002" else 57])
        assert group_row["id"] == group and group_row["definition"] == cells[row["source_cells"]["group_definition"]]
        assert row["source_cells"]["group_exclusions"] in RECEIPT["selected_exclusions"]

        for track, field in (("A", "a_scoped_neighbors"), ("E", "e_scoped_neighbors")):
            assert row[field] and all(nodes[key]["scheme"] == track for key in row[field])
        for reference in row.get("existing_neighbor_authorities", []):
            assert any(
                reference["endpoint"] == item["endpoint"] and item["scope"] == "family_context"
                for item in nodes[reference["node_id"]]["authority"]
            )
        for fragment in row.get("specialty_name_fragments", []):
            assert all(fragment.casefold() not in label for label in names)
        for location in row.get("companion_cells", []):
            assert location in cells
        result[key] = {"field_definition": "not_available_in_reviewed_tables",
                       "project_exact_authority_link": "missing",
                       "specialty_names_checked": bool(row.get("specialty_name_fragments")),
                       "coverage": row["coverage_finding"]}
    assert set(result) == {"ANZSRC-FOR:300601","ANZSRC-FOR:300606","ANZSRC-FOR:300207"}
    assert cells["Table 3!C70"] == 300602 and cells["Table 3!D70"].strip() == "Food chemistry and food sensory science"
    assert len({record["coverage"] for record in result.values()}) == 3
    return result


def check_role_examples():
    rules = {
        "300601": {
            "beverage_composition": "bounded_broad_topic", "beverage_sensory": "bounded_broad_topic",
            "population_nutrition": "neighbor",
        },
        "300606": {
            "food_chain_scope_unspecified": "scope_pending", "packaging_only": "neighbor",
            "primary_production_only": "neighbor",
        },
        "300207": {
            "farm_system_outcome": "bounded_broad_topic", "generic_model_performance": "neighbor",
            "agricultural_water_management": "excluded_at_source_group",
        },
    }
    results = {}
    for example in REVIEW["role_examples"]:
        key = example["id"]
        status = rules[example["entry"]][example["primary_output"]]
        assert key not in results and status == example["expected"]
        results[key] = status
    assert Counter(results.values()) == {
        "bounded_broad_topic": 3, "scope_pending": 1, "neighbor": 4, "excluded_at_source_group": 1,
    }
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-original", action="store_true", help="Refetch and recheck the pinned official workbook.")
    args = parser.parse_args()
    assert REVIEW["baseline"] == BASE and REVIEW["task"] == "14.02"
    official_digest = check_source(args.live_original)
    exclusions = check_exclusions()
    entries = check_entries()
    roles = check_role_examples()
    print(json.dumps({
        "baseline": BASE, "task":"14.02", "status":"partial_coverage_reproduced", "g2": REVIEW["g2"],
        "official_source_sha256": official_digest, "official_source_http_status": RECEIPT["source"]["http_status"],
        "live_original_replay": args.live_original, "source_clauses_checked": exclusions,
        "coverage_results": entries, "synthetic_examples": roles, "scientific_dataset_payloads_opened":0,
        "changes_applied_to_tree_or_crosswalk":False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
