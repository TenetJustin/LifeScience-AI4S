"""Replay row 100 recovery boundaries against fixed baseline evidence."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.05.02", "E02.03.02.02"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{path}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, proposal):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    mappings = {record["row"]: record for record in map(json.loads, text.splitlines())}
    original = mappings[100]
    check(original == review["baseline_mapping"] and [original["a"], original["e"]] == PAIR, "mapping snapshot")
    edit, = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 100, "scope_condition"), "scope field only")
    check(edit["before"] == original["scope_condition"] != edit["after"], "exact precondition")
    preview = deepcopy(original)
    preview["scope_condition"] = edit["after"]
    check({key for key in preview if preview[key] != original[key]} == {"scope_condition"}, "one changed field")
    check(preview["proposed_relation"] == "conditional_same_scope" and preview["status"] == "under_scientific_review", "candidate range")
    check(preview["usable_for_automatic_conversion"] is preview["exact_match_authorized"] is False, "no cross-track conversion")
    check(all(row in mappings and row != 100 for row in proposal["neighboring_rows_unchanged"]), "unchanged neighbor")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline gate")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    for key in PAIR:
        snapshot = proposal["baseline_leaf_values"][key]
        check(snapshot == {field: nodes[key][field] for field in snapshot}, key)
    previous = proposal["prior_records"]
    batch25 = json.loads(at_commit(commit, f"science_review/g2_batch{previous['batch']}/review.json"))
    old_salish = next(row for row in batch25["metadata_cases"] if row["id"] == previous["case"])
    check(batch25["mapping"] == previous["mapping"] == 96 and previous["same_field"] is False, "prior adjacent review")
    check(old_salish["competition"] == PAIR, "existing competition preserved")
    return original, mappings, old_salish


def verify_records(review, evidence, mappings, previous_salish):
    sources = {row["id"]: row for row in evidence["sources"]}
    cases = {row["id"]: row for row in review["metadata_cases"]}
    check(len(sources) == len(evidence["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, source in sources.items() if source["use_for_adjudication"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "all adjudication sources cited")
    for key, source in sources.items():
        check(source["locator"] and source["observed"]["scope"], key)
        if source["use_for_adjudication"]:
            check(source["http_status"] == 200 and source["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", source["sha256"]) is not None, key)
        elif key == "FOREST_COMPARISON_DRYAD":
            check(source["http_status"] is None and "timed out" in source["error"], "observed archive timeout")
        else:
            check(source["http_status"] == 403 and source["error"], key)

    pine = cases["YELLOWSTONE_PINE_REVISITS"]
    release = sources["YELLOWSTONE_OBSERVATION_DOI"]["observed"]
    check(pine["doi"] == release["doi"] and pine["version"] == release["version"] == "1", "natural plot release")
    check(pine["article_doi"] == release["related_article_doi"] != pine["doi"], "separate scientific publication")
    check(release["relative_years_since_disturbance"] == [11, 24] and release["unit"] == "repeat_measurement_of_permanent_forest_plots", "natural revisits")
    check(pine["assessment"] == "natural_trajectory_candidate_with_reference_limits" and pine["target_scope"] == PAIR, "trajectory-only role")
    aspen = cases["YELLOWSTONE_ASPEN_1996_2014"]
    archive = sources["YELLOWSTONE_ASPEN_DOI"]["observed"]
    check(aspen["doi"] == archive["doi"] != pine["doi"], "separate species archive")
    check(aspen["version"] == archive["package_id"] == "edi.206.1" and archive["structured_version"] is None, "repository version source")
    check(archive["observed_period"] == "1996–2014", "species observation coverage label")
    check(aspen["target_scope"] == [mappings[91]["a"], mappings[91]["e"]], "species competitor")
    synthesis = cases["TROPICAL_FOREST_RECOVERY_REFERENCE_SYNTHESIS"]
    synthesis_data = sources["FOREST_COMPARISON_DOI"]["observed"]
    synthesis_paper = sources["FOREST_COMPARISON_ARTICLE_BIB"]["observed"]
    check(synthesis["doi"] == synthesis_data["doi"] != synthesis_paper["doi"], "reference synthesis deposit")
    check(synthesis["version"] == synthesis_data["version"] == "1" and synthesis["target_scope"] == PAIR, "fixed meta-analysis")
    check(synthesis["article_doi"] == synthesis_data["related_article_doi"] == synthesis_paper["doi"], "bibliographic match")
    check(int(synthesis_data["issued"][:4]) != synthesis_paper["published_year"], "deposit and publication dates")
    salish = cases["SALISH_V1_OVERLAP"]
    check(salish["doi"] == sources["SALISH_SPECIFIC_RECHECK"]["observed"]["doi"] == previous_salish["doi"], "same old release")
    check(salish["version"] == previous_salish["version"] == "v1", "same old version")
    check(salish["competes_with"] == previous_salish["candidate_paths"] and salish["target_scope"] == previous_salish["competition"], "same two candidate roles")
    wetland = cases["EPA_WETLAND_2021_CYCLE"]
    check(wetland["doi"] is None and wetland["target_scope"] == [], "cycle not independent dataset")
    check(wetland["version"] == "2021 survey cycle" and all(sources[key]["observed"]["cycle_label"] == "2021" for key in wetland["source_ids"]), "observed report cycle")
    check(all(row["formal_recovery_effect"] is False for row in cases.values()), "no effect elevated")
    return len(sources), len(used)


def replay(fixtures):
    routes = {
        "natural_observed_trajectory": "trajectory_candidate_no_return_claim",
        "documented_reference_comparison": "local_recovery_comparison_candidate",
        "management_label_only": "hold_management_effect",
        "natural_recovery_and_environment_association": "competition_100_96",
        "condition_only": "separate_condition_snapshot",
        "species_distribution": "separate_species_candidate",
    }
    results = {}
    for case in fixtures:
        result = routes[case["scope"]] if case["fixed"] else "hold_release"
        check(result == case["expected"], case["id"])
        results[case["id"]] = result
    check(len(results) == len(fixtures), "unique cases")
    return results


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "candidate state")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "research guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    mapping, original_rows, previous_salish = verify_patch(review, proposal)
    sources, used = verify_records(review, evidence, original_rows, previous_salish)
    return {
        "result": "passed_natural_trajectory_recovery_reference_and_release_replay",
        "baseline": review["baseline"], "mapping_row": 100, "relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "management_or_recovery_effects_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": sources, "used_source_receipts": used,
        "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
