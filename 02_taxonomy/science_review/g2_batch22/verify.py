"""Replay row 99 and the publication and endpoint boundaries."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.05.01", "E02.03.02.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{path}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def review_patch(review, proposal):
    baseline = review["baseline"]
    rows = at_commit(baseline, "science_review/mapping_proposals.jsonl").splitlines()
    mapping = next(row for row in map(json.loads, rows) if row["row"] == 99)
    check(mapping == review["original_mapping"], "mapping snapshot")
    check([mapping["a"], mapping["e"]] == PAIR, "candidate nodes")
    change, = proposal["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 99, "scope_condition"), "candidate scope only")
    check(change["before"] == mapping["scope_condition"] != change["after"], "field preconditions")
    staged = deepcopy(mapping)
    staged[change["field"]] = change["after"]
    check({key for key in staged if staged[key] != mapping[key]} == {"scope_condition"}, "field mutation only")
    check(staged["proposed_relation"] == "conditional_same_scope" and
          staged["status"] == "under_scientific_review", "prior scientific status")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "mapping guards")
    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "upstream G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for key in PAIR:
        recorded = proposal["baseline_leaf_values"][key]
        check(recorded == {field: nodes[key][field] for field in recorded}, key)
    prior = proposal["prior_contribution"]
    existing = json.loads(at_commit(baseline, f"science_review/g2_batch{prior['batch']}/review.json"))
    example = next(row for row in existing["synthetic_fixtures"] if row["id"] == "FIXED_PROTECTION_RESPONSE")
    check(example["expected"] == PAIR and prior["mapping"] == 98 and prior["same_field"] is False, "previous batch role")
    return mapping


def verify_cases(review, evidence):
    cases = {row["id"]: row for row in review["cases"]}
    check(len(cases) == len(review["cases"]), "unique real cases")
    sources = {row["id"]: row for row in evidence["sources"]}
    check(len(sources) == len(evidence["sources"]), "unique receipts")
    used = {key for key, row in sources.items() if row["used"]}
    check(set.union(*(set(case["source_ids"]) for case in cases.values())) == used, "source usage")
    for key, source in sources.items():
        check(bool(source["locator"]) and bool(source["observed"]["scope"]), key)
        if source["used"]:
            check(source["http_status"] == 200 and source["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", source["sha256"]) is not None, key)
        else:
            check(source["http_status"] in {403, 404} and source["error"], key)

    sample = cases["GRAY_PROTECTED_SITE_COMPARISON"]
    gray_receipt = sources["GRAY_DATA_DOI"]["observed"]
    check(sample["asset"]["doi"] == gray_receipt["doi"] != sample["supporting_paper_doi"], "study dataset is distinct")
    check(sample["asset"]["published_year"] == gray_receipt["publication_year"] == 2015 and
          sample["paper_year"] == 2016, "study dataset chronology")
    check(sample["asset"]["version_number"] is gray_receipt["version_number"] is None, "no invented version")
    check(gray_receipt["parent_input_label"] == "PREDICTS November 2014" and
          gray_receipt["designation_input_label"] == "WDPA July 2014", "lookup dates")
    check(sample["paths"] == PAIR and sample["observational_unit"] == "terrestrial_survey_site", "site-level role")
    parent = cases["PREDICTS_RELEASE_2016"]
    parent_receipt = sources["NATURAL_PREDICTS_DOI"]["observed"]
    check(parent["asset"]["doi"] == parent_receipt["doi"] != sample["asset"]["doi"], "nonidentical comparison collections")
    check(parent["asset"]["superseded"] is parent_receipt["superseded"] is True, "archive state")
    check(parent_receipt["edition_label"] != gray_receipt["parent_input_label"], "no temporal substitution")

    pad = cases["PAD_US_4"]
    designation = sources["PADUS4_DOI"]["observed"]
    check(pad["asset"]["doi"] == designation["doi"] and pad["asset"]["version_number"] == "4", "PAD-US")
    check(designation["version_number"] is None and designation["title"].endswith(" 4"), "PAD-US version source")
    check(pad["endpoint"] == "designation_management_and_territorial_coverage", "inventory role")
    thpi = cases["THPI_V2"]
    pressure = sources["THPI_DATACITE"]["observed"]
    check(thpi["asset"]["doi"] == pressure["doi"] and thpi["asset"]["version_number"] == pressure["version_number"] == "2", "THPI version")
    check(thpi["endpoint"] == "estimated_human_pressure_change", "pressure proxy endpoint")
    article = cases["GELDMANN_PROTECTION_PRESSURE_ARTICLE"]
    repository = sources["GELDMANN_DATA_DOI"]["observed"]
    check(article["asset"] is None and article["institutional_article_doi"] == repository["doi"], "no inferred data release")
    check(repository["resource_type"] == "JournalArticle", "repository relation")
    check(thpi["asset"]["doi"] != article["institutional_article_doi"] != article["supporting_paper_doi"], "different publication IDs")
    check(all(not item["causal_effect_verified"] for item in cases.values()), "causal claims prohibited")
    check(all(item["paths"] == [] for item in cases.values() if item is not sample), "metadata comparison limits")
    return len(sources), len(used)


def replay(fixtures):
    results = {}
    for case in fixtures:
        value = PAIR if case["fixed_asset"] and case["role"] == "direct_protection_evaluation" else []
        check(value == case["expected"], case["id"])
        results[case["id"]] = value
    check(len(results) == len(fixtures), "unique synthetic cases")
    return results


def run():
    review = read("review.json")
    patch = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == evidence["baseline"], "fixed baseline")
    check(patch["status"] == "proposed_not_applied" and review["g2"] == "open", "candidate only")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "review limits")
    mapping = review_patch(review, patch)
    sources, used = verify_cases(review, evidence)
    return {
        "result": "passed_protection_scope_identity_and_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 99, "relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["cases"]), "independent_release_scope_positive_cases": 1,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": sources, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
