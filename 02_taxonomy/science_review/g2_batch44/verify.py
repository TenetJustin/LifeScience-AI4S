"""Replay row 98 and its parent scopes using fixed publication metadata."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
PAIR = ["A06.04.04","E02.03.01.04"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def git_text(base, path):
    return subprocess.check_output(
        ["git","show",f"{base}:{path}"], cwd=REPO, encoding="utf-8",
    )


def git_json(base, path):
    return json.loads(git_text(base,path))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_scope(review, proposal):
    commit = review["baseline"]
    tree = git_json(commit, "02_taxonomy/m1/candidate_nodes.json")
    nodes = {node["node_id"]:node for node in tree["nodes"]}
    check(tree["g2"] == "open", "baseline gate")
    for code, expected in review["node_snapshots"].items():
        check(expected == {key:nodes[code][key] for key in expected}, f"fixed node {code}")
    check(nodes["A06.04"]["parent_id"] == "A06" and nodes["E02.03"]["parent_id"] == "E02", "two second-level paths")
    check(nodes[PAIR[0]]["parent_id"] == "A06.04" and nodes[PAIR[1]]["parent_id"] == "E02.03.01"
          and nodes["E02.03.01"]["parent_id"] == "E02.03", "landscape ancestor containment")
    check(nodes["A06.05"]["parent_id"] == "A06" and nodes["E02.03.02"]["parent_id"] == "E02.03"
          and proposal["sibling_E02_03_02_preserved"], "E protection sibling has different A parent")
    rows = {row["row"]:row for row in map(json.loads,git_text(commit,SCI+"mapping_proposals.jsonl").splitlines())}
    original = rows[98]
    check(original == review["mapping_snapshot"] and [original["a"],original["e"]] == PAIR and
          original["proposed_relation"] == "conditional_same_scope", "exact row 98")
    check(original["usable_for_automatic_conversion"] is original["exact_match_authorized"] is False, "mapping flags")
    check(set(proposal["held_mapping_rows"]) == {91,96,98,99} <= rows.keys(), "neighbors and row 98 unchanged")
    protection = rows[99]
    check(nodes[protection["a"]]["parent_id"] == "A06.05" and
          nodes[protection["e"]]["parent_id"] == "E02.03.02", "row 99 separate from landscape pair")
    preview = git_json(commit,SCI+"mapping_scope_preview_next/preview.json")
    earlier, = [row for row in preview["mappings"] if row["row"] == 98]
    check(earlier["preview_scope"] == proposal["previous_row98_scope_preview"], "held row preview")

    edit, = proposal["changes"]
    check((edit["node_id"], edit["field"]) == ("E02.03","candidate_inclusion"), "single second-level field")
    old = nodes["E02.03"]["candidate_inclusion"]
    check(edit["before"] == old != edit["after"] and edit["after"].startswith(old), "existing parent scopes retained")
    check(all(term in edit["after"] for term in ("景观结构","空间配置","观测输入","推断","另审")), "explicit role boundary")
    first = git_json(commit,proposal["previous_partial_first_level_proposal"])
    check(first["affected_nodes"] == ["A09","E05"] and first["not_final_exclusion"] and
          first["positive_performance_scope_confirmed"] is False and not proposal["first_level_changes"],
          "use earlier partial exclusions without applying them")
    return original["proposed_relation"]


def verify_evidence(review, evidence, raw_dir):
    receipts = {source["id"]:source for source in evidence["sources"]}
    cases = {case["id"]:case for case in review["new_cases"]}
    check(len(receipts) == len(evidence["sources"]) == 6 and len(cases) == len(review["new_cases"]) == 4, "distinct records")
    check({ref for case in cases.values() for ref in case["source_ids"]} == receipts.keys(), "evidence closure")
    for ref, receipt in receipts.items():
        check(receipt["http_status"] == 200 and receipt["bytes"] > 0 and receipt["locator"]
              and re.fullmatch("[a-f0-9]{64}",receipt["sha256"]), ref)
        if raw_dir:
            body = (raw_dir / f"{ref}.raw").read_bytes()
            check(len(body) == receipt["bytes"] and hashlib.sha256(body).hexdigest() == receipt["sha256"], ref)
    guide = receipts["ESA_WORLDCOVER_RELEASE_GUIDE"]["observed"]
    check(guide["products"] == {"2020":"v100","2021":"v200"} and
          set(guide["difference_can_include"]) == {"algorithm_change","actual_land_cover_change"}, "publisher comparability warning")
    for key, version, year, date in (("WORLD_COVER_2020_V100","v100",2020,"2021-10-20"),
                                     ("WORLD_COVER_2021_V200","v200",2021,"2022-10-28")):
        case = cases[key]
        landing = receipts[case["source_ids"][-1]]["observed"]
        check(case["doi"] == landing["doi"] and case["displayed_version"] == landing["edition"] == version and
              case["reference_year"] == landing["reference_year"] == year and case["issued"] == landing["issued"] == date,
              "fixed version and reference year")
        check(case["candidate_landscape_paths"] == [] and case["primary_role"] == "classified_land_cover_product",
              "coverage product distinguished")

    config = cases["FOREST_BIRD_ECOLOGICAL_CONFIGURATION_2018"]
    paper, doi = [receipts[key]["observed"] for key in config["source_ids"]]
    check(config["doi"] == paper["doi"] == doi["doi"] and config["issued"] == paper["issued"] == doi["issued"] == "2018-11-20",
          "field ecology publication")
    check(paper["inputs"] == ["field_bird_point_counts","landscape_structure_metrics"] and
          paper["outputs"] == ["observational_landscape_associations"], "separate direct inputs and inferred associations")
    old = cases["FOREST_BIRD_LANDSCAPE_OCCUPANCY_1999"]
    desc = receipts[old["source_ids"][0]]["observed"]
    check(old["doi"] == desc["doi"] and old["issued"] == desc["issued"] == "1999-08" and
          desc["online_record"] == "2001-12-24", "historic second publication")
    check(all(case["candidate_landscape_paths"] == PAIR for case in (config,old)), "shared landscape subsection only")
    check(all(case["life_engineering_performance_verified"] is False and
              case["raw_observations_verified"] is False and
              case["establishes_cross_release_ecological_change"] is False for case in cases.values()), "scope flags")
    return len(receipts)


def verify_prior(review):
    baseline = git_json(review["baseline"], SCI+"g2_batch21/review.json")
    original = {case["id"]:case for case in baseline["cases"]}
    for case in review["prior_cases"]:
        check(case["paths"] == original[case["id"]]["paths"], "prior paths unchanged")
    return len(review["prior_cases"])


def classify(fixture):
    if not fixture["fixed"]:
        return "hold_release_identity"
    categories = {
        "cover_map":"hold_landscape_process_keep_product", "unharmonized_cover_change":"hold_change_claim",
        "harmonized_input":"retain_input_without_process_claim", "field_occurrence":"review_row91_without_landscape_link",
        "landscape_association":"row98_observation_and_inference_distinct", "landscape_index":"row98_derived_structure_only",
        "protection":"separate_protection_branch", "benchmark":"review_method_boundary",
        "unbound_application":"hold_primary_no_A09_E05",
    }
    return categories[fixture["role"]]


def run(raw_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed base")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied" and
          review["formal_acceptance"] is review["automatic_conversion"] is proposal["automatic_conversion"] is False, "candidate guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    relation = verify_scope(review, proposal)
    receipts = verify_evidence(review, evidence, raw_dir)
    prior = verify_prior(review)
    results = {}
    for item in review["synthetic_fixtures"]:
        result = classify(item)
        check(result == item["expected"] and item["id"] not in results, item["id"])
        results[item["id"]] = result
    return {
        "result":"passed_landscape_ecology_and_remote_product_boundary_replay","baseline":review["baseline"],
        "mapping_row":98,"relation":relation,"candidate_second_level_fields":len(proposal["changes"]),
        "new_cases":len(review["new_cases"]),"historical_cases_replayed":prior,"source_receipts":receipts,
        "synthetic_fixtures":results,"asset_payloads_fetched":0,"patch_on_repository":"not_applied",
        "formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional cached official source pages")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
