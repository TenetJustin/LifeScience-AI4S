"""Replay health-service use, reported access, and population outcomes."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A07.10.03", "E03.03.03.03"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(review, proposal):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    mappings = {row["row"]: row for row in map(json.loads, text.splitlines())}
    mapping = mappings[136]
    check(review["baseline_mapping"] == mapping and [mapping["a"], mapping["e"]] == PAIR, "preserved row 136")
    edit, = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 136, "scope_condition"), "limited edit")
    check(edit["before"] == mapping["scope_condition"] != edit["after"], "exact precondition")
    staged = deepcopy(mapping)
    staged[edit["field"]] = edit["after"]
    check({name for name in staged if staged[name] != mapping[name]} == {"scope_condition"}, "only scope")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "candidate")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "no conversion")
    check(151 in proposal["untouched_rows"] and 136 not in proposal["untouched_rows"], "disease distribution separate")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline gate")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    for key in PAIR:
        old = proposal["baseline_leaf_values"][key]
        check(old == {field: nodes[key][field] for field in old}, key)
    return mapping


def verify_evidence(review, evidence):
    receipts = {item["id"]: item for item in evidence["sources"]}
    cases = {item["id"]: item for item in review["metadata_cases"]}
    check(len(receipts) == len(evidence["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, row in receipts.items() if row["used"]}
    check(set.union(*(set(case["source_ids"]) for case in cases.values())) == used, "citation closure")
    for key, entry in receipts.items():
        check(entry["locator"] and entry["observed"]["scope"], key)
        if entry["used"]:
            check(entry["http_status"] == 200 and entry["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", entry["sha256"]) is not None, key)
        else:
            check(entry["http_status"] == 404 and entry["error"], key)

    activity = cases["NHS_HES_INPATIENT_ACTIVITY_2023_24"]
    provider = receipts["NHS_APC_ACT_2023_24"]["observed"]
    check(activity["release_label"] == provider["edition"] == "2023–24", "activity release")
    check(activity["date"] == provider["issued"] == "2024-09-26", "published date")
    check(set(provider["units"]) == {"finished_consultant_episode", "finished_admission_episode"}, "two episode units")
    check(activity["output_unit"] == "episodes_not_unique_patients" and activity["paths"] == PAIR, "event denominator")

    survey = cases["NHIS_FAMILY_UNMET_COST_2013_2018"]
    actual_report = receipts["NCHS_FAMILY_ACCESS_2013_2018_PUBLISHER"]["observed"]
    survey_ref = receipts["NCHS_FAMILY_ACCESS_2013_2018_DOI"]["observed"]
    check(survey["stable_doi"] == actual_report["doi"] == survey_ref["doi"], "actual publication DOI")
    check(survey["date"] == actual_report["issued"] == "2020-06-12" and actual_report["observed_survey_years"] == [2013, 2018], "calendar distinction")
    check(survey["output_unit"] == "family_survey_response" and survey["paths"] == PAIR, "family unit")
    check(actual_report["unit"] == "family_respondent_report_about_any_family_member", "no person denominator assumed")

    delayed = cases["DQS_DELAY_COST_TOPIC"]
    unmet = cases["DQS_NONRECEIPT_COST_TOPIC"]
    check(delayed["stable_doi"] == receipts["NCHS_DELAYED_CARE_DOI"]["observed"]["doi"], "delay registration")
    check(unmet["stable_doi"] == receipts["NCHS_UNMET_CARE_DOI"]["observed"]["doi"], "unmet registration")
    check(len({delayed["stable_doi"], unmet["stable_doi"], survey["stable_doi"]}) == 3, "distinct publication objects")
    check(delayed["output_unit"] is unmet["output_unit"] is None and
          delayed["fixed_publication"] is unmet["fixed_publication"] is False, "registered topics only")

    death = cases["ONS_REGISTERED_DEATHS_2023"]
    death_bulletin = receipts["ONS_DEATHS_2023"]["observed"]
    death_data = receipts["ONS_2023_DEATHS_EDITION"]["observed"]
    check(death["release_label"] == death_bulletin["edition"] == death_data["edition"] == "2023", "death edition")
    check(death["date"] == death_bulletin["bulletin_issued"] == "2024-10-10" !=
          death_data["edition_page_displayed_release_date"], "bulletin vs dataset page date")
    check(death["paths"] == [] and death["output_unit"] == "registered_death_population_rate", "population scope")
    avoid = cases["ONS_AVOIDABLE_MORTALITY_2023"]
    ob = receipts["ONS_AVOIDABLE_MORTALITY_2023"]["observed"]
    od = receipts["ONS_2023_AVOIDABLE_EDITION"]["observed"]
    check(avoid["release_label"] == ob["edition"] == od["edition"] == "2023", "avoidable mortality edition")
    check(avoid["date"] == ob["bulletin_issued"] == od["edition_page_displayed_release_date"], "release date")
    check(avoid["paths"] == [] and avoid["output_unit"] == "classified_causes_and_population_rates", "not a linked effect")
    check(all(case["verified_service_effect"] is False for case in cases.values()), "no causal direction")
    return len(receipts), len(used)


def replay(fixtures):
    results = {
        "service_episode_counts": "row136_use_with_event_denominator",
        "episodes_without_person_linkage": "no_unique_person_or_disease_rate",
        "family_access_report": "row136_access_family_only",
        "distinct_self_report_outcomes": "keep_access_outcomes_distinct",
        "cause_specific_population_rate": "row151_local_population_candidate",
        "population_indicator_only": "hold_service_effect_ascription",
        "service_linked_outcomes": "row136_outcome_candidate_without_causal_upgrade",
    }
    outcomes = {}
    for fixture in fixtures:
        outcome = results[fixture["role"]] if fixture["fixed"] else "hold_specific_release"
        check(outcome == fixture["expected"], fixture["id"])
        outcomes[fixture["id"]] = outcome
    check(len(outcomes) == len(fixtures), "unique replay cases")
    return outcomes


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "candidate state")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    mapping = replay_patch(review, proposal)
    sources, used = verify_evidence(review, evidence)
    return {
        "result": "passed_health_service_and_population_outcome_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 136, "relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_or_registered_scope_cases": len(review["metadata_cases"]),
        "fixed_publication_cases": sum(case["fixed_publication"] for case in review["metadata_cases"]),
        "service_effects_independently_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": sources, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
