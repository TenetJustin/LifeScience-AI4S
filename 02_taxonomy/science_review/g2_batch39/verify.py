"""Replay row 95's direct exchange, inferred process, and attribution boundaries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
LEAVES = ["A06.04.01", "E02.03.01.01"]
PARENTS = ["A06.04", "E02.03.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_baseline(review, proposed):
    commit = review["baseline"]
    records = at_commit(commit, SCI + "mapping_proposals.jsonl").splitlines()
    maps = {row["row"]: row for row in map(json.loads, records)}
    row = maps[95]
    check(row == review["baseline_mapping"] and [row["a"], row["e"]] == LEAVES, "row 95 identity")
    check(row["proposed_relation"] == "conditional_same_scope" and row["status"] == "under_scientific_review", "candidate")
    check(row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False, "conversion flags")
    edit, = proposed["changes"]
    check((edit["registry"], edit["row"], edit["field"]) == ("mapping_proposals", 95, "scope_condition"),
          "one scope field only")
    check(edit["before"] == row["scope_condition"] != edit["after"], "fixed before and after")
    staged = {**row, edit["field"]: edit["after"]}
    check({key for key in row if row[key] != staged[key]} == {"scope_condition"}, "exact impact")
    check(set(proposed["unchanged_neighbors"]) == {90, 96, 97, 98, 99, 100} <= maps.keys(), "unchanged neighboring rows")
    check([maps[96]["a"], maps[96]["e"]] == ["A06.04.02", "E02.03.01.02"], "explicit response topic")
    tree = json.loads(at_commit(commit, "02_taxonomy/m1/candidate_nodes.json"))
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    check(tree["g2"] == "open" and set(proposed["unchanged_nodes"]) == {*LEAVES, *PARENTS}, "tree unchanged")
    check([nodes[n]["parent_id"] for n in LEAVES] == PARENTS, "parent roles")
    check(set(review["baseline_nodes"]) == {*LEAVES, *PARENTS}, "node snapshots")
    for node_id, old in review["baseline_nodes"].items():
        check(old == {key: nodes[node_id][key] for key in old}, node_id)
    predecessor = proposed["predecessor"]
    preview = json.loads(at_commit(commit, predecessor["path"]))
    preview_row, = [item for item in preview["mappings"] if item["row"] == 95]
    old = json.loads(at_commit(commit, predecessor["linked_prior_proposal"]))
    check(preview_row["preview_scope"] == old["changes"][0]["after"] == predecessor["preview_scope"], "prior drafts match")
    check(preview_row["original_scope"] == edit["before"], "prior baseline")
    return row["proposed_relation"]


def verify_evidence(review, evidence, response_dir):
    receipts = {source["id"]: source for source in evidence["sources"]}
    cases = {case["id"]: case for case in review["publication_or_release_cases"]}
    check(len(receipts) == len(evidence["sources"]) == 7 and len(cases) == len(review["publication_or_release_cases"]) == 4,
          "unique publications and receipts")
    check({source for case in cases.values() for source in case["source_ids"]} == receipts.keys(), "citation coverage")
    for key, src in receipts.items():
        check(src["http_status"] == 200 and src["bytes"] > 0 and src["locator"] and
              re.fullmatch("[a-f0-9]{64}", src["sha256"]), key)
        if response_dir:
            raw = (response_dir / f"{key}.raw").read_bytes()
            check(len(raw) == src["bytes"] and hashlib.sha256(raw).hexdigest() == src["sha256"], key)
    blocked = {src["id"]: src for src in evidence["blocked_access"]}
    check({key: item["http_status"] for key, item in blocked.items()} ==
          {"SEAFLUX_ZENODO_API":403, "LIGURIAN_PUBLICATION_REGISTRY":429}, "actual access blockers")
    check(all(src["fallback"] in receipts for src in blocked.values()), "lawful fallbacks")

    sea = cases["SEAFLUX_V20210403"]
    dc = receipts[sea["source_ids"][0]]["observed"]
    paper = receipts[sea["source_ids"][1]]["observed"]
    check(sea["publication_or_release_doi"] == dc["doi"] == paper["released_asset_doi"] and
          sea["issued"] == dc["issued"] == "2021-07-07" != paper["issued"], "distinct data and article dates")
    check(sea["edition"] == dc["version"] == "2021.04.03" and not dc["documented_output_separately_attributes_biology"] and
          sea["row95_paths"] == [] and sea["evidence_origins"] == ["harmonized_estimate"], "unpartitioned SeaFlux estimate")

    med = cases["LIGURIAN_DUAL_ESTIMATES_2023"]
    original = receipts[med["source_ids"][0]]["observed"]
    check(med["publication_or_release_doi"] == original["doi"] and
          med["issued"] == original["issued"] == "2023-09-15", "fixed Ligurian publication")
    check(original["components"] == [
        "dissolved_oxygen_observation", "net_community_oxygen_production_balance_estimate",
        "predicted_air_sea_carbon_dioxide_net_flux",
    ], "three different estimands or inputs")
    check(med["evidence_origins"] == ["field_oxygen_observation_input", "oxygen_budget_estimate", "co2_network_prediction"] and
          med["row95_paths"] == LEAVES and med["review_granularity"] == "oxygen_budget_result_only", "one process component")

    south = cases["SOUTHERN_OCEAN_BUDGET_2015"]
    archive = receipts[south["source_ids"][0]]["observed"]
    registry = receipts[south["source_ids"][1]]["observed"]
    check(south["publication_or_release_doi"] == archive["doi"] == registry["doi"] and
          archive["archive_version"] == "hal-01232526v1" and south["issued"] == registry["issued"] == "2015-07",
          "versioned author archive and formal paper")
    check(archive["estimated_components"] == ["biology","physics","thermodynamic_effect"] and
          not archive["linked_same_release_seaflux_partition"] and south["row95_paths"] == LEAVES, "biological budget term")

    direct = cases["INDIAN_OCEAN_DIRECT_INTERFACE_2007"]
    source, registration = (receipts[key]["observed"] for key in direct["source_ids"])
    check(direct["publication_or_release_doi"] == source["doi"] == registration["doi"] and
          direct["issued"] == source["issued"] == registration["issued"] == "2007-06", "direct exchange paper identity")
    check(not source["separate_biological_flux_verified"] and direct["row95_paths"] == [] and
          direct["evidence_origins"] == ["direct_net_exchange_observation"], "measurement is not decomposition")
    check(all(case["external_same_release_component_link"] is None for case in cases.values()), "cross-asset attribution remains open")
    return len(receipts), len(blocked)


def verify_earlier(review):
    earlier = json.loads(at_commit(review["baseline"], SCI + "g2_batch31/review.json"))
    cases = {case["id"]: case for case in earlier["metadata_cases"]}
    for case in review["prior_cases"]:
        check(cases[case["id"]]["evidence_role"] == case["role"], "prior role")
    check(cases["SEAFLUX_2021_04_03"]["paths"] == [] and len(review["prior_cases"]) == 3, "prior review boundaries")
    return len(review["prior_cases"])


def classify(test, required_link_fields):
    if not test["known_release"]:
        return "hold_release_identity"
    target = test["target"]
    origin = test["origin"]
    if target == "interface":
        return "retain_direct_net_exchange_no_95" if origin == "direct" else "retain_estimated_net_exchange_no_95"
    if target == "physical_input":
        return "retain_input_observation"
    if target == "biotic_environment_response":
        return "review_row96_separately"
    if not test["specific_process"]:
        return "hold_unverified_biological_process"
    if target == "coissued":
        return "row95_only_explicit_process_component"
    if target == "partition":
        if set(test["present_link_fields"]) != required_link_fields:
            return "hold_unmatched_interface_attribution"
        return "row95_attributed_component_conditional"
    return "row95_direct_process_candidate" if origin == "direct" else "row95_estimated_process_only"


def run(response_dir):
    review = read("review.json")
    prop = read("proposed_edits.json")
    evidence = read("source_receipts.json")
    check(review["baseline"] == prop["baseline"] == evidence["baseline"], "fixed commit")
    check(review["g2"] == "open" and not review["formal_acceptance"] and not review["automatic_conversion"]
          and prop["status"] == "proposed_not_applied", "gate and candidate guards")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    relation = verify_baseline(review, prop)
    receipts, blocked = verify_evidence(review, evidence, response_dir)
    prior = verify_earlier(review)
    required = set(prop["required_interface_link_fields"])
    check(len(required) == 9, "all comparison fields checked")
    tests = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture, required)
        check(result == fixture["expected"] and fixture["id"] not in tests, fixture["id"])
        tests[fixture["id"]] = result
    return {
        "result":"passed_exchange_and_ecological_process_attribution_replay","baseline":review["baseline"],
        "mapping_row":95,"relation":relation,"candidate_fields_replayed":1,
        "publication_or_release_cases":len(review["publication_or_release_cases"]),
        "new_publications":3,"reverified_prior_release":1,
        "previous_cases_replayed":prior,"source_receipts":receipts,"blocked_accesses":blocked,
        "synthetic_fixtures":tests,"verified_same_release_seaflux_biological_components":0,
        "asset_payloads_fetched":0,"patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional official response cache")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
