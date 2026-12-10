"""Replay the candidate boundary between movement events and spatial maps."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A04.03.01", "E01.08.02.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_scope(review, patch):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    original = {row["row"]: row for row in map(json.loads, text.splitlines())}
    mapping = original[62]
    check(mapping == review["baseline_mapping"] and [mapping["a"], mapping["e"]] == PAIR, "baseline mapping")
    change, = patch["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 62, "scope_condition"), "one condition change")
    check(change["before"] == mapping["scope_condition"] != change["after"], "field preconditions")
    staged = deepcopy(mapping)
    staged["scope_condition"] = change["after"]
    check({key for key in staged if staged[key] != mapping[key]} == {"scope_condition"}, "single candidate scope")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "candidate flags")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "not automated")
    check({64, 89, 91, 96, 98} <= set(patch["unchanged_neighbors"]), "neighbor scope")
    check(62 not in patch["unchanged_neighbors"], "new review")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline gate")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for key in PAIR:
        old = patch["baseline_leaf_values"][key]
        check(old == {field: nodes[key][field] for field in old}, key)
    archive = patch["prior_archive"]
    previous = json.loads(at_commit(commit, f"science_review/g2_batch{archive['batch']}/review.json"))
    previous_case = next(row for row in previous["cases"] if row["id"] == archive["case"])
    check(previous_case["observation_type"] == archive["role"] == "predicted_suitability", "prior spatial proxy")
    return original


def verify_evidence(review, source_doc, mappings):
    receipts = {item["id"]: item for item in source_doc["sources"]}
    cases = {case["id"]: case for case in review["metadata_cases"]}
    check(len(receipts) == len(source_doc["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, value in receipts.items() if value["used"]}
    check(set.union(*(set(case["source_ids"]) for case in cases.values())) == used, "complete evidence references")
    for key, value in receipts.items():
        check(value["locator"] and value["observed"]["scope"], key)
        if value["used"]:
            check(value["http_status"] == 200 and value["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", value["sha256"]) is not None, key)
        elif key == "MIGRATION_VOL5_REPORT":
            check(value["http_status"] == 403 and value["error"], key)
        else:
            check(value["http_status"] is None and "timed out" in value["error"], key)

    roe = cases["ROE_MOVEMENT_REPOSITORY_1_4"]
    r_index = receipts["ROE_DATA"]["observed"]
    r_repository = receipts["ROE_NATIVE_META"]["observed"]
    check(roe["doi"] == r_index["doi"] == r_repository["doi"], "roe archive DOI")
    check(roe["version"] == r_repository["version"] == "1.4" and r_index["version"] is None, "verified native release")
    check(r_repository["version_state"] == "RELEASED" and r_repository["listed_files"] == 0, "actual metadata restriction")
    check(r_repository["coverage"] == {"start": "2012-01-01", "end": "2025-12-31"}, "coverage, not coordinates")
    check(roe["paths"] == [], "unverified movement unit")

    flight = cases["GOOSE_GROUP_FLIGHT_ARCHIVE_V6"]
    data = receipts["GOOSE_FLIGHT_V6"]["observed"]
    native = receipts["GOOSE_FLIGHT_V6_NATIVE"]["observed"]
    preprint = receipts["GOOSE_FLIGHT_ARTICLE_LOOKUP"]["observed"]
    check(flight["doi"] == data["doi"] == native["doi"] and flight["version"] == data["version"] == native["version"] == "6", "flight release")
    check(preprint["doi"] == flight["related_scope_preprint_doi"] != data["doi"], "distinct scope publication")
    check(preprint["publication_type"] == "posted-content" and preprint["role"] == "naturally_occurring_group_flight_attempts", "natural movement event")
    check(flight["paths"] == PAIR and not flight["individual_trajectory_verified"], "only event scope")

    sound = cases["GOOSE_CALLS_ARCHIVE_V2"]
    s_registry = receipts["GOOSE_CALLS_V2"]["observed"]
    s_native = receipts["GOOSE_CALLS_NATIVE_V2"]["observed"]
    s_paper = receipts["GOOSE_CALLS_ARTICLE"]["observed"]
    check(sound["doi"] == s_registry["doi"] == s_native["doi"] and sound["doi"] != flight["doi"], "separate release")
    check(sound["version"] == s_registry["version"] == "2" and s_native["version"] == 2, "sound revision")
    check(sound["paper_doi"] == s_paper["doi"] == s_registry["paper_doi"] != sound["doi"], "sound article identity")
    check(sound["paths"] == [mappings[64]["a"], mappings[64]["e"]], "communication role")
    maps = cases["USGS_MIGRATION_MAPS_VOLUME5"]
    geographic = receipts["MIGRATION_VOL5_DATA"]["observed"]
    report = receipts["USGS_VOL5_ACTUAL_REPORT"]["observed"]
    check(maps["doi"] == geographic["doi"] and geographic["report_doi"] == report["doi"] != maps["doi"], "map release versus report")
    check(maps["release_label"] == geographic["volume_label"] == report["volume_label"] == "Volume 5", "integral publication identity")
    check(maps["version"] is geographic["version"] is None and geographic["not_all_input_files_released"], "partial underlying visibility")
    check(maps["paths"] == [], "not mapped to a movement class")
    check(all(case["individual_trajectory_verified"] is case["population_flow_verified"] is False
              for case in cases.values()), "no individual records or flow raised")
    return len(receipts), len(used)


def replay(fixtures):
    expected_by_role = {
        "individual_motion": "row62_individual_motion_candidate",
        "group_motion_event": "row62_event_candidate_only",
        "vocal_communication": "row64_separate_communication",
        "aggregate_map": "spatial_context_without_individual_motion",
        "spatial_model": "model_only_without_tracked_movement",
        "population_flow": "row89_separate_population",
        "metadata_without_event_detail": "hold_movement_unit",
    }
    output = {}
    for case in fixtures:
        result = expected_by_role[case["role"]] if case["fixed"] else "hold_release"
        check(result == case["expected"], case["id"])
        output[case["id"]] = result
    check(len(output) == len(fixtures), "fixture uniqueness")
    return output


def run():
    review = read("review.json")
    patch = read(review["patch"])
    sources = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == sources["baseline"], "fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "gate open")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate flags")
    check(review["asset_payloads_fetched"] == sources["asset_payloads_fetched"] == 0, "metadata only")
    mappings = verify_scope(review, patch)
    n, used = verify_evidence(review, sources, mappings)
    return {
        "result": "passed_movement_event_and_aggregate_spatial_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 62, "relation": mappings[62]["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "individual_trajectories_or_population_flow_independently_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": n, "used_source_receipts": used,
        "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
