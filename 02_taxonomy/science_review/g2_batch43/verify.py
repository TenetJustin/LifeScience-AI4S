"""Replay the limited A09 and E05 exclusions with non-engineering observations only."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
PAIR = ["A09","E05"]
FIELDS = {"candidate_definition","candidate_inclusion","candidate_exclusion"}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    result = subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )
    return json.loads(result)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_baseline(review, prop):
    base = review["baseline"]
    tree = at_commit(base, "02_taxonomy/m1/candidate_nodes.json")
    nodes = {node["node_id"]:node for node in tree["nodes"]}
    check(tree["g2"] == "open" and prop["affected_nodes"] == PAIR, "fixed tree")
    check([nodes[key]["parent_id"] for key in PAIR] == ["A-ROOT","E-ROOT"], "top-level paths")
    earlier = at_commit(base, prop["historical_scope_path"])
    earlier = [x for x in earlier["nodes"] if x["node_id"] in PAIR]
    check(earlier == prop["historical_scope_proposals"], "preserve earlier drafts")
    old = review["old_scope"]
    check(set(old) == set(PAIR), "exact root payloads")
    for record in earlier:
        code = record["node_id"]
        check(record["previous"] == old[code] == {f:nodes[code][f] for f in FIELDS}, "old values")
        check(old[code]["candidate_exclusion"] == old[code]["candidate_definition"], "underlying duplicate")
    written = set()
    projection = {key:dict(value) for key,value in old.items()}
    for edit in prop["changes"]:
        n = edit["node_id"]
        check(n in PAIR and n not in written and edit["field"] == "candidate_exclusion", "limited fields")
        check(edit["before"] == old[n]["candidate_exclusion"] != edit["after"], "exact antecedent")
        projection[n]["candidate_exclusion"] = edit["after"]
        check(all(word in edit["after"] for word in ["基准评测","自然","普通非生物流体"]), "evidenced exclusion conditions")
        written.add(n)
    check(written == set(PAIR) and all(projection[n][f] == old[n][f] for n in PAIR
                                    for f in ("candidate_definition","candidate_inclusion")), "definition and inclusion untouched")
    earlier_projection = at_commit(base, prop["prior_projection"])
    pending = set(earlier_projection["other_top_level_nodes_waiting"])
    check(earlier_projection["reviewed_candidate_node_count"] == 17 and set(PAIR) <= pending and len(pending) == 5,
          "prior reviewed context")
    check(prop["not_final_exclusion"] and not prop["positive_performance_scope_confirmed"], "partial scope only")
    return len(written), len(pending)


def verify_evidence(review, claims, response_dir):
    sources = {source["id"]:source for source in claims["sources"]}
    cases = {case["id"]:case for case in review["new_cases"]}
    check(len(sources) == len(claims["sources"]) == 5 and len(cases) == len(review["new_cases"]) == 2, "source and case counts")
    check(set(sources) == {ref for case in cases.values() for ref in case["source_ids"]}, "citation closure")
    unbound, = claims["unbound"]
    check(unbound["http_status"] == 200 and unbound["effective_url"] == "https://www.nist.gov/itl" and
          unbound["eligible_as_specific_benchmark"] is False and unbound["id"] not in sources, "exclude portal result")
    for source in [*sources.values(), unbound]:
        check(source["http_status"] == 200 and source["bytes"] > 0 and
              re.fullmatch("[a-f0-9]{64}", source["sha256"]), source["id"])
        if response_dir:
            body = (response_dir / f'{source["id"]}.raw').read_bytes()
            check(len(body) == source["bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"], source["id"])
    sc = cases["SCIPY_1_PAPER"]
    for ref in sc["source_ids"]:
        observed = sources[ref]["observed"]
        check(observed["doi"] == sc["doi"] == "10.1038/s41592-019-0686-2" and
              observed["issued"] == sc["issued"] == "2020-02-03" and
              observed["scope"] == "general_scientific_software", "actual general toolkit paper")
    ref = cases["IAPWS_WATER_VISCOSITY_R12_08"]
    release, nist, article = [sources[source_id]["observed"] for source_id in ref["source_ids"]]
    check(release["release_identifier"] == nist["related_release"] == "R12-08" and
          release["adoption_year"] == 2008 and release["editorial_change_year"] == 2012 and
          release["listing_release_date"] == "2018-05-29", "distinct standard adoption and listing events")
    check(nist["doi"] == article["doi"] == ref["doi"] == "10.1063/1.3088050" and
          nist["issued"] == article["issued"] == ref["issued"] == "2009-04-21" and
          release["technical_pdf_version_verified"] is False, "specific publication without downloading technical file")
    check(all(case["qualifies_as_life_engineering_performance"] is False and not case["candidate_lifescience_paths"]
              and case["underlying_asset_version"] is None for case in cases.values()), "limited negative facts")
    return len(sources), len(claims["unbound"])


def verify_historical(review):
    base = review["baseline"]
    cases = {case["id"]:case for case in review["prior_cases"]}
    history = at_commit(base, SCI + "g2_batch40/review.json")
    checked = set()
    for case in history["fresh_publications"]:
        if case["id"] not in cases:
            continue
        checked.add(case["id"])
        check(case["primary_root_candidates"] == cases[case["id"]]["expected_root_paths"], case["id"])
        if case["id"] == "ANIMALTRACK_JOURNAL_BENCHMARK":
            check(case["scientific_delivery"] == "independent_method_evaluation", "method result")
        else:
            check(case["scientific_delivery"] == "whole_animal_physiology", "natural physiology")
    previous = at_commit(base, SCI + "g2_batch41/review.json")
    bird, = [case for case in previous["current_cases"] if case["id"] == "WILD_BIRD_FARMLAND_WOODLAND_TRENDS"]
    checked.add(bird["id"])
    check(bird["scope_paths"] == cases[bird["id"]]["expected_root_paths"] and
          bird["main_evidence"] == "survey_derived_wild_population_indices", "natural ecological index")
    check(len(cases) == 3 and checked == cases.keys() and
          all(case["qualifies_as_life_engineering_performance"] is False for case in cases.values()),
          "historical roles remain separate")
    return len(cases)


def replay(example):
    if not example["fixed"]:
        return "hold_release_identity"
    outcomes = {
        "general_tool":"tool_reference_or_review_its_own_role",
        "independent_benchmark":"A10_E06_only_if_direct_life_science_method",
        "natural_observation":"review_natural_scientific_output",
        "purely_physical":"retain_nonlife_reference",
        "input_only":"retain_background_without_primary_path",
        "mixed_or_unknown":"hold_primary_classification",
    }
    return outcomes[example["observed_role"]]


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    sources = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == sources["baseline"], "fixed commit")
    check(review["g2"] == "open" and not review["formal_acceptance"] and
          review["automatic_conversion"] is proposal["automatic_conversion"] is False and
          proposal["status"] == "limited_negative_scope_proposal_not_applied", "open candidates")
    check(review["asset_payloads_fetched"] == sources["asset_payloads_fetched"] == review["positive_performance_cases"] == 0,
          "no life engineering positive and no data payload")
    fields, pending = verify_baseline(review, proposal)
    count, unbound = verify_evidence(review, sources, response_dir)
    prior = verify_historical(review)
    outcomes = {}
    for fixture in review["synthetic_fixtures"]:
        result = replay(fixture)
        check(result == fixture["expected"] and fixture["id"] not in outcomes, fixture["id"])
        outcomes[fixture["id"]] = result
    return {
        "result":"passed_limited_exclusion_replay","baseline":review["baseline"],"partial_nodes":PAIR,
        "candidate_exclusion_fields":fields,"new_full_scope_reviews":0,"top_level_nodes_remaining_open":pending,
        "fixed_reference_cases":len(review["new_cases"]),"historical_cases_replayed":prior,
        "source_receipts":count,"unbound_portal_responses":unbound,"synthetic_fixtures":outcomes,
        "positive_performance_cases":0,"asset_payloads_fetched":0,"patch_on_repository":"not_applied",
        "formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional cache of official responses")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
