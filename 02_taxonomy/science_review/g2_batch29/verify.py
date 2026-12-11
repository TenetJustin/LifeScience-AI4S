"""Verify the paleobiological observation boundary from fixed metadata."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.02.01", "E02.01.02.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def check_patch(review, proposal):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    rows = {row["row"]: row for row in map(json.loads, text.splitlines())}
    original = rows[85]
    check(original == review["baseline_mapping"] and [original["a"], original["e"]] == PAIR, "mapping snapshot")
    update, = proposal["changes"]
    check((update["registry"], update["row"], update["field"]) ==
          ("mapping_proposals", 85, "scope_condition"), "scope only")
    check(update["before"] == original["scope_condition"] != update["after"], "unchanged baseline")
    staged = deepcopy(original)
    staged["scope_condition"] = update["after"]
    check({key for key in staged if staged[key] != original[key]} == {"scope_condition"}, "single field")
    check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "scientific candidate")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "strict gate")
    check(all(key in rows and key != 85 for key in proposal["neighbors_untouched"]), "unchanged neighbors")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline gate")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for key in PAIR:
        old = proposal["baseline_leaf_values"][key]
        check(old == {field: nodes[key][field] for field in old}, key)
    prior = json.loads(at_commit(commit, "science_review/g2_batch28/review.json"))
    taxonomic_case = proposal["prior_relevant_batches"]["batch28_modern_inventory"]
    reference = next(item for item in prior["metadata_cases"] if item["id"] == taxonomic_case)
    check(prior["mapping"] == 84 and reference["role"] == "taxonomic_inventory_reference", "modern inventory precedent")
    return original, rows


def verify_metadata(review, evidence, rows):
    receipts = {record["id"]: record for record in evidence["sources"]}
    cases = {row["id"]: row for row in review["metadata_cases"]}
    check(len(receipts) == len(evidence["sources"]), "unique source receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique real cases")
    used = {key for key, receipt in receipts.items() if receipt["used"]}
    check(used == set.union(*(set(group["source_ids"]) for group in cases.values())), "all evidence linked")
    for key, receipt in receipts.items():
        check(receipt["observed"]["scope"] and receipt["locator"], key)
        if receipt["used"]:
            check(receipt["http_status"] == 200 and receipt["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", receipt["sha256"]) is not None, key)
        else:
            check(receipt["http_status"] == 403 and receipt["error"], key)

    occurrence = cases["NEOGENE_FOSSIL_OCCURRENCES_V1"]
    native = receipts["FOSSIL_ARCHIVE_NATIVE"]["observed"]
    registry = receipts["FOSSIL_ARCHIVE_DOI"]["observed"]
    check(occurrence["doi"] == native["doi"] == registry["doi"], "fossil specific DOI")
    check(occurrence["version"] == native["version"] == registry["version"] == "1.0", "fossil version")
    check(native["issued"] == registry["issued"] == "2026-11-12", "fossil archived issue date")
    check(registry["age_description"] == "estimated_minimum_and_maximum", "geological age retained as interval")
    check(occurrence["paths"] == PAIR, "fossil candidate")

    pollen_sources = ["POLLEN_COUNTS_DOI", "POLLEN_PERCENTAGES_DOI", "POLLEN_DATING_DOI"]
    distinct_ids = set()
    for key in pollen_sources:
        record = receipts[key]["observed"]
        case = next(group for group in cases.values() if group["doi"] == record["doi"])
        check(case["version"] is record["version"] is None, key)
        distinct_ids.add(case["doi"])
        if key != "POLLEN_DATING_DOI":
            check(record["collected_calendar_years"] == ["1959", "2011"] and record["study_age_label"] == "last 40 ka", "separate dates")
            check(case["paths"] == PAIR, "fossil-content candidate")
    check(len(distinct_ids) == 3, "published components separate")
    check(cases["PANGAEA_FOSSIL_POLLEN_COUNTS"]["role"] != cases["PANGAEA_FOSSIL_POLLEN_PERCENTAGES"]["role"], "values not equivalent")
    check(cases["PANGAEA_POLLEN_DATING"]["paths"] == [], "chronology context only")

    climate = cases["NOAA_TEMPERATURE_12K_ARCHIVE"]
    archive = receipts["PALEOTEMP_DATA_CANDIDATE"]["observed"]
    paper = receipts["PALEOTEMP_PAPER"]["observed"]
    check(climate["doi"] == archive["doi"] != paper["doi"] and climate["paths"] == [], "physical proxy context")
    modern = cases["EXTANT_RELATIVES_OCCURRENCE_INPUT"]
    extant = receipts["MODERN_RELATIVES_DOI"]["observed"]
    check(modern["doi"] == extant["doi"] and modern["version"] is extant["version"] is None, "modern source DOI")
    check(modern["paths"] == [rows[91]["a"], rows[91]["e"]], "modern role kept distinct")
    return len(receipts), len(used)


def replay(fixtures):
    states = {
        "fossil_occurrence": "local_paleobiology_candidate",
        "fossil_counts": "local_paleobiology_candidate",
        "fossil_relative_values": "local_paleobiology_relative_only",
        "chronology_support": "independent_chronology_context",
        "physical_paleoclimate": "independent_paleoclimate_context",
        "modern_occurrence": "independent_modern_distribution",
    }
    outputs = {}
    for row in fixtures:
        result = states[row["role"]] if row["fixed"] else "hold_release_unverified"
        check(result == row["expected"], row["id"])
        outputs[row["id"]] = result
    check(len(outputs) == len(fixtures), "unique fixtures")
    return outputs


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    sources = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == sources["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "unapplied candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "gate criteria")
    check(review["asset_payloads_fetched"] == sources["asset_payloads_fetched"] == 0, "metadata only")
    mapping, rows = check_patch(review, proposal)
    checked, used = verify_metadata(review, sources, rows)
    return {
        "result": "passed_paleobiology_identity_and_temporal_boundary_replay",
        "baseline": review["baseline"], "mapping_row": 85, "relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "fossil_rows_or_origin_claims_independently_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": checked, "used_source_receipts": used,
        "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
