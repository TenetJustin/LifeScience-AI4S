"""Replay the environment response candidate and its versioned metadata."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.04.02", "E02.03.01.02"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def baseline_text(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, patch):
    commit = review["baseline"]
    original = baseline_text(commit, "science_review/mapping_proposals.jsonl")
    mappings = {row["row"]: row for row in map(json.loads, original.splitlines())}
    row = mappings[96]
    check(row == review["baseline_mapping"] and [row["a"], row["e"]] == PAIR, "row 96 original")
    change, = patch["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 96, "scope_condition"), "scope field only")
    check(change["before"] == row["scope_condition"] != change["after"], "patch conditions")
    staged = deepcopy(row)
    staged["scope_condition"] = change["after"]
    check({key for key in staged if staged[key] != row[key]} == {"scope_condition"}, "single rewording")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "scientific candidate")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "mapping guard")
    check(all(item != 96 and item in mappings for item in patch["neighboring_rows_unchanged"]), "untouched neighbors")
    tree = json.loads(baseline_text(commit, "m1/candidate_nodes.json"))
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    check(tree["g2"] == "open", "baseline gate")
    for key in PAIR:
        snapshot = patch["baseline_leaf_values"][key]
        check(snapshot == {field: nodes[key][field] for field in snapshot}, key)
    for number in patch["prior_main_batches"]:
        earlier = json.loads(baseline_text(commit, f"science_review/g2_batch{number}/review.json"))
        if number == 21:
            check(earlier["baseline_mappings"]["98"]["row"] == 98, "batch 21 covered 98")
        else:
            check(earlier["mapping"] != 96, "deduplicated")
    return mappings


def verify_metadata(review, manifest, mappings):
    source = {row["id"]: row for row in manifest["sources"]}
    cases = {row["id"]: row for row in review["metadata_cases"]}
    check(len(source) == len(manifest["sources"]), "unique sources")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, entry in source.items() if entry["used"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "trace positive evidence")
    for key, entry in source.items():
        check(entry["locator"] and entry["observed"]["scope"], key)
        if entry["used"]:
            check(entry["http_status"] == 200 and entry["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", entry["sha256"]) is not None, key)
        elif key == "NOAA_OISST_NCEI":
            check(entry["http_status"] is None and "timed out" in entry["error"], "real timeout")
        else:
            check(entry["http_status"] == 403 and entry["error"], key)

    san = cases["SAN_NICOLAS_LINKED_RESEARCH_PACKAGE"]
    usgs = source["USGS_SAN_NICOLAS_DOI"]["observed"]
    research = source["USGS_RELATED_PAPER"]["observed"]
    check(san["doi"] == usgs["doi"] and san["version"] is usgs["version"] is None, "San Nicolas deposit")
    check(usgs["article_doi"] == research["doi"] == san["related_publication"] != san["doi"], "article and input IDs")
    check(usgs["metadata_collected_interval"] == usgs["community_component_interval"] == "1980/2018", "community interval")
    check(usgs["temperature_component_interval"] == "2015/2019", "input interval kept distinct")
    check(san["candidate_paths"] == PAIR and san["competition"] == [], "scope evidence")

    mixed = cases["SALISH_V1_STUDY_AND_RECOVERY"]
    salish = source["SALISH_RECOVERY_DOI"]["observed"]
    release = source["SALISH_RECOVERY_ZENODO"]["observed"]
    article = source["SALISH_PAPER_QUERY"]["observed"]
    check(mixed["doi"] == salish["doi"] == release["doi"] != salish["concept_doi"], "specific release DOI")
    check(mixed["version"] == release["version"] == "v1" and salish["version"] is None, "publisher version")
    check(salish["issued"] == release["issued"] == "2024-12-20" and article["published_year"] == 2025, "separate publication dates")
    record, reserve = salish["observed_canopy_periods"]
    check((record["begin"], record["end"], record["missing_years"]) == (1989, 2021, [1993]), "observed time range")
    check((reserve["begin"], reserve["end"], reserve["missing_years"]) == (2011, 2021, None), "different observed time range")
    competing = mappings[100]
    check(mixed["candidate_paths"] == PAIR and mixed["competition"] == [competing["a"], competing["e"]], "natural recovery competition")

    bio = cases["SBC_KELP_COMMUNITY_PACKAGE_19_33"]
    physics = cases["SBC_SUBSTRATE_PACKAGE_138_7"]
    for case, receipt in ((bio, "SBC_COMMUNITY_DOI"), (physics, "SBC_SUBSTRATE_DOI")):
        registered = source[receipt]["observed"]
        check(case["doi"] == registered["doi"] and case["version"] == registered["package_id"], case["id"])
        check(registered["observations_begin"] == 2000 and registered["observations_end"] is None, "program start only")
    check(bio["doi"] != physics["doi"] and bio["version"] != physics["version"], "no project-wide ID")
    check(physics["candidate_paths"] == [] and [mappings[90]["a"], mappings[90]["e"]] == bio["candidate_paths"], "separate role")
    series = cases["NOAA_OISST_V21"]
    check(series["version"] == source["NOAA_OISST_OWNER"]["observed"]["product_version"] == "2.1", "NOAA title label")
    check(series["doi"] == source["NOAA_OISST_DOI"]["observed"]["doi"] and series["candidate_paths"] == [], "input role")
    return len(source), len(used)


def verify_fixtures(fixtures):
    known = {
        "linked_biotic_environment_output": "row96_local_candidate",
        "standalone_physical_series": "separate_environment_input",
        "standalone_community_surveys": "separate_community_candidate",
        "parallel_components": "hold_link_unverified",
        "joint_recovery_and_association": "candidate_competition_96_100",
    }
    output = {}
    for case in fixtures:
        result = known[case["scope"]] if case["fixed_release"] else "hold_release_unverified"
        check(result == case["expected"], case["id"])
        output[case["id"]] = result
    check(len(output) == len(fixtures), "unique fixtures")
    return output


def run():
    review = read("review.json")
    patch = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate only")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    mappings = verify_patch(review, patch)
    sources, used = verify_metadata(review, evidence, mappings)
    return {
        "result": "passed_environment_response_identity_and_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 96, "relation": mappings[96]["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "synthetic_fixtures": verify_fixtures(review["synthetic_fixtures"]),
        "source_receipts": sources, "used_source_receipts": used,
        "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
