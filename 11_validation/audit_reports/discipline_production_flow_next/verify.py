#!/usr/bin/env python3
"""Reproduce the public food-supply versus household-purchase scope contrast."""

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "db7de5532c463cc47d5a8c5e5722845a694636cd"
HEX = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((HERE / "review.json").read_bytes())
SOURCES = json.loads((HERE / "source_receipts.json").read_bytes())


def frozen(path):
    return json.loads(subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT))


def decision(record):
    if not record["located"]:
        return "identity_pending"
    return {
        "national_supply_value_ratio":"national_accounting_scope",
        "estimated_per_capita_availability":"national_accounting_scope",
        "household_purchase_quantities":"purchase_statistic_scope",
        "household_purchase_expenditure":"purchase_statistic_scope",
        "actual_agricultural_production":"agricultural_result_neighbor",
        "sample_food_composition":"food_composition_neighbor",
        "reference_to_household_survey":"context_only",
        "combined_primary_outputs_without_stable_parts":"competition_pending",
        "assumed_consumption_from_purchases":"unsupported_consumption_inference",
    }.get(record["role"],"purpose_pending")


def check_project_scope():
    data = frozen("02_taxonomy/m1/candidate_nodes.json")
    assert data["version"] == REVIEW["candidate_version"] and data["g2"] == REVIEW["g2"] == "open"
    nodes = {row["node_id"]:row for row in data["nodes"]}
    for info in REVIEW["fixed_candidate_neighbors"]:
        row = data["nodes"][info["index"]]
        assert row["node_id"] == info["node"] and row["parent_id"] == info["parent"]
        assert row["node_id"] in nodes[row["parent_id"]]["child_ids"]
        if info["basis"] == "agricultural_production_neighborhood":
            assert "生产" in row["candidate_definition"]
        elif info["basis"] == "food_composition_neighborhood":
            assert "成分" in row["candidate_definition"] and ("样品" in row["candidate_definition"] or
                   "样本" in row["candidate_definition"])
        else:
            raise AssertionError(info["basis"])
    labels = [label.casefold() for row in data["nodes"]
              for label in (row["name_zh"],row["name_en"],*row.get("aliases",[])) if isinstance(label,str)]
    phrases = REVIEW["exact_name_search_fragments"]
    assert all(phrase.casefold() not in label for phrase in phrases for label in labels)
    return len(phrases)


def check_release_sources():
    available = {key for key, source in SOURCES.items() if source["status"] == "scoped_source_located"}
    assert available == {"DEFRA-UKFSR-2024-THEME-2","DEFRA-FAMILY-FOOD-FYE-2023"}
    alternative = SOURCES["FAMILY-FOOD-INITIAL-SLUG"]
    assert alternative["http_status"] == 404 and alternative["status"] == "unavailable"
    outcomes = {}
    for release in REVIEW["primary_releases"]:
        key = release["id"]
        source = SOURCES[release["source"]]
        assert key not in outcomes
        assert source["http_status"] == 200 and source["url"] == source["effective_url"]
        assert source["url"].startswith("https://www.gov.uk/") and source["retrieved_utc"]
        assert source["response_bytes"] > 0 and HEX.fullmatch(source["response_sha256"])
        assert release["locator"] and release["publication"] and release["unit"] and release["limit"]
        meta = source["public_metadata"]
        assert meta["govuk:first-published-at"][:10] == release["first_publication_date"]
        assert meta["govuk:primary-publishing-organisation"] == "Department for Environment, Food & Rural Affairs"
        assert set(release["anchors"]) == source["anchors"].keys() and all(source["anchors"].values())
        use = decision(release)
        assert release["expected"] == use
        outcomes[key] = use
    assert outcomes == {"NATIONAL_FOOD_SUPPLY_RATIO":"national_accounting_scope",
                        "HOUSEHOLD_PURCHASES_TABLE_2_1":"purchase_statistic_scope"}
    return outcomes


def check_synthetic():
    outcomes = {}
    for sample in REVIEW["shadow_cases"]:
        result = decision(sample)
        assert sample["id"] not in outcomes and sample["expected"] == result
        outcomes[sample["id"]] = result
    assert Counter(outcomes.values()) == {
        "national_accounting_scope":2,"purchase_statistic_scope":2,
        "agricultural_result_neighbor":1,"food_composition_neighbor":1,"context_only":1,
        "purpose_pending":1,"competition_pending":1,"identity_pending":1,"unsupported_consumption_inference":1,
    }
    return outcomes


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["apply_to_project"] is False
    assert REVIEW["task"] == "14.01"
    terms = check_project_scope()
    public = check_release_sources()
    tests = check_synthetic()
    print(json.dumps({
        "baseline":BASE,"task":"14.01","status":"scoped_macro_food_flow_difference_reproduced","g2":"open",
        "matched_publication_roles":public,
        "source_http_statuses":{key:row["http_status"] for key,row in SOURCES.items()},
        "checked_name_fragments":terms,"dedicated_names_from_those_fragments_found":False,
        "examined_neighbor_node_ids":[row["node"] for row in REVIEW["fixed_candidate_neighbors"]],
        "shadow_case_results":tests,"statistical_values_extracted":0,"underlying_respondent_data_opened":0,
        "tree_or_task_changed":False,"network_requests_during_replay":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
