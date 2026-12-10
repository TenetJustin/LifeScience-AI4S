"""Replay row 101 passive ecological evidence and its adjacent scopes."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.05.03", "E02.03.02.03"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, patch):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    rows = {item["row"]: item for item in map(json.loads, text.splitlines())}
    original = rows[101]
    check(original == review["baseline_mapping"] and [original["a"], original["e"]] == PAIR, "baseline mapping")
    edit, = patch["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 101, "scope_condition"), "one mapping field")
    check(edit["before"] == original["scope_condition"] != edit["after"], "stored preconditions")
    staged = deepcopy(original)
    staged["scope_condition"] = edit["after"]
    check({key for key in staged if staged[key] != original[key]} == {"scope_condition"}, "scope only")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "candidate scope")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "mapping guard")
    check({91, 99} <= set(patch["neighbors_untouched"]) and 101 not in patch["neighbors_untouched"], "adjacent scope")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    check(tree["g2"] == "open", "baseline open")
    for identifier in PAIR:
        old = patch["baseline_leaf_values"][identifier]
        check(old == {key: nodes[identifier][key] for key in old}, identifier)
    for item in patch["earlier_regression_cases"]:
        previous = json.loads(at_commit(commit, f"science_review/g2_batch{item['batch']}/review.json"))
        actual = next(case for case in previous.get("metadata_cases", previous.get("cases"))
                      if case["id"] == item["id"])
        if item["reference_row"] == 91:
            check(actual["candidate_paths"] == [rows[91]["a"], rows[91]["e"]], "occurrence path stays distinct")
        else:
            check(actual["role"] == "administrative_boundary_inventory" and actual["paths"] == [], "protection designation alone")
    return original


def verify_publication(review, evidence):
    sources = {item["id"]: item for item in evidence["sources"]}
    cases = {row["id"]: row for row in review["metadata_cases"]}
    check(len(sources) == len(evidence["sources"]), "unique sources")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {source["id"] for source in sources.values() if source["used"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "evidence traceability")
    for key, entry in sources.items():
        check(entry["locator"] and entry["observed"]["scope"], key)
        if entry["used"]:
            check(entry["http_status"] == 200 and entry["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", entry["sha256"]) is not None, key)
        else:
            check(entry["http_status"] in {403, 404} and entry["error"], key)

    flora = cases["GLONAF_PRODUCT_202_V3"]
    glo = sources["GLONAF_SPECIFIC_DOF"]["observed"]
    native = sources["GLONAF_SPECIFIC_ZEN"]["observed"]
    check(flora["doi"] == glo["doi"] == native["doi"], "fixed flora DOI")
    check(flora["product_version"] == native["product_version"] == glo["product_version"] == "2.02", "product")
    check(flora["repository_revision"] == native["repository_revision"] == "v3" and glo["version"] is None, "warehouse version")
    check(glo["status_provenance"] == "from_original_regional_inventory" and flora["paths"] == PAIR, "status role")
    monitoring = cases["LONGTERM_OBSERVED_FOREST_COVER_V1"]
    record = sources["LONGTERM_ESTABLISHMENT_ARCHIVE"]["observed"]
    datalumos = sources["LONGTERM_ESTABLISHMENT_NATIVE"]["observed"]
    check(monitoring["doi"] == record["doi"] == datalumos["doi"], "fixed monitoring archive")
    check(monitoring["version"] == record["version"] == datalumos["version"].lower(), "archive version")
    check(record["collected"] == "2001-01-01/2018-12-31" and record["issued"] == "2026", "observed period vs archive")
    check(monitoring["role"] == "passive_longitudinal_vegetation_observation" and monitoring["paths"] == PAIR, "monitoring role")

    association = cases["COVER_NATIVE_RICHNESS_ASSOCIATION_V1"]
    res = sources["PLANT_COVER_ARCHIVE_DOI"]["observed"]
    publisher = sources["PLANT_COVER_ARCHIVE_FIGSHARE"]["observed"]
    article = sources["PLANT_COVER_ARTICLE_EXACT"]["observed"]
    check(association["doi"] == res["doi"] == publisher["doi"] != article["doi"], "article versus dataset")
    check(association["paper_doi"] == article["doi"], "publication association")
    check(association["version"] == publisher["version"] == 1 and res["version"] == "1", "archive version")
    check(res["registry_issued"] == "2025-08-25" and
          res["registry_created"] == publisher["repository_published"][:10] == "2026-10-30", "date conflict retained")
    check(association["paths"] == PAIR, "association-only candidate")
    method = cases["IUCN_EICAT_FIRST_EDITION"]
    rule = sources["IUCN_EICAT_STANDARD_NATIVE"]["observed"]
    idx = sources["IUCN_EICAT_CROSSREF"]["observed"]
    check(method["doi"] == rule["doi"] == idx["doi"] and idx["type"] == "monograph", "standard publication")
    check(method["version"] == rule["edition"] == "first edition" and method["paths"] == [], "standard not an applied assessment")
    check(all(case["verified_impact_or_attribution"] is False for case in cases.values()), "no verified effect or attribution")
    return len(sources), len(used)


def replay(fixtures):
    decisions = {
        "occurrence": "independent_row91_distribution",
        "documented_naturalized_status": "row101_status_candidate_only",
        "passive_status_monitoring": "row101_monitoring_without_impact",
        "biotic_association": "row101_association_without_attribution",
        "documented_impact_evidence": "row101_impact_evidence_only_at_recorded_scope",
        "direct_conservation_outcome": "row99_separate_conservation_scope",
        "administrative_protection_context": "context_without_impact",
        "standard_only": "assessment_framework_only",
    }
    output = {}
    for case in fixtures:
        result = decisions[case["role"]] if case["fixed"] else "hold_release_identity"
        check(result == case["expected"], case["id"])
        output[case["id"]] = result
    check(len(output) == len(fixtures), "unique replay fixtures")
    return output


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "still candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    row = verify_patch(review, proposal)
    receipts, used = verify_publication(review, evidence)
    return {
        "result": "passed_alien_plant_status_observation_and_association_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 101, "relation": row["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "earlier_boundary_cases_replayed": len(proposal["earlier_regression_cases"]),
        "effects_or_causal_impacts_independently_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": receipts, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
