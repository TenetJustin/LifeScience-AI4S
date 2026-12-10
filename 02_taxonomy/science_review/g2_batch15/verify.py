"""Replay S15's publication identity, denominators and scoped candidate edits."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
CROP = ["A08.01.02", "E04.02.01.01"]
WHOLE_PLANT = ["A05.01.02", "E01.07.03.02"]
OUTCOMES = {
    "crop_production_indicator": (CROP, "crop_production_candidate"),
    "site_level_botanical_phenology": (["A05.01.02"], "botanical_phenology_candidate_e_scale_pending"),
    "individual_plant_phenophase": (WHOLE_PLANT, "plant_phenophase_candidate"),
    "event_schedule_only": ([], "outside_plant_and_crop_scope"),
    "exposure_context_only": ([], "hold_exposure_only_scope"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(patch, nodes, conflicts):
    registries = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    fields = set()
    for edit in patch["changes"]:
        check(edit["id"] in {*CROP, "S15"}, "keep S14 scope separate")
        container = registries[edit["registry"]][edit["id"]]
        *parents, field = edit["field"]
        for key in parents:
            container = container[key]
        address = (edit["registry"], edit["id"], *parents, field)
        check(address not in fields, address)
        check(container[field] == edit["before"] and edit["before"] != edit["after"], address)
        container[field] = edit["after"]
        fields.add(address)
    for node_id in CROP:
        check("明确农业统计对象和分母" in registries["m1_candidate_nodes"][node_id]["candidate_inclusion"], node_id)
    return len(fields)


def verify_sources(rows):
    check(len({r["id"] for r in rows}) == len(rows), "unique receipt ids")
    used = {r["id"]: r for r in rows if r["used_for_adjudication"]}
    for row in used.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["version_or_snapshot"], row["id"])
    bloom = used["NPS_BLOOM_WATCH"]["observed"]
    check(bloom["posted_actual_peak_date"] == "2026-03-26" and bloom["fixed_dataset_release"] is None, "observed bloom event")
    check(used["FESTIVAL_DATES"]["observed"]["kind"] == "event_schedule", "festival role")
    week = used["NAL_JULY_PROGRESS_REPORT"]["observed"]
    check(week["published"] == "2026-07-27" and week["table"] == "Corn Silking – Selected States", "weekly report")
    check(week["statistical_unit"] == "published crop progress acreage percentages", "acreage progress denominator")
    annual = used["NAL_CROP_2024_REPORT"]["observed"]
    check(annual["published_issue_date"] == "2025-01-10" and annual["reference_year"] == 2024, "annual publication")
    check(annual["units_scope"] == ["planted and harvested area", "yield", "production"], "annual indicator scope")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"] and review["issue"] == patch["scientific_issue"] == "S15", "baseline")
    check(tree["version"] == patch["candidate_version"] == review["candidate_version"], "candidate version")
    check(tree["g2"] == review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False and review["automatic_conversion"] is False, "scope")
    fields = replay_patch(patch, nodes, conflicts)
    rows = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(rows)
    originals = {
        row["row"]: row for row in map(
            json.loads, (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
        )
    }
    for row in review["candidate_mappings"]:
        upstream = originals[row["row"]]
        check(row["pair"] == [upstream["a"], upstream["e"]], row["row"])
        check(row["status"] == upstream["proposed_relation"] and upstream["usable_for_automatic_conversion"] is False, row["row"])
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys() and set(case["nodes"]) <= nodes.keys(), cid)
        check((case["nodes"], case["disposition"]) == OUTCOMES[case["scope"]], cid)
        check(case["identity"] is None, cid)
        if case["scope"] == "site_level_botanical_phenology":
            check(case["unresolved_tracks"] == ["E"], cid)
    return {
        "result": "passed_candidate_boundary_official_statistics_and_case_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(rows),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
