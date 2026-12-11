"""Replay passive light and sound evidence boundaries without data loading."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.04.03", "E02.03.01.03"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_scope(review, proposal):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    rows = {record["row"]: record for record in map(json.loads, text.splitlines())}
    current = rows[97]
    check(current == review["baseline_mapping"] and [current["a"], current["e"]] == PAIR, "unchanged source")
    update, = proposal["changes"]
    check((update["registry"], update["row"], update["field"]) ==
          ("mapping_proposals", 97, "scope_condition"), "single scope change")
    check(update["before"] == current["scope_condition"] != update["after"], "exact precondition")
    staged = deepcopy(current)
    staged["scope_condition"] = update["after"]
    check({field for field in staged if staged[field] != current[field]} == {"scope_condition"}, "changed scope only")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "candidate state")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "no automatic use")

    candidate_tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(candidate_tree["g2"] == "open", "baseline gate")
    nodes = {node["node_id"]: node for node in candidate_tree["nodes"]}
    for key in PAIR:
        snapshot = proposal["baseline_leaf_values"][key]
        check(snapshot == {field: nodes[key][field] for field in snapshot}, key)
        check("污染等胁迫" in snapshot["candidate_definition"], "no unfounded chemical-only restriction")

    earlier = proposal["earlier_comparison"]
    check(proposal["neighbor_untouched"] == earlier["mapping"] == 96, "no previous environment edit")
    prior = json.loads(at_commit(commit, f"science_review/g2_batch{earlier['batch']}/review.json"))
    earlier_case = next(row for row in prior["metadata_cases"] if row["id"] == earlier["case"])
    check(prior["baseline_mapping"] == rows[96] and earlier_case["candidate_paths"] == [rows[96]["a"], rows[96]["e"]], "preserved comparator")
    return current, rows[96]


def verify_sources(review, evidence, environment):
    receipts = {source["id"]: source for source in evidence["sources"]}
    cases = {case["id"]: case for case in review["metadata_cases"]}
    check(len(receipts) == len(evidence["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique records")
    used = {key for key, item in receipts.items() if item["used"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "source bindings")
    for key, r in receipts.items():
        check(r["locator"] and r["observed"]["scope"], key)
        if r["used"]:
            check(r["http_status"] == 200 and r["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", r["sha256"]) is not None, key)
        else:
            check(r["http_status"] == 404 and r["error"], key)

    light = cases["GFZ_NIGHT_SKY_ATLAS_V11"]
    atlas = receipts["FALCHI_ATLAS_DATA_CANDIDATE"]["observed"]
    native = receipts["FALCHI_ATLAS_NATIVE"]["observed"]
    paper = receipts["FALCHI_ARTICLE"]["observed"]
    check(light["doi"] == atlas["doi"] == native["doi"] != paper["doi"] == light["paper_doi"], "atlas and paper IDs")
    check(light["version"] == atlas["version"] == "1.1", "archive version")
    check(atlas["registry_issued"] == "2016-01-01" and atlas["registry_record_created"] != atlas["registry_issued"], "publication and entry dates")
    check(atlas["output_role"] == "modeled_night_sky_radiance" and light["candidate_paths"] == [], "exposure only")
    sound = cases["NPS_GEOPHYSICAL_SOUND_PROFILE"]
    profile = receipts["NPS_SOUND_MODEL_NATIVE"]["observed"]
    check(sound["reference_profile"] == profile["reference_profile"] == "2217356", "actual profile reference")
    check(sound["doi"] is sound["version"] is profile["doi"] is profile["version"] is None, "profile only")
    check(sound["candidate_paths"] == [] and profile["output_role"] == "physical_acoustic_model_description", "no biological outcome attached")

    birds = cases["NESTWATCH_SENSORY_ASSOCIATION_V9"]
    dataset = receipts["NESTWATCH_SENSORY_DRYAD_DOI"]["observed"]
    dryad = receipts["NESTWATCH_SENSORY_DRYAD_NATIVE"]["observed"]
    article = receipts["NESTWATCH_SENSORY_NATIVE_PAPER"]["observed"]
    article_index = receipts["NESTWATCH_SENSORY_PAPER_CANDIDATE"]["observed"]
    check(birds["doi"] == dataset["doi"] == dryad["doi"] == article["data_doi"], "actual data release")
    check(birds["version"] == dataset["version"] == "9" and dataset["issued"][:10] == "2020-11-20", "release fields")
    check(birds["paper_doi"] == dataset["source_article_doi"] == article["doi"] == article_index["doi"] != dataset["doi"], "independent publication")
    check(article["evidence_role"] == "paired_citizen_science_and_existing_exposure_data", "passive pairing before inference")
    check(birds["candidate_paths"] == [environment["a"], environment["e"]] and birds["competing_paths"] == PAIR,
          "actual epistemic competition retained")
    check(all(value["causal_impact_verified"] is False for value in cases.values()), "no causal effects raised")
    return len(receipts), len(used)


def replay(cases):
    by_role = {
        "physical_exposure_only": "physical_context",
        "environment_and_observed_biology": "row96_candidate",
        "pollution_stress_observational_association": "row96_97_competition_no_causality",
        "documented_ecological_impact": "row97_candidate_only_within_documentation",
        "unlinked_fields": "hold_subject_link",
        "independent_biological_observation": "separate_biological_asset",
    }
    results = {}
    for case in cases:
        result = by_role[case["role"]] if case["fixed"] else "hold_fixed_asset"
        check(result == case["expected"], case["id"])
        results[case["id"]] = result
    check(len(results) == len(cases), "unique fixtures")
    return results


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    sources = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == sources["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "still candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "gate flags")
    check(review["asset_payloads_fetched"] == sources["asset_payloads_fetched"] == 0, "public metadata only")
    row, neighbor = verify_scope(review, proposal)
    n_sources, used = verify_sources(review, sources, neighbor)
    return {
        "result": "passed_passive_exposure_and_ecological_outcome_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 97, "relation": row["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_metadata_cases": len(review["metadata_cases"]),
        "fixed_data_release_cases": sum(bool(record["version"]) for record in review["metadata_cases"]),
        "independent_causal_effects_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": n_sources, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
