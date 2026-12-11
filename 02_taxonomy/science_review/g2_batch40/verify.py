"""Replay the first-level A04 and E01 scope changes against the fixed candidate tree."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
PAIR = ["A04", "E01"]
ECO = ["A06", "E02"]
METHOD = ["A10", "E06"]
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    raw = subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )
    return json.loads(raw)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def duplicated(nodes):
    return {
        row["node_id"] for row in nodes.values()
        if row["parent_id"] in {"A-ROOT", "E-ROOT"}
        and row["candidate_definition"] == row["candidate_exclusion"]
    }


def verify_tree(review, proposal):
    commit = review["baseline"]
    tree = at_commit(commit, "02_taxonomy/m1/candidate_nodes.json")
    nodes = {n["node_id"]: n for n in tree["nodes"]}
    check(tree["g2"] == "open" and review["first_level_pair"] == proposal["affected_first_level"] == PAIR, "roots in scope")
    check([nodes[node]["parent_id"] for node in PAIR] == ["A-ROOT","E-ROOT"], "direct children")
    check(set(review["baseline_first_level_fields"]) == set(PAIR), "preserved root snapshots")

    original = duplicated(nodes)
    linked = at_commit(commit, proposal["linked_lower_scope_preview"])
    reported = {n for group in linked["top_level_field_comparison"].values() for n in group["definition_equals_exclusion"]}
    check(original == reported and set(PAIR) <= original and len(original) == 22, "known duplicated root fields")
    prior = at_commit(commit, proposal["prior_proposal_path"])
    previous = [record for record in prior["nodes"] if record["node_id"] in PAIR]
    check(previous == proposal["replaced_prior_proposal"], "exact scientific predecessor")
    for record in previous:
        node_id = record["node_id"]
        old = review["baseline_first_level_fields"][node_id]
        check(old == record["previous"] == {key: nodes[node_id][key] for key in FIELDS}, "fixed prior values")
    observed = set()
    staged = {node_id: dict(node) for node_id, node in nodes.items()}
    for edit in proposal["changes"]:
        node_id, field = edit["node_id"], edit["field"]
        check(node_id in PAIR and field in FIELDS and (node_id, field) not in observed, "first-level fields only")
        check(staged[node_id][field] == edit["before"] != edit["after"], "one edit per baseline field")
        staged[node_id][field] = edit["after"]
        observed.add((node_id, field))
    check(observed == {(node_id, field) for node_id in PAIR for field in FIELDS}, "three fields for both levels")
    check(original - duplicated(staged) == set(PAIR), "only two duplicate groups hypothetically resolved")
    check(all(len({staged[node_id][field] for field in FIELDS}) == 3 for node_id in PAIR), "separate text by semantics")
    check(all("行动组" in staged[node_id]["candidate_definition"] and
              "行动组" in staged[node_id]["candidate_inclusion"] for node_id in PAIR), "bounded group is included at root")
    check(all(node["parent_id"] == staged[node_id]["parent_id"] for node_id, node in nodes.items()), "unchanged tree links")
    check(proposal["tree_codes_or_paths_changed"] is False, "topology hold")
    check(duplicated(staged) == original - set(PAIR), "unworked rows not treated as resolved")

    attached = at_commit(commit, proposal["unmodified_child_scope_evidence_links"][0])
    check(attached["changes"][0]["row"] == 62 and attached["apply_as_group"], "linked behavior detail is not silently reapplied")
    for child, parent in {"A04.01":"A04","A04.03":"A04","E01.07":"E01","E01.08":"E01"}.items():
        check(staged[child]["parent_id"] == parent and nodes[child] == staged[child], child)
    inherited = {node_id for node_id, node in nodes.items() if node["parent_id"] == "E01" and node_id not in {"E01.07","E01.08"}}
    check(set(review["inherited_unreviewed_e_first_level_children"]) == inherited and len(inherited) == 9,
          "unreviewed child areas explicitly retained")
    return len(observed), len(original), len(duplicated(staged))


def verify_sources(review, records, response_dir):
    evidence = {r["id"]:r for r in records["sources"]}
    cases = {case["id"]:case for case in review["fresh_publications"]}
    check(len(evidence) == len(records["sources"]) == 6 and len(cases) == len(review["fresh_publications"]) == 3, "distinct cases")
    check(set(evidence) == {source for case in cases.values() for source in case["source_ids"]}, "source closure")
    for key, receipt in evidence.items():
        check(receipt["http_status"] == 200 and receipt["locator"] and receipt["bytes"] > 0
              and re.fullmatch("[a-f0-9]{64}", receipt["sha256"]), key)
        if response_dir:
            raw = (response_dir / f"{key}.raw").read_bytes()
            check(len(raw) == receipt["bytes"] and hashlib.sha256(raw).hexdigest() == receipt["sha256"], key)

    main = cases["NATURAL_BEAR_HIBERNATION_PHYSIOLOGY_2023"]
    group = [evidence[key]["observed"] for key in main["source_ids"]]
    check(all(source["doi"] == main["doi"] and source["online"] == main["issued"] == "2023-08-17" for source in group),
          "fixed physiology publication")
    check(group[0]["direct_outputs"] == ["body_temperature","heart_rate","hibernation_duration"] and
          main["primary_root_candidates"] == PAIR and main["supported_child_groups"] == ["A04.01","E01.07"],
          "physiology object and branch roles")
    mixed = cases["NATURAL_HIBERNATION_TIMING_AND_ENVIRONMENT_2016"]
    group = [evidence[key]["observed"] for key in mixed["source_ids"]]
    check(all(source["doi"] == mixed["doi"] and source["online"] == mixed["issued"] == "2016-02-11" for source in group),
          "fixed mixed study")
    check(not mixed["primary_root_candidates"] and set(mixed["alternative_root_context"]) == {*PAIR,*ECO}, "mixed delivery held")
    benchmark = cases["ANIMALTRACK_JOURNAL_BENCHMARK"]
    journal, preprint = (evidence[key]["observed"] for key in benchmark["source_ids"])
    check(benchmark["doi"] == journal["doi"] and benchmark["issued"] == journal["online"] == "2022-11-18" and
          benchmark["issue_month"] == journal["issue_month"] == "2023-02", "journal online and issue dates")
    check(preprint["arxiv"] == "2205.00158v1" and preprint["posted"] == "2022-04-30" and
          preprint["same_version_as_published"] is False, "version distinction")
    check(benchmark["primary_root_candidates"] == METHOD
          and journal["primary_question"] == "tracking_benchmark_performance", "evaluation studied separately")
    return len(evidence)


def verify_prior(review):
    commit = review["baseline"]
    current = {case["id"]: case for case in review["reused_cases"]}
    old = at_commit(commit, SCI + "g2_batch38/review.json")
    turns, = [case for case in old["new_publications"] if case["id"] == "STARLING_NATURAL_TURNS_2015"]
    check(turns["event_unit"] == "group_event_and_individual_trajectory" and
          current[turns["id"]]["primary_root_candidates"] == PAIR, "behavior continues at ancestor")
    old = at_commit(commit, SCI + "g2_batch34/review.json")
    map_case, = [case for case in old["metadata_cases"] if case["id"] == "USGS_MIGRATION_MAPS_VOLUME5"]
    check(map_case["role"] == "aggregated_migration_and_seasonal_range_geography" and
          not map_case["individual_trajectory_verified"] and current[map_case["id"]]["primary_root_candidates"] == ECO,
          "ecological scope separated from observation units")
    return len(current)


def replay(fixture):
    if not fixture["fresh_or_fixed_release"]:
        return "hold_release_identity"
    outcomes = {
        "physiology":"A04_E01_physiology_component", "behavior":"A04_E01_behavior_group_event",
        "benchmark":"A10_E06_evaluation", "ecology":"A06_E02_spatial_scope", "mixed":"hold_primary_component",
        "unreviewed_child":"inherit_without_scope_claim", "inherited_exclusion":"defer_to_specialty_without_rewriting",
    }
    return outcomes[fixture["main_delivery"]]


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    source = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == source["baseline"], "fixed base")
    check(review["g2"] == "open" and not review["formal_acceptance"] and not review["automatic_conversion"]
          and proposal["status"] == "proposed_not_applied", "candidate guard")
    check(review["asset_payloads_fetched"] == source["asset_payloads_fetched"] == 0, "no research payload")
    check(proposal["relation"] == "distinct_root_scope_with_bounded_shared_organism_function_and_behavior", "no root equivalence")
    edits, original, deferred = verify_tree(review, proposal)
    receipt_count = verify_sources(review, source, response_dir)
    prior = verify_prior(review)
    outcomes = {}
    for fixture in review["synthetic_fixtures"]:
        result = replay(fixture)
        check(result == fixture["expected"] and fixture["id"] not in outcomes, fixture["id"])
        outcomes[fixture["id"]] = result
    return {
        "result":"passed_first_level_A04_E01_scope_replay","baseline":review["baseline"],
        "reviewed_first_level_nodes":PAIR,"candidate_fields_replayed":edits,
        "original_first_level_duplicates":original,"duplicates_unchanged_in_projection":deferred,
        "first_level_equivalence":False,"fresh_publications":len(review["fresh_publications"]),
        "previous_cases_replayed":prior,"source_receipts":receipt_count,"synthetic_fixtures":outcomes,
        "asset_payloads_fetched":0,"patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional archived publisher responses")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
