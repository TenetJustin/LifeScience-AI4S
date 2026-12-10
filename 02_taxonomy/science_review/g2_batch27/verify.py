"""Replay distinctions in population trend metadata at the frozen baseline."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.03.01", "E02.02.01.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, relative):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{relative}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_condition(review, proposal):
    baseline = review["baseline"]
    text = at_commit(baseline, "science_review/mapping_proposals.jsonl")
    rows = {item["row"]: item for item in map(json.loads, text.splitlines())}
    row = rows[89]
    check(row == review["baseline_mapping"] and [row["a"], row["e"]] == PAIR, "fixed original row")
    edit, = proposal["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 89, "scope_condition"), "scope-only candidate")
    check(edit["before"] == row["scope_condition"] != edit["after"], "edit precondition")
    preview = deepcopy(row)
    preview["scope_condition"] = edit["after"]
    check({key for key in preview if preview[key] != row[key]} == {"scope_condition"}, "one field")
    check(preview["proposed_relation"] == "conditional_same_scope" and preview["status"] == "under_scientific_review", "old candidate")
    check(preview["usable_for_automatic_conversion"] is preview["exact_match_authorized"] is False, "mapping guard")
    check(all(n in rows and n != 89 for n in proposal["row_neighbors_unchanged"]), "other scopes unchanged")

    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for key in PAIR:
        fixed = proposal["baseline_leaf_values"][key]
        check(fixed == {field: nodes[key][field] for field in fixed}, key)
    old = proposal["past_cases"]
    previous = json.loads(at_commit(baseline, f"science_review/g2_batch{old['batch']}/review.json"))
    raw, trends = (
        next(case for case in previous["metadata_cases"] if case["id"] == old[key])
        for key in ("BBS_raw", "BBS_results")
    )
    check(raw["doi"] != trends["doi"] and raw["role"] == "fixed_historical_count_release", "past BBS survey")
    check(trends["paths"] == PAIR and
          trends["role"] == "independent_population_analysis", "past BBS derived population reference")
    return row


def verify_sources(review, manifest):
    receipts = {item["id"]: item for item in manifest["sources"]}
    cases = {case["id"]: case for case in review["metadata_cases"]}
    check(len(receipts) == len(manifest["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, item in receipts.items() if item["used"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "citation closure")
    for key, item in receipts.items():
        check(item["locator"] and item["observed"]["scope"], key)
        if item["used"]:
            check(item["http_status"] == 200 and item["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", item["sha256"]) is not None, key)
        elif key == "LPI_OFFICIAL_DATA":
            check(item["http_status"] is None and "timed out" in item["error"], "direct LPI timeout")
        else:
            check(item["http_status"] == 404 and item["error"], key)

    butterflies = {
        "UKBMS_SITE_INDEX_2024": ("UKBMS_SITE_2024_DOI", "UKBMS_SITE_2024_OWNER"),
        "UKBMS_COLL_INDEX_2024": ("UKBMS_COLL_2024_DOI", "UKBMS_COLL_2024_OWNER"),
        "UKBMS_SPECIES_TRENDS_2024": ("UKBMS_TRENDS_2024_DOI", "UKBMS_TRENDS_2024_OWNER"),
    }
    identifiers = set()
    resolutions = set()
    for key, ids in butterflies.items():
        study = cases[key]
        registry, release = (receipts[item]["observed"] for item in ids)
        check(study["doi"] == registry["doi"] == release["doi"], key)
        check(study["version"] is registry["version"] is None, "no invented version")
        check(study["edition"] == "2024" and registry["label_year"] == 2024, "registry edition label")
        check(registry["publication_year"] == 2025 and registry["submitted"].startswith("2025-"), "edition versus calendar release")
        check(release["catalogue_interval"] == "2024-01-01/2024-12-31", "catalogue scope not actual coverage")
        check(study["candidate_paths"] == PAIR, "local classification candidate")
        identifiers.add(study["doi"])
        resolutions.add(study["level"])
    check(len(identifiers) == len(resolutions) == 3, "separate analytical products")
    check(cases["UKBMS_SITE_INDEX_2024"]["output"] == cases["UKBMS_COLL_INDEX_2024"]["output"] ==
          "relative_population_index", "do not convert relative estimates")
    check(cases["UKBMS_SPECIES_TRENDS_2024"]["output"] == "derived_population_trend", "trend outputs")
    check(receipts["UKBMS_TRENDS_2024_DOI"]["observed"]["basis"] == "annual_collated_indices", "conceptual study chain")
    check(receipts["UKBMS_DATA_REQUEST"]["observed"]["scope"], "raw observations access distinct")
    be = cases["BELGIUM_LPI_OCCUPANCY_INPUT_V1"]
    check(be["doi"] == receipts["BELGIUM_LPI_RELEASE_V1"]["observed"]["doi"] ==
          receipts["BELGIUM_LPI_RELEASE_NATIVE"]["observed"]["doi"], "Belgium inference input identity")
    check(be["version"] == receipts["BELGIUM_LPI_RELEASE_V1"]["observed"]["version"] == "v1.0" and
          be["output"] == "occupancy_model_input", "published input, not output")
    au = cases["AUSTRALIA_LPI_COVERAGE_V20"]
    check(au["doi"] == receipts["LPI_SPECIES_DATA_V20"]["observed"]["doi"] ==
          receipts["LPI_SPECIES_DATA_OWNER"]["observed"]["doi"], "Australia metadata identity")
    check(au["edition"] == receipts["LPI_SPECIES_DATA_V20"]["observed"]["label"] == "v.20" and au["version"] is None, "title edition")
    check(au["output"] == "monitoring_coverage_register" and be["candidate_paths"] == au["candidate_paths"] == [], "metadata and input limits")
    for item in cases.values():
        check(item["absolute_population_verified"] is item["direct_demographic_process_verified"] is
              item["bears_historical_link_validation"] is False, "no unsupported findings")
    return len(receipts), len(used)


def verify_fixtures(fixtures):
    roles = {
        "single_species_observation": "population_observation_scope",
        "separate_relative_indices": "population_relative_index_scope",
        "derived_trend": "population_trend_without_process",
        "occupancy": "different_distribution_scope",
        "multi_species_composite": "separate_composite_scope",
        "metadata_register": "metadata_not_population_observation",
    }
    values = {}
    for case in fixtures:
        state = roles[case["role"]] if case["fixed"] else "hold_release"
        check(state == case["expected"], case["id"])
        values[case["id"]] = state
    check(len(values) == len(fixtures), "unique synthetic fixtures")
    return values


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "candidate only")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "scientific signoff still open")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    row = verify_condition(review, proposal)
    receipts, used = verify_sources(review, evidence)
    return {
        "result": "passed_population_index_and_observation_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 89, "relation": row["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "absolute_population_or_direct_demographic_effects_verified": 0,
        "synthetic_fixtures": verify_fixtures(review["synthetic_fixtures"]),
        "source_receipts": receipts, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
