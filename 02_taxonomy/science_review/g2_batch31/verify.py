"""Replay aquatic process, storage, and flux evidence at the fixed baseline."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.04.01", "E02.03.01.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, proposal):
    commit = review["baseline"]
    baseline_text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    rows = {item["row"]: item for item in map(json.loads, baseline_text.splitlines())}
    original = rows[95]
    check(original == review["baseline_mapping"] and [original["a"], original["e"]] == PAIR, "baseline row")
    change, = proposal["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 95, "scope_condition"), "scope only")
    check(change["before"] == original["scope_condition"] != change["after"], "scope preconditions")
    staged = deepcopy(original)
    staged["scope_condition"] = change["after"]
    check({key for key in staged if staged[key] != original[key]} == {"scope_condition"}, "one field only")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "candidate relation")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "mapping guard")
    check(96 in proposal["neighbors_untouched"] and 95 not in proposal["neighbors_untouched"], "near response separate")

    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline gate value")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for code in PAIR:
        stored = proposal["baseline_leaf_values"][code]
        check(stored == {field: nodes[code][field] for field in stored}, code)
    earlier = proposal["earlier_safe_scope"]
    forest = json.loads(at_commit(commit, f"science_review/g2_batch{earlier['forest_batch']}/review.json"))
    prior = next(row for row in forest["candidate_mappings"] if row["row"] == 95)
    check(prior["pair"] == PAIR, "record earlier forest study same mapped pair")
    titles = {case.get("primary_output") for case in forest["cases"]}
    check({"ecosystem_flux", "biomass_stock_density"} <= titles, "forest scope referenced")
    env = json.loads(at_commit(commit, f"science_review/g2_batch{earlier['environment_batch']}/review.json"))
    check(env["mapping"] == 96 and env["baseline_mapping"] == rows[96], "prior environment response case retained")
    return original


def verify_sources(review, evidence):
    refs = {row["id"]: row for row in evidence["sources"]}
    cases = {case["id"]: case for case in review["metadata_cases"]}
    check(len(refs) == len(evidence["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique cases")
    used = {key for key, row in refs.items() if row["used"]}
    check(set.union(*(set(case["source_ids"]) for case in cases.values())) == used, "all usable references linked")
    for key, row in refs.items():
        check(row["locator"] and row["observed"]["scope"], key)
        if row["used"]:
            check(row["http_status"] == 200 and row["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", row["sha256"]) is not None, key)
        elif key == "NOAA_OCEAN_HEAT_ACCESSION":
            check(row["http_status"] is None and "timed out" in row["error"], key)
        else:
            check(row["http_status"] in {403, 404} and row["error"], key)

    stream = cases["USGS_STREAM_METABOLISM_2007_2017"]
    metadata = refs["STREAM_METABOLISM_OFFICIAL_DOI"]["observed"]
    article = refs["STREAM_METABOLISM_NATIVE_PAPER"]["observed"]
    check(stream["doi"] == metadata["doi"] == article["related_data_doi"] != article["doi"], "paper and dataset")
    check(stream["version"] is metadata["version"] is None and metadata["coverage_label"] == "2007–2017", "coverage is not version")
    check(stream["evidence_role"] == "modeled_biological_ecosystem_process" and stream["paths"] == PAIR, "modeled process evidence")
    check(all(value.endswith("_estimate") for value in stream["quantity_roles"]), "not directly measured")
    check(article["observational_context"] == "dissolved_oxygen_concentration", "model output and observational input")

    water = cases["NEON_WATER_QUALITY_RELEASE_2025"]
    w_meta = refs["NEON_WATER_QUALITY_2025"]["observed"]
    w_native = refs["NEON_WATER_QUALITY_OWNER"]["observed"]
    check(water["doi"] == w_meta["doi"] and w_native["doi_url"].endswith(water["doi"]), "water quality DOI")
    check(water["version"] == w_meta["version"] == w_native["version"] == "RELEASE-2025", "water quality release")
    check(w_meta["collected"].endswith("2024-06-30") and w_meta["issued"] == "2025-01-28", "water input dates")
    check(water["paths"] == [] and water["doi"] != stream["doi"], "independent input role")
    sea = cases["SEAFLUX_2021_04_03"]
    sea_reg = refs["SEAFLUX_VERSION_CANDIDATE"]["observed"]
    sea_native = refs["SEAFLUX_V2021_NATIVE"]["observed"]
    sea_paper = refs["SEAFLUX_NATIVE_PAPER"]["observed"]
    check(sea["doi"] == sea_reg["doi"] == sea_native["doi"] == sea_paper["data_doi"], "sea flux release")
    check(sea["version"] == sea_reg["version"] == sea_native["version"] == "2021.04.03", "sea flux exact edition")
    check(sea["quantity_roles"] == ["net_sea_air_flux_estimate"] and sea["paths"] == [], "boundary flux role")
    heat = cases["NOAA_OCEAN_HEAT_ACCESSION"]
    inventory = refs["NOAA_OCEAN_HEAT_DOI"]["observed"]
    check(heat["doi"] == inventory["doi"] and inventory["accession"] == "0164586", "physical ocean archive")
    check(heat["version"] is inventory["version"] is None, "no invented edition")
    check(heat["quantity_roles"] == ["physical_heat_content", "physical_heat_content_change"] and heat["paths"] == [], "no flux from content change")
    return len(refs), len(used)


def replay(cases):
    by_role = {
        "modeled_ecological_process": "row95_estimate_not_direct_measurement",
        "observed_ecological_process": "row95_direct_measurement_only_when_documented",
        "concentration": "environmental_input_only",
        "physical_stock": "stock_without_flux_claim",
        "stock_change": "change_without_flux_claim",
        "unpartitioned_physical_flux": "flux_without_biological_process_claim",
        "biotic_environment_response": "row96_separate_candidate",
        "parallel_covariates_and_process": "row95_covar_does_not_validate_96",
    }
    output = {}
    for fixture in cases:
        result = by_role[fixture["role"]] if fixture["fixed"] else "hold_release_identity"
        check(result == fixture["expected"], fixture["id"])
        output[fixture["id"]] = result
    check(len(output) == len(cases), "unique replay fixtures")
    return output


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "candidate gate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "public metadata only")
    row = verify_patch(review, proposal)
    receipts, used = verify_sources(review, evidence)
    return {
        "result": "passed_aquatic_process_and_quantity_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 95, "relation": row["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "direct_aquatic_biological_flux_values_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": receipts, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
