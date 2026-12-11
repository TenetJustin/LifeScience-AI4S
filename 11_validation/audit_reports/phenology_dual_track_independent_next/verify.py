"""Replay fixed plant phenology boundaries using receipts and synthetic metadata fixtures."""

import hashlib
import json
import re
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPT_PATH = HERE / "source_receipts.json"
RECEIPTS = json.loads(RECEIPT_PATH.read_text())
BASELINE = REVIEW["baseline"]


def given(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def validate_sources():
    working = {key: record for key, record in RECEIPTS.items() if record["http_status"] == 200 and "anchors" in record}
    blocked = {key: record["http_status"] for key, record in RECEIPTS.items() if key not in working}
    assert len(working) == 6
    assert blocked == {"edi_individual_eml": 403, "edi_cuttings_eml": 403, "nasa_catalog": 403}
    for item in working.values():
        assert item["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", item["sha256"])
        assert item["anchors"] and all(item["anchors"].get("scope_flags", {}).values())
    assert working["wood_individual"]["anchors"]["fixed_edi_package"] == ["knb-lter-hfr/3/37"]
    assert working["leaf_flower_cuttings"]["anchors"]["fixed_edi_package"] == ["knb-lter-hfr/314/4"]
    assert working["wood_individual"]["anchors"]["issued"] == ["2024"]
    assert working["leaf_flower_cuttings"]["anchors"]["issued"] == ["2023"]
    herbarium = working["herbarium_record"]["anchors"]
    figshare = working["figshare_version"]["anchors"]
    assert herbarium["doi"] == figshare["doi"] and figshare["version"] == 3
    assert figshare["published_date"] == "2022-09-12T15:32:31Z"
    image = working["phenocam_imagery"]["anchors"]
    derived = working["phenocam_derived"]["anchors"]
    assert image["doi"] != derived["doi"]
    assert all(row["version"] == "3" for row in (image, derived))
    prior = "".join(
        given(f"02_taxonomy/science_review/g2_batch{number}/README.md").decode() for number in (63, 64)
    ).lower()
    assert all(working[row["key"]]["anchors"]["doi"].lower() not in prior for row in REVIEW["release_roles"])
    return blocked


def validate_project():
    rows = [json.loads(line) for line in given("02_taxonomy/science_review/mapping_proposals.jsonl").splitlines()]
    match = next(row for row in rows if row["row"] == REVIEW["row"])
    assert (match["a"], match["e"]) == (REVIEW["a"], REVIEW["e"])
    assert "全株/整体子集" in match["scope_condition"] and match["proposed_relation"] == "broader_than_candidate"
    proposals = json.loads(given("02_taxonomy/m1/crosswalk.json"))["mappings"][REVIEW["row"] - 1]
    assert proposals["m1_disposition"] == "reframe_after_split"
    nodes = {
        node["node_id"]: node for node in json.loads(given("02_taxonomy/m1/candidate_nodes.json"))["nodes"]
    }
    assert nodes[REVIEW["a"]]["parent_id"] == "A05.01"
    assert "个体发育、繁殖和生活史" in nodes[REVIEW["a"]]["candidate_definition"]
    assert nodes[REVIEW["e"]]["parent_id"] == "E01.07.03"
    assert "测量或推断" in nodes[REVIEW["e"]]["candidate_definition"]
    assert "组织与器官形成参见 E01.06" in nodes[REVIEW["e"]]["candidate_exclusion"]
    assert "特定器官" in nodes[REVIEW["local_ref"]]["candidate_definition"]
    demands = {
        row["demand_id"]: row
        for row in map(json.loads, given("01_research/phase_05/specialist/registry.jsonl").splitlines())
    }
    for key in (REVIEW["dreq"], REVIEW["neighbor_dreq"]):
        assert demands[key]["independent_scientific_acceptance"] == "pending"
        assert demands[key]["admission"] == "candidate_only"
    assert demands[REVIEW["dreq"]]["observation_unit"] != demands[REVIEW["neighbor_dreq"]]["observation_unit"]
    previous = json.loads(given("02_taxonomy/science_review/g2_batch64/review.json"))["referral_scope"]
    assert previous["explicit_visited_status"] and not previous["full_dreq_0190_acceptance"]
    return (match["proposed_relation"], proposals["m1_disposition"])


def decide(case):
    if not case["bound"]:
        return "pending_fixed_release_binding"
    if case.get("production"):
        return "production_phenology_neighbor_review"
    role = case["role"]
    if role == "image":
        return "imagery_only"
    if role == "historical_specimen":
        return "historical_inference_separate"
    if role == "derived":
        return "whole_plant_derived_theme_only" if case["unit"] == "whole" else "plot_aggregate_derived"
    if case["unit"] == "part":
        return "local_organ_theme_review" if role == "organ_development" else "local_subject_no_whole_track"
    if case["stage"] != "reproductive":
        return "outside_reproductive_dreq"
    if case.get("status") == "uncertain":
        return "uncertain_status_candidate"
    if case.get("status") not in {"yes", "no"}:
        return "pending_observation_status"
    if case["unit"] == "single_target_plot":
        return "plot_candidate_whole_plant_unproved"
    return "limited_both_tracks_candidate" if case["unit"] == "whole" else "pending_observation_status"


if __name__ == "__main__":
    blocked = validate_sources()
    crosswalk = validate_project()
    decisions = {case["id"]: decide(case) for case in REVIEW["fixtures"]}
    assert len(decisions) == len(REVIEW["fixtures"])
    assert all(decisions[case["id"]] == case["expected"] for case in REVIEW["fixtures"])
    print(json.dumps({
        "baseline": BASELINE,
        "status": "bounded_independent_phenology_review_replayed",
        "source_receipts_sha256": hashlib.sha256(RECEIPT_PATH.read_bytes()).hexdigest(),
        "source_actual_blocks": blocked,
        "qualified_release_roles": len(REVIEW["release_roles"]),
        "existing_crosswalk": {"row": REVIEW["row"], "proposed": crosswalk[0], "m1": crosswalk[1]},
        "fixture_decisions": decisions,
        "limited_referral": REVIEW["scope_posture"],
        "formal_approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))
