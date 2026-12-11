"""Replay row 62's observation units, ancestor scope, and neighboring purposes."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
LEAVES = ["A04.03.01", "E01.08.02.01"]
PARENTS = ["A04.03", "E01.08.02"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_baseline(review, proposal):
    base = review["baseline"]
    path = "02_taxonomy/science_review/"
    records = at_commit(base, path + "mapping_proposals.jsonl").splitlines()
    mappings = {row["row"]: row for row in map(json.loads, records)}
    row = mappings[62]
    check(row == review["baseline_mapping"] and [row["a"], row["e"]] == LEAVES, "row identity")
    check(row["proposed_relation"] == "conditional_same_scope" and row["status"] == "under_scientific_review", "candidate")
    check(row["exact_match_authorized"] is row["usable_for_automatic_conversion"] is False, "conversion guard")
    check(set(proposal["untouched_neighbors"]) == {63, 64, 89, 91, 96, 98} <= mappings.keys(), "fixed neighbors")
    edit, *node_edits = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 62, "scope_condition"), "mapping edit isolated")
    check(edit["before"] == row["scope_condition"] != edit["after"], "exact baseline")
    staged = {**row, edit["field"]: edit["after"]}
    check({field for field in row if row[field] != staged[field]} == {"scope_condition"}, "only conditional field")

    prev = json.loads(at_commit(base, path + "g2_batch34/proposed_edits.json"))
    preview = json.loads(at_commit(base, path + "mapping_scope_preview_next/preview.json"))
    old_preview, = [mapping for mapping in preview["mappings"] if mapping["row"] == 62]
    ref = proposal["predecessor_preview"]
    check(prev["changes"][0]["after"] == old_preview["preview_scope"] == ref["exact_scope"] != edit["after"],
          "one successor for prior proposal")
    scope = json.loads(at_commit(base, path + "proposal_scope.json"))
    e_parent, = [node for node in scope["nodes"] if node["node_id"] == PARENTS[1]]
    check(e_parent["proposed"] == proposal["earlier_e_parent_proposal"]["exact_fields"], "retain prior parent draft")
    check("生物个体" in e_parent["proposed"]["candidate_definition"], "prior parent risk")
    challenge = json.loads(at_commit(base, "11_validation/audit_reports/node_science_preflight_next/challenges.json"))
    check(any(item.get("mapping_number") == 62 for group in challenge.values() if isinstance(group, list)
              for item in group if isinstance(item, dict)), "registered 14.03 challenge")

    tree = json.loads(at_commit(base, "02_taxonomy/m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline includes open gate")
    nodes = {x["node_id"]: x for x in tree["nodes"]}
    old = review["baseline_nodes"]
    check(set(old) == {*LEAVES, *PARENTS}, "both tracks")
    for node, values in old.items():
        check(values == {field: nodes[node][field] for field in values}, node)
    check([nodes[node]["parent_id"] for node in LEAVES] == PARENTS, "baseline parent edges")
    check([nodes[mappings[64][k]]["parent_id"] for k in ("a", "e")] == PARENTS, "communication siblings")
    check([nodes[mappings[63][k]]["parent_id"] for k in ("a", "e")] == PARENTS, "learning siblings")
    check(proposal["apply_as_group"] and len(node_edits) == 9, "parent interventions are linked to leaf proposals")
    applied = {k: dict(v) for k, v in old.items()}
    for change in node_edits:
        node, field = change["id"], change["field"]
        check(change["registry"] == "m1_candidate_nodes" and applied[node][field] == change["before"] != change["after"],
              f"{node}.{field}")
        applied[node][field] = change["after"]
    for leaf, parent in zip(LEAVES, PARENTS):
        check("行动组" in applied[parent]["candidate_inclusion"] and
              "行动组" in applied[leaf]["candidate_definition"], "bounded groups admitted by both levels")
        check("个体" in applied[leaf]["candidate_inclusion"] and
              "事件" in applied[leaf]["candidate_inclusion"] and
              "生态种群移动量" in applied[leaf]["candidate_exclusion"], "separate units and population exclusion")
    check("行动组" in applied[PARENTS[1]]["candidate_definition"] and
          applied[PARENTS[1]]["candidate_exclusion"] == old[PARENTS[1]]["candidate_exclusion"], "E parent exact merge scope")
    return len(node_edits)


def verify_sources(review, evidence, response_dir):
    sources = {source["id"]: source for source in evidence["fresh_sources"]}
    new = {case["id"]: case for case in review["new_publications"]}
    check(len(sources) == len(evidence["fresh_sources"]) == 4 and len(new) == len(review["new_publications"]) == 3, "distinct evidence")
    check(set(sources) == {ref for case in new.values() for ref in case["source_ids"]}, "citation closure")
    for source_id, source in sources.items():
        check(source["http_status"] == 200 and source["bytes"] > 0 and source["locator"]
              and re.fullmatch("[a-f0-9]{64}",source["sha256"]), source_id)
        if response_dir:
            body = (response_dir/f"{source_id}.raw").read_bytes()
            check(len(body) == source["bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"], source_id)
    for case in new.values():
        observed = [sources[ref]["observed"] for ref in case["source_ids"]]
        check(all(source["doi"] == case["doi"] for source in observed), case["id"])
        registration = observed[-1]
        year, month, day = registration["issued"]
        check(case["issued"] == f"{year:04d}-{month:02d}-{day:02d}" and
              case["edition"].startswith(f'{registration["volume"]}({registration["issue"]})'), "publication identity")
        check(case["paths"] == LEAVES and case["underlying_record_version"] is None and
              case["asset_payload_verified"] is False, "paper-supported scope only")
    group = new["STARLING_GROUP_EVENT_SEQUENCES_2019"]
    turns = new["STARLING_NATURAL_TURNS_2015"]
    individual = new["STARLING_INDIVIDUAL_MOTION_2013"]
    check(group["event_unit"] == "bounded_flock_event" and group["reported_event_sequence"] and
          group["individual_continuity_at_publication_level"] is False, "bounded event alone")
    check(turns["event_unit"] == "group_event_and_individual_trajectory" and
          turns["individual_continuity_at_publication_level"] is True, "independent linked trajectories during events")
    check(individual["event_unit"] == "individual_motion_relative_to_flock" and
          individual["individual_continuity_at_publication_level"] is None, "reference frame does not determine research unit")
    check(sources[group["source_ids"][1]]["observed"]["article_number"] == "10", "group article")
    return len(sources)


def verify_prior(review, evidence):
    root = evidence["previous_source_set"].rsplit("/",1)[0]
    prior = json.loads(at_commit(review["baseline"], root + "/review.json"))
    previous = {case["id"]: case for case in prior["metadata_cases"]}
    recorded = json.loads(at_commit(review["baseline"], evidence["previous_source_set"]))
    receipt_ids = {receipt["id"] for receipt in recorded["sources"]}
    seen = {}
    for card in review["previous_cases"]:
        earlier = previous[card["id"]]
        check(not earlier["individual_trajectory_verified"] and not earlier["population_flow_verified"], card["id"])
        check(set(earlier["source_ids"]) <= receipt_ids, "retained earlier receipts")
        seen[card["id"]] = card
    check(not seen["GOOSE_GROUP_FLIGHT_ARCHIVE_V6"]["paths"], "exact pairing stays open")
    check(seen["GOOSE_CALLS_ARCHIVE_V2"]["paths"] == previous["GOOSE_CALLS_ARCHIVE_V2"]["paths"], "sibling retained")
    check(not seen["USGS_MIGRATION_MAPS_VOLUME5"]["paths"] and not seen["ROE_MOVEMENT_REPOSITORY_1_4"]["paths"],
          "spatial aggregate and unspecified repeat tracking remain separate")
    return len(seen)


def classify(fixture):
    if not fixture["fixed"]:
        return "hold_release"
    direct = fixture["direct"]
    alternate = {
        "communication":"row64_primary", "choice":"row63_primary", "population_change":"row89_population_scope",
        "regional_aggregate":"evaluate_spatial_neighbors_no_trajectory",
    }
    if direct in alternate:
        return alternate[direct]
    unit = fixture["unit"]
    if unit == "individual_track":
        return "row62_individual_track_candidate" if fixture["identity_link"] else "hold_trajectory_identity"
    if not fixture["bounded_event"]:
        return "hold_action_boundary"
    if unit == "two_levels" and fixture["identity_link"]:
        return "row62_retain_two_observation_units"
    if unit == "group_sequence" and not fixture["identity_link"]:
        return "hold_group_continuity_keep_events"
    return "row62_group_event_candidate"


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed commit")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied" and
          review["formal_acceptance"] is review["automatic_conversion"] is False, "preserved gate and candidates")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    node_changes = verify_baseline(review, proposal)
    sources = verify_sources(review, evidence, response_dir)
    prior_cases = verify_prior(review, evidence)
    outcomes = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture)
        check(result == fixture["expected"] and fixture["id"] not in outcomes, fixture["id"])
        outcomes[fixture["id"]] = result
    return {
        "result":"passed_bounded_group_event_and_individual_motion_replay","baseline":review["baseline"],
        "mapping_row":62,"new_publication_cases":len(review["new_publications"]),"earlier_cases_replayed":prior_cases,
        "paired_candidate_node_fields":node_changes,"mapping_scope_fields":1,"fresh_source_receipts":sources,
        "synthetic_fixtures":outcomes,"asset_payloads_fetched":0,
        "patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional original publisher response cache")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
