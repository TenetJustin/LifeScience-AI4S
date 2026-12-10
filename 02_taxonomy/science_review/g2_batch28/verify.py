"""Replay a conditional direction for the traceable species inventory mapping."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.01.03", "E02.01.01.03"]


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
    before = rows[84]
    check(review["baseline_mapping"] == before and [before["a"], before["e"]] == PAIR, "row snapshot")
    candidate, = patch["changes"]
    check((candidate["registry"], candidate["row"], candidate["field"]) ==
          ("mapping_proposals", 84, "scope_condition"), "single field")
    check(candidate["before"] == before["scope_condition"] != candidate["after"], "scope precondition")
    revised = deepcopy(before)
    revised["scope_condition"] = candidate["after"]
    check({key for key in revised if revised[key] != before[key]} == {"scope_condition"}, "no other field")
    check(revised["proposed_relation"] == "narrower_than_candidate" and revised["status"] == "under_scientific_review", "candidate direction")
    check(revised["usable_for_automatic_conversion"] is revised["exact_match_authorized"] is False, "mapping guard")
    check(all(number in rows and number != 84 for number in patch["neighbors_untouched"]), "other mappings unchanged")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for identifier in PAIR:
        recorded = patch["baseline_leaf_values"][identifier]
        check(recorded == {key: nodes[identifier][key] for key in recorded}, identifier)
    expected = [98, 99, 91, 90, 96, 100, 89]
    for number, previous_row in zip(patch["prior_main_batches"], expected):
        earlier = json.loads(at_commit(commit, f"science_review/g2_batch{number}/review.json"))
        if number == 21:
            check(earlier["baseline_mappings"]["98"]["row"] == previous_row, "prior landscape review")
        else:
            check(earlier["mapping"] == previous_row, "prior mapping")
    check(len(patch["prior_main_batches"]) == len(expected) and 84 not in expected, "dedup scope")
    return rows


def verify_cases(review, evidence, mappings):
    receipts = {item["id"]: item for item in evidence["sources"]}
    cases = {item["id"]: item for item in review["metadata_cases"]}
    check(len(receipts) == len(evidence["sources"]), "unique evidence receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique real cases")
    used = {key for key, entry in receipts.items() if entry["used_for_adjudication"]}
    check(used == set.union(*(set(case["source_ids"]) for case in cases.values())), "citation coverage")
    for key, row in receipts.items():
        check(row["locator"] and row["observed"]["scope"], key)
        if row["used_for_adjudication"]:
            check(row["http_status"] == 200 and row["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", row["sha256"]) is not None, key)
        elif key == "RICHNESS_ARCHIVE_NATIVE":
            check(row["http_status"] is None and "timed out" in row["error"], "actual read timeout")
        else:
            check(row["http_status"] == 403 and row["error"], key)

    checklist = cases["WCVP_FROZEN_CHECKLIST"]
    deposited = receipts["WCVP_CHECKLIST_FROZEN"]["observed"]
    registry = receipts["WCVP_NATIVE_REGISTRY"]["observed"]
    collection = receipts["WCVP_CHECKLIST_FULL"]["observed"]
    older = receipts["WCVP_PUBLISHER_EDIT10"]["observed"]
    check(checklist["doi"] == deposited["doi"] and checklist["version_label"] == deposited["version_label"], "checklist version")
    check(checklist["repository_import_id"] == deposited["repository_import_id"] == "246", "repository import")
    check(deposited["concept_doi"] == collection["doi"] != deposited["doi"], "tracked DOI distinction")
    check(registry["type"] == "taxonomic" and checklist["candidate_paths"] == PAIR, "taxonomic reference")
    check(older["doi"] != checklist["doi"] and older["version"] == "10", "independent author deposit")

    wood = cases["GWDD_V22_REFERENCE_AND_MEASUREMENTS"]
    data = receipts["GWDD_VERSION_22"]["observed"]
    release = receipts["GWDD_VERSION_NATIVE"]["observed"]
    check(wood["doi"] == data["doi"] == release["doi"], "trait deposit")
    check(wood["version_label"] == data["version"] == release["version"] == "v2.2 (with metadata)", "trait release")
    check(set(data["observation_levels"]) == {"individual", "species"}, "two scientific levels")
    check(wood["candidate_paths"] == PAIR, "conditional reference role")

    occurrence = cases["WCVP_STANDARDISED_GEOGRAPHIC_OCCURRENCE"]
    occ_data = receipts["WCVP_OCCURRENCES_RELEASE"]["observed"]
    occ_native = receipts["WCVP_OCCURRENCES_NATIVE"]["observed"]
    occ_gbif = receipts["WCVP_OCCURRENCES_GBIF"]["observed"]
    check(occurrence["doi"] == occ_data["doi"] == occ_native["doi"], "occurrence deposit")
    check(occurrence["version_label"] == occ_data["version"] == occ_native["version"] == "1.0.0", "occurrence release")
    check(occ_data["gbif_related_id"] == occ_gbif["doi"] != occurrence["doi"] and occ_gbif["version"] is None, "no related DOI version transfer")
    check(occ_data["underlying_taxonomy_label"] == "WCVP version 16" and occurrence["doi"] != checklist["doi"], "checklist versus occurrence")
    check(occurrence["candidate_paths"] == [mappings[91]["a"], mappings[91]["e"]], "scientific delivery purpose")

    richness = cases["RICHNESS_RASTER_IN_MIXED_V2_ARCHIVE"]
    archive = receipts["RICHNESS_ARCHIVE_DOI"]["observed"]
    check(richness["doi"] == archive["doi"] and richness["version_label"] == archive["version"] == "2", "richness archived package")
    check(richness["candidate_paths"] == [] and richness["role"] == "aggregated_richness_model_component", "component not an inventory")
    check(all(item["e_exclusive_verified"] is False for item in cases.values()), "direction still unresolved")
    return len(receipts), len(used)


def replay(fixtures):
    roles = {
        "species_checklist": "local_shared_scope_candidate",
        "species_trait_reference": "local_shared_scope_candidate",
        "individual_observations": "hold_species_reference_role",
        "group_summary_without_taxon_link": "hold_e_admission",
        "aggregated_model_output": "separate_model_component",
        "spatial_occurrence": "distribution_role_separate",
        "hypothetical_e_extra": "direction_needs_a_containment",
    }
    result = {}
    for case in fixtures:
        state = roles[case["scope"]] if case["release_fixed"] else "hold_release_identity"
        check(state == case["expected"], case["id"])
        result[case["id"]] = state
    check(len(result) == len(fixtures), "unique synthetic cases")
    return result


def run():
    review = read("review.json")
    patch = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate only")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "gate guards")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    mappings = verify_patch(review, patch)
    source_count, used_count = verify_cases(review, evidence, mappings)
    return {
        "result": "passed_species_inventory_and_scope_direction_candidate_replay",
        "baseline": review["baseline"], "mapping_row": 84, "relation": mappings[84]["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "e_exclusive_real_witnesses": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": source_count, "used_source_receipts": used_count, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
