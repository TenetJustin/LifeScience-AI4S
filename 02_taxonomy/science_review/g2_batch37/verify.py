"""Replay the specialty-parent and population-statistics adjudication offline."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SPECIALTY = ["A07.06.01", "E03.02.03.01"]
POPULATION = ["A07.09.01", "E03.05.01.01"]
PARENTS = ["A07.06", "E03.02.03"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{path}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_baseline(review, proposal):
    commit = review["baseline"]
    mappings = {row["row"]: row for row in map(json.loads, at_commit(
        commit, "science_review/mapping_proposals.jsonl").splitlines())}
    row = mappings[121]
    check(row == review["baseline_mapping"] and [row["a"], row["e"]] == SPECIALTY, "mapping 121 baseline")
    check(row["base_relation"] == "overlaps" and row["proposed_relation"] == "conditional_same_scope", "review status")
    check(row["status"] == "under_scientific_review" and
          row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False, "scope guard")
    edit, = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 121, "scope_condition"), "one proposed field")
    check(edit["before"] == row["scope_condition"] != edit["after"], "strict prior")
    staged_row = {**row, edit["field"]: edit["after"]}
    check({key for key in row if row[key] != staged_row[key]} == {"scope_condition"}, "row changes only scope")
    check(set(proposal["fixed_neighbor_rows"]) == {111, 122, 123, 151} <= mappings.keys(), "neighbor references")
    check([mappings[151]["a"], mappings[151]["e"]] == POPULATION, "population reference")

    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "open G2 on pinned tree")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    snapshots = review["baseline_node_fields"]
    check(set(snapshots) == {*SPECIALTY, *PARENTS, "A07", "E03.02", "E03"}, "leaf and ancestor snapshots")
    for node_id, snapshot in snapshots.items():
        check(snapshot == {field: nodes[node_id][field] for field in snapshot}, node_id)
    check([nodes[leaf]["parent_id"] for leaf in SPECIALTY] == PARENTS, "current parent relation")
    for a, e in [("A07.06.02", "E03.02.03.02"), ("A07.06.03", "E03.02.03.03")]:
        check([nodes[a]["parent_id"], nodes[e]["parent_id"]] == PARENTS, "adjacent stage leaves")

    prior_path = "science_review/g2_batch8/proposed_edits.json"
    prior_proposal = json.loads(at_commit(commit, prior_path))
    pending = [edit for edit in prior_proposal["changes"] if edit["id"] in PARENTS]
    declared = proposal["requires_existing_proposal"]
    check(declared["path"] == f"02_taxonomy/{prior_path}" and declared["parent_fields"] == pending, "reuse exact proposal")
    check(len(pending) == 6 and prior_proposal["status"] == "proposed_not_applied", "six prior candidate fields")
    for edit in pending:
        field, = edit["field"]
        check(nodes[edit["id"]][field] == edit["before"] != edit["after"], "parent candidate precondition")
    prior_cases = json.loads(at_commit(commit, "science_review/g2_batch8/review.json"))
    prior, = [case for case in prior_cases["cases"] if case["id"] == "S06-REPRODUCTIVE-NONSTAGE-FIXTURE"]
    check(prior["kind"] == "synthetic_boundary_fixture" and prior["primary_paths"] == SPECIALTY, "earlier gap")
    later = json.loads(at_commit(commit, "science_review/g2_batch36/verification.json"))
    check(later["mapping_row"] == 151 and later["g2"] == "open" and
          proposal["related_candidate_reference"] == {"row": 151, "batch": "g2_batch36", "apply": False}, "prior row 151")
    return row["proposed_relation"], len(pending)


def classify(fixture):
    if not fixture["fixed"]:
        return "hold_release_identity"
    direct = fixture["direct"]
    if direct == "coequal":
        return "hold_primary_classification"
    if direct == "population_prevalence":
        return "row151_primary_row121_reference" if fixture["specialty"] else "row151_population_only"
    if direct == "normal_physiology":
        return "no_121_medical_path"
    if direct != "clinical_outcome" or not fixture["specialty"]:
        return "keep_organ_path"
    if fixture["stage_role"] == "direct":
        return "row121_maternal_scope"
    return "row121_specialty_even_without_age_specific_question"


def evidence_cases(review, evidence, response_dir):
    sources = {entry["id"]: entry for entry in evidence["sources"]}
    check(len(sources) == len(evidence["sources"]) == 6, "accepted source identity")
    cases = {case["id"]: case for case in review["cases"]}
    check(len(cases) == len(review["cases"]) == 4, "publication and program identities")
    check({key for case in cases.values() for key in case["source_ids"]} == sources.keys(), "citation closure")
    for key, receipt in sources.items():
        check(receipt["http_status"] == 200 and receipt["bytes"] > 0 and receipt["locator"], key)
        check(re.fullmatch("[a-f0-9]{64}", receipt["sha256"]) and len(receipt["anchors"]) >= 2, key)
        if response_dir:
            body = (response_dir / f"{key}.raw").read_bytes()
            check(len(body) == receipt["bytes"] and hashlib.sha256(body).hexdigest() == receipt["sha256"], key)
    for case in cases.values():
        check(case["source_link"] == sources[case["source_ids"][0]]["requested_url"], "original citations")
        check(case["payload_verified"] is False and case["underlying_dataset_version"] is None, "no implied dataset")

    article = cases["ENDOMETRIOSIS_CLINIC_OUTCOMES_2011"]
    abstract = sources["ENDOMETRIOSIS_AUTHOR_ABSTRACT"]["observed"]
    registry = sources["ENDOMETRIOSIS_DOI_REGISTRY"]["observed"]
    check(abstract["publication_doi"] == registry["publication_doi"] == "10.1016/j.fertnstert.2011.05.090", "DOI")
    check(article["issued"] == abstract["issue_month"] == registry["issue_month"] == "2011-08" !=
          abstract["first_publication"] and abstract["issue"] == "96(2)", "issue and first publication")
    check(abstract["design"] == "noninterventional_multicenter_cross_sectional" and
          abstract["outputs"] == ["diagnostic_delay","disease_associated_quality_of_life","work_productivity"], "direct results")
    check(article["stage_role"] == "eligibility_only" and article["candidate_primary_paths"] == SPECIALTY and
          article["cross_references"] == [], "specialty outcome despite enrollment stage")

    nchs = cases["NCHS_INFERTILITY_2015_19"]
    nhsr = sources["CDC_NHSR202"]["observed"]
    doi = sources["CDC_NHSR202_DOI"]
    check(nchs["issued"] == nhsr["issued"] == "2024-04-24" and nhsr["survey_years"] == [2015, 2019] and
          nhsr["series_number"] == 202, "NCHS distinct input and report identities")
    check(doi["effective_url"] == sources["CDC_NHSR202"]["effective_url"] and
          doi["observed"]["doi"] == "10.15620/cdc/147886", "DOI target")

    who = cases["WHO_INFERTILITY_1990_2021"]
    original = sources["WHO_PREVALENCE_1990_2021"]["observed"]
    check(who["issued"] == original["issued"] == "2023-04-03" and original["source_study_years"] == [1990, 2021] and
          original["isbn"] == "9789240068315", "WHO publication ISBN and input window")
    for case in (nchs, who):
        check(case["purpose"] == "population_prevalence" and case["candidate_primary_paths"] == POPULATION and
              case["cross_references"] == SPECIALTY, "denominator-first delivery")
    program = cases["NSFG_GENERAL_PROGRAM"]
    check(program["issued"] is program["edition"] is None and not program["candidate_primary_paths"] and
          not sources["CDC_NSFG_SCOPE"]["observed"]["fixed_dataset_verified"], "program is unbound")
    attempt, = evidence["access_attempts"]
    check(not attempt["used"] and attempt["error"] and attempt["fallback"] in sources, "publisher failure and archive")
    return len(sources), len(cases)


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed commit")
    check(review["g2"] == "open" and not review["formal_acceptance"] and not review["automatic_conversion"], "guards")
    check(proposal["status"] == "proposed_not_applied" and
          review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata scope")
    relation, dependencies = verify_baseline(review, proposal)
    sources, cases = evidence_cases(review, evidence, response_dir)
    fixtures = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture)
        check(result == fixture["expected"] and fixture["id"] not in fixtures, fixture["id"])
        fixtures[fixture["id"]] = result
    return {
        "result":"passed_reproductive_specialty_and_prevalence_boundary_replay",
        "baseline":review["baseline"],"mapping_row":121,"relation":relation,
        "new_candidate_fields":len(proposal["changes"]),"unchanged_parent_field_dependencies":dependencies,
        "cases":cases,"fixed_publications":3,"program_only":1,"source_receipts":sources,
        "recorded_publisher_access_failures":len(evidence["access_attempts"]),
        "synthetic_fixtures":fixtures,"asset_payloads_fetched":0,
        "patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional official cached HTML/JSON response bodies")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
