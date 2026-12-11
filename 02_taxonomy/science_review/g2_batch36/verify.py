"""Replay the fixed evidence and proposed row 151 boundary without network access."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A07.09.01", "E03.05.01.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_baseline(review, proposal):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    rows = {row["row"]: row for row in map(json.loads, text.splitlines())}
    mapping = rows[151]
    check(review["baseline_mapping"] == mapping and [mapping["a"], mapping["e"]] == PAIR, "fixed row 151")
    edit, = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 151, "scope_condition"), "one proposed field")
    check(edit["before"] == mapping["scope_condition"] != edit["after"], "exact before/after")
    staged = {**mapping, edit["field"]: edit["after"]}
    check({key for key in staged if staged[key] != mapping[key]} == {"scope_condition"}, "change limited to scope")
    check(staged["proposed_relation"] == "conditional_same_scope" and
          staged["status"] == "under_scientific_review", "candidate only")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "conversion guard")
    check(set(proposal["unchanged_neighbors"]) == {107, 136, 152, 153} <= rows.keys(), "neighbors held")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "fixed tree gate")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    for node_id, old in proposal["baseline_leaf_values"].items():
        check(old == {field: nodes[node_id][field] for field in old}, node_id)
    check(set(proposal["baseline_leaf_values"]) == set(PAIR), "both leaf nodes checked")

    old_prevalence = json.loads(at_commit(commit, "science_review/g2_batch10/review.json"))
    case, = [row for row in old_prevalence["cases"]
             if row["id"] == "S05-HCAP-ALL-CAUSE-COGNITIVE-PREVALENCE"]
    check(case["primary_paths"] == PAIR, "retain prior population prevalence candidate")
    old_service = json.loads(at_commit(commit, "science_review/g2_batch35/review.json"))
    case, = [row for row in old_service["metadata_cases"]
             if row["id"] == "NHS_HES_INPATIENT_ACTIVITY_2023_24"]
    check(case["paths"] == [rows[136]["a"], rows[136]["e"]] != PAIR, "retain distinct use of service")
    return staged["proposed_relation"]


def verify_evidence(review, evidence, html_dir):
    receipts = {source["id"]: source for source in evidence["sources"]}
    cases = {case["id"]: case for case in review["metadata_cases"]}
    check(len(receipts) == len(evidence["sources"]) == 7, "unique accepted source receipts")
    check(len(cases) == len(review["metadata_cases"]) == 3, "unique official works")
    used = {key for case in cases.values() for key in case["source_ids"]}
    check(used == receipts.keys(), "citation closure")
    for key, source in receipts.items():
        check(source["http_status"] == 200 and source["bytes"] > 0, key)
        check(re.fullmatch("[a-f0-9]{64}", source["sha256"]), key)
        check("text/html" in source["content_type"] and source["locator"] and len(source["anchors"]) >= 2, key)
        if html_dir:
            body = (html_dir / f"{key}.raw").read_bytes()
            check(len(body) == source["bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"], key)

    check(all(case["candidate_paths"] == PAIR and case["verified_payload"] is False for case in cases.values()),
          "local evidence only")
    check(all(case["link"] == receipts[case["source_ids"][0]]["requested_url"] for case in cases.values()),
          "publisher links")
    cancer = receipts["NHS_CANCER_2022_EDITION"]["observed"]
    release = cases["ENGLAND_CANCER_REGISTRATION_2022"]
    check(release["edition"] == cancer["edition"] == "England 2022", "England edition")
    check(release["issued"] == cancer["issued"] == "2024-10-17", "England issued")
    check(cancer["denominator_revision_disclosed"] is True and
          cancer["corrected_specific_table_payload_verified"] is False, "correction without corrected values")
    report = receipts["NCI_SEER_CSR_2018"]["observed"]
    release = cases["SEER_CSR_1975_2018_INCIDENCE_PREVALENCE"]
    check(release["edition"] == report["edition"] == "1975–2018" and
          release["issued"] == report["publication_month"] == "2021-04", "statistical archive")
    check(report["input_submission"] == "November 2020", "publication and submission dates distinguished")
    incidence = receipts["NCI_INCIDENCE_DEFINITION"]["observed"]
    prevalence = receipts["NCI_PREVALENCE_DEFINITION"]["observed"]
    check((incidence["counting_unit"], incidence["denominator"]) ==
          ("incident_primary_cancer_count", "population_at_risk_with_reference_period"), "incident cancer units")
    check((prevalence["counting_unit"], prevalence["denominator"]) ==
          ("living_persons_with_prior_diagnosis", "reference_population_on_defined_date"), "prevalence person units")
    qof = receipts["NHS_QOF_2023_24"]["observed"]
    methods = receipts["NHS_QOF_ANNEX_2023_24"]["observed"]
    release = cases["NHS_QOF_REGISTERED_PREVALENCE_2023_24"]
    check(release["edition"] == qof["edition"] == methods["edition"] == "2023–24" and
          release["issued"] == qof["issued"] == "2024-08-29", "registry publication edition")
    check((methods["counting_unit"], methods["denominator"]) ==
          ("people_listed_on_condition_register", "gp_practice_registered_lists"), "practice versus residence")
    return len(receipts)


def adjudicate_fixture(fixture):
    if not fixture["fixed"]:
        return "hold_release_identity"
    unit = fixture["unit"]
    if unit == "care_episode":
        return "row136_not_population_rate"
    denominator = fixture["denominator"]
    if denominator is None:
        return "count_only_no_population_rate"
    if fixture.get("denominator_changed", False):
        return "check_denominator_before_change_claim"

    unit_requirements = {
        "cancer_diagnosis": ("at_risk_population", "diagnosis_period", "row151_incidence_case_unit"),
        "living_person_with_diagnosis_history": (
            "reference_population", "reference_date", "row151_prevalence_person_unit",
        ),
        "condition_register_person": (
            "gp_practice_list", "register_reference_period", "row151_registered_population_only",
        ),
    }
    expected_denominator, expected_time, result = unit_requirements[unit]
    if denominator != expected_denominator:
        return "hold_nonconcordant_population_frame"
    if fixture["time_basis"] != expected_time:
        return "hold_nonconcordant_time_basis"
    return result


def run(html_dir):
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "shared fixed commit")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "open gate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "release guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "no content payload")
    relation = verify_baseline(review, proposal)
    sources = verify_evidence(review, evidence, html_dir)
    outcomes = {}
    for fixture in review["synthetic_fixtures"]:
        result = adjudicate_fixture(fixture)
        check(result == fixture["expected"] and fixture["id"] not in outcomes, fixture["id"])
        outcomes[fixture["id"]] = result
    return {
        "result": "passed_population_incidence_prevalence_boundary_replay",
        "baseline": review["baseline"],
        "mapping_row": 151,
        "relation": relation,
        "candidate_fields_replayed": 1,
        "previous_cases_replayed": 2,
        "patch_on_repository": "not_applied",
        "published_scope_cases": len(review["metadata_cases"]),
        "source_receipts": sources,
        "synthetic_fixtures": outcomes,
        "asset_payloads_fetched": 0,
        "formal_acceptance": False,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html-dir", type=Path, help="optional locally saved official HTML response bodies")
    print(json.dumps(run(parser.parse_args().html_dir), ensure_ascii=False, indent=2))
