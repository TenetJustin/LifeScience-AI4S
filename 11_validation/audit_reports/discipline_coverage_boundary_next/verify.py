#!/usr/bin/env python3
"""Reproduce a scoped discipline coverage precheck against frozen Git evidence."""

import gzip
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "26f466fca40191530dc3278aa56ec75e5f17c841"
M1 = "02_taxonomy/m1/"
HEX = re.compile(r"[0-9a-f]{64}")
REVIEW = json.loads((HERE / "review.json").read_bytes())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_bytes())


def git_bytes(path):
    return subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT)


def frozen(path):
    return json.loads(git_bytes(path))


def check_sources():
    workbook = RECEIPTS["ABS-ANZSRC"]
    official = next(row for row in frozen("07_evidence/evidence_registry.json")["evidence"]
                    if row["id"] == "ANZSRC-FOR-XLSX")
    assert workbook["response_sha256"] == official["source_sha256"]
    assert workbook["response_bytes"] == official["source_bytes"]
    assert workbook["url"] == official["source_url"]
    workbook_cells = workbook["cells"]
    assert workbook_cells["Contents!A4"].endswith("24 October 2025")
    assert workbook_cells["Table 3!B36"] == workbook_cells["Table 4!B13"] == 3003
    assert workbook_cells["Table 3!B206"] == workbook_cells["Table 4!B30"] == 3109
    assert "primary production is included in Group 3003" in workbook_cells["Table 4!E30"]["safe_excerpt"]
    assert HEX.fullmatch(workbook_cells["Table 4!E30"]["sha256"])
    for key in ("ABS-ANZSRC","GEESE-DOI","UK-AWC","USGS-LIVESTOCK-WATER"):
        row = RECEIPTS[key]
        assert row["status"] == "located" and row["http_status"] == 200
        assert HEX.fullmatch(row["response_sha256"]) and row["retrieved_utc"] and row["response_bytes"] > 0
        if "scope_markers" in row:
            assert row["scope_markers"] and all(row["scope_markers"].values())
    alternative = RECEIPTS["EUROBAROMETER-ALTERNATIVE"]
    assert alternative["http_status"] == 200 and alternative["status"] == "scope_unconfirmed"
    assert not alternative["scope_markers"]["survey_heading"]
    assert RECEIPTS["WOAH-ALTERNATIVE"]["http_status"] == 403
    assert RECEIPTS["WOAH-ALTERNATIVE"]["status"] == "unavailable"
    return {key:{"status":row["http_status"],"scope":row["status"]} for key,row in RECEIPTS.items()}


def check_path(tree, item, index):
    leaf = tree["nodes"][item["index"]]
    assert leaf["node_id"] == item["node"] and leaf["parent_id"] == item["parent"]
    assert leaf["node_id"] in index[item["parent"]]["child_ids"]
    return leaf


def check_categories():
    tree = frozen(M1 + "candidate_nodes.json")
    assert tree["version"] == REVIEW["version"] and tree["g2"] == REVIEW["g2"] == "open"
    by_id = {row["node_id"]:row for row in tree["nodes"]}
    auth = {row["endpoint"] for row in frozen(M1 + "authority_audit.json")["mappings"]}
    embedded = {anchor["endpoint"] for row in tree["nodes"] for anchor in row.get("authority",[])}
    rows = gzip.decompress(git_bytes("01_research/classification_standards/normalized/nodes.jsonl.gz")).splitlines()
    cells = RECEIPTS["ABS-ANZSRC"]["cells"]
    results = {}
    for category in REVIEW["categories"]:
        code = category["code"]
        key = f"ANZSRC-FOR:{code}"
        assert key not in results and key not in auth and key not in embedded
        standard = json.loads(rows[category["phase01_line"]-1])
        assert key == standard["id"] and standard["label"] == category["title"]
        assert str(cells[category["code_cell"]]) == code
        assert cells[category["title_cell"]].strip() == category["title"]
        assert code.startswith(category["parent_authority"])
        assert standard.get("definition") is None
        current = [check_path(tree,item,by_id) for item in category["paths"]]
        adjacent = [check_path(tree,item,by_id) for item in category.get("adjacent_parent_paths",[])]
        assert [row["scheme"] for row in current] == ["A","E"]
        scope = RECEIPTS[category["metadata_source"]]
        assert scope["status"] == "located"
        if code == "310901":
            loc = category["prior_candidate_review"].split("#",1)[0]
            inherited = frozen(loc)["metadata_cases"][1]
            assert inherited["id"] == "GOOSE_GROUP_FLIGHT_ARCHIVE_V6"
            assert inherited["doi"] == scope["identity"]["doi"] and inherited["version"] == scope["identity"]["version"]
            assert inherited["paths"] == [leaf["node_id"] for leaf in current]
        elif code == "300306":
            assert all("福利" in row["name_zh"] and "生产" in row["name_zh"] for row in current)
            assert scope["scope_markers"]["advice_role"]
        elif code == "300307":
            assert all("农田" in row["candidate_definition"] for row in current)
            assert len(adjacent) == 2 and scope["scope_markers"]["aggregate_scope"]
        else:
            raise AssertionError(code)
        results[key] = {"coverage":category["coverage"],"exact_project_link_found":False,
                        "parent_paths_checked":[row["parent_id"] for row in current],
                        "review_relation_limit":"context_only_no_mapping_applied"}
    assert set(results) == {"ANZSRC-FOR:310901","ANZSRC-FOR:300306","ANZSRC-FOR:300307"}
    return results


def check_examples():
    guidance = {
        "natural_group_movement":"bounded_direct_role_present",
        "production_activity_only":"adjacent_production_context",
        "institutional_advice":"policy_context_only",
        "animal_welfare_observation_scope_unknown":"fixed_scientific_scope_pending",
        "animal_production_resource_use":"resource_use_not_environmental_effect",
        "measured_agricultural_environment_not_located":"fixed_scientific_scope_pending",
        "field_environmental_outcome":"adjacent_field_scope",
        "scientific_topic_name_only":"identity_pending",
        "multiple_primary_roles_unseparated":"competition_pending",
    }
    out = {}
    for sample in REVIEW["role_examples"]:
        verdict = guidance[sample["role"]]
        assert verdict == sample["expected"] and sample["id"] not in out
        out[sample["id"]] = verdict
    assert len(out) == 9
    return out


def main():
    assert REVIEW["baseline"] == BASE and REVIEW["apply_to_project"] is False
    assert REVIEW["original_criterion"].encode() in git_bytes("MASTER_PLAN.md")
    tracker = {row["id"]:row["status"] for row in frozen("TASK_TRACKER.json")["tasks"]}
    assert tracker["14.01"] == "planned" and tracker["14.02"] == REVIEW["related_task_14_02_at_baseline"]
    print(json.dumps({
        "task":"14.01","baseline":BASE,"status":"scoped_preparatory_checks_reproduced","g2":"open",
        "fixed_source_statuses":check_sources(),"categories":check_categories(),"shadow_examples":check_examples(),
        "actual_welfare_observation_or_environmental_effect_asset_confirmed":False,
        "full_coverage_attested":False,"tree_or_tracker_changed":False,"scientific_data_payloads_used":0,
        "network_requests_during_replay":0,
    },ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
