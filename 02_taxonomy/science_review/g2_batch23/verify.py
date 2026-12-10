"""Replay distinct field evidence states and the row 91 scope candidate."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.03.03", "E02.02.01.03"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_candidate(review, patch):
    baseline = review["baseline"]
    text = at_commit(baseline, "science_review/mapping_proposals.jsonl")
    mappings = {row["row"]: row for row in map(json.loads, text.splitlines())}
    unsplit = mappings[91]
    check(review["original_mapping"] == unsplit and [unsplit["a"], unsplit["e"]] == PAIR, "baseline mapping")
    change, = patch["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 91, "scope_condition"), "scope only")
    check(change["before"] == unsplit["scope_condition"] != change["after"], "mapping precondition")
    modified = deepcopy(unsplit)
    modified["scope_condition"] = change["after"]
    check({key for key in modified if modified[key] != unsplit[key]} == {"scope_condition"}, "one field")
    check(modified["proposed_relation"] == "conditional_same_scope" and modified["status"] == "under_scientific_review", "mapping state")
    check(modified["usable_for_automatic_conversion"] is modified["exact_match_authorized"] is False, "candidate guards")

    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    check(tree["g2"] == "open", "upstream gate")
    for code in PAIR:
        fields = patch["baseline_leaf_values"][code]
        check(fields == {key: nodes[code][key] for key in fields}, code)
    for neighbor in patch["neighbors"]["rows_unchanged"]:
        check(neighbor in mappings and neighbor != change["row"], "untouched neighbor")
    reference = review["cross_references"]
    previous = json.loads(at_commit(baseline, f"science_review/g2_batch{reference['prediction_batch']}/review.json"))
    model = next(item for item in previous["cases"] if item["id"] == reference["prediction_case_id"])
    check(model["paths"] == PAIR and model["observation_type"] == "predicted_suitability", "independent model precedent")
    return mappings


def verify_source_records(review, evidence, mappings):
    items = {item["id"]: item for item in evidence["sources"]}
    cases = {item["id"]: item for item in review["metadata_cases"]}
    check(len(items) == len(evidence["sources"]), "unique receipts")
    check(len(cases) == len(review["metadata_cases"]), "unique real cases")
    selected = {sid for sid, entry in items.items() if entry["used"]}
    used = set.union(*(set(case["source_ids"]) for case in cases.values()))
    check(used | {review["cross_references"]["scope_standard_source"]} == selected, "all references used")
    for sid, entry in items.items():
        check(entry["observed"]["scope"] and entry["locator"], sid)
        if entry["used"]:
            check(entry["http_status"] == 200 and entry["bytes"] > 0, sid)
            check(re.fullmatch("[a-f0-9]{64}", entry["sha256"]) is not None, sid)
        else:
            check(entry["http_status"] in {403, 404} and entry["error"], sid)

    survey = cases["NEON_COUNTS_RELEASE_2025"]
    neon = items["NEON_BIRDS_2025"]["observed"]
    api_neon = items["NEON_BIRDS_API"]["observed"]
    check(survey["doi"] == neon["doi"] and api_neon["doi_url"].endswith(neon["doi"]), "NEON release DOI")
    check(survey["version"] == neon["version"] == api_neon["version"] == "RELEASE-2025", "NEON release identity")
    check(neon["collected_interval"].endswith("2023-07-31") and neon["issued"] == "2025-01-28", "collection and publication dates")
    check(survey["paths"] == PAIR and survey["provenance"] == "observed_individual_detection", "direct survey positive")

    export = cases["NEON_GBIF_EVENT_PUBLICATION"]
    gbif = items["NEON_GBIF_RECORD"]["observed"]
    doi_registry = items["NEON_GBIF_DOI"]["observed"]
    check(export["doi"] == gbif["doi"] == doi_registry["doi"] != neon["doi"], "different DOI")
    check(export["version"] is gbif["version"] is doi_registry["version"] is None and gbif["type"] == "SAMPLING_EVENT", "no inherited release")
    birds = cases["BBS_2025_RAW"]
    birds_record = items["USGS_BBS_DATA_2025"]["observed"]
    check(birds["doi"] == birds_record["doi"] and birds_record["historical_superseded"], "fixed historical survey")
    check(birds["release_label"] in birds_record["title"] and birds["version"] is birds_record["version"] is None, "source labels only")
    stats = cases["BBS_2025_ANALYSIS"]
    stats_record = items["USGS_BBS_ANALYSIS_2025"]["observed"]
    check(stats_record["input_doi"] == birds["doi"] and stats["doi"] == stats_record["doi"] != birds["doi"], "analyses have separate DOI")
    trend = mappings[review["cross_references"]["trend_mapping"]]
    check(stats["paths"] == [trend["a"], trend["e"]] and stats["provenance"] != birds["provenance"], "population trend route")
    check(cases["EBIRD_OBSERVATIONAL_EXPORT"]["doi"] == items["EBIRD_GBIF_DOI"]["observed"]["doi"], "occurrence register")
    check(all(item["event_non_detection_verified"] is False for item in cases.values()), "no event-level negative claimed")
    guide = items["GBIF_SAMPLING_GUIDE_ALT"]["observed"]["anchors"]
    check("occurrenceStatus = notDetected" in guide and "an explicitly stated target taxonomic scope" in guide, "GBIF event constraints")
    return len(items), len(selected)


def event_state(row):
    if row["kind"] == "benchmark":
        return "separate_evaluation_asset"
    if row["kind"] == "model":
        return "predicted_distribution_only"
    check(row["kind"] == "survey", row["id"])
    if row["surveyed"] is None:
        return "survey_coverage_unknown"
    if row["surveyed"] is False:
        return "not_surveyed"
    if row["in_taxonomic_scope"] is not True:
        return "survey_scope_insufficient"
    if row["reported"] == "detected":
        return "observed_presence_candidate"
    if row["reported"] == "not_detected" and row["complete_reporting"] is True:
        return "within_event_non_detection"
    return "not_reported_or_unknown"


def verify_fixtures(fixtures):
    output = {}
    for row in fixtures:
        result = event_state(row)
        check(result == row["expected"], row["id"])
        output[row["id"]] = result
    check(len(output) == len(fixtures), "unique fixtures")
    return output


def run():
    review = read("review.json")
    patch = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "unapplied candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate constraints")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "metadata only")
    mappings = verify_candidate(review, patch)
    sources, used = verify_source_records(review, evidence, mappings)
    return {
        "result": "passed_occurrence_evidence_state_and_fixed_release_replay",
        "baseline": review["baseline"], "mapping_row": 91,
        "candidate_relation": mappings[91]["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]), "qualified_event_non_detections_verified": 0,
        "synthetic_fixtures": verify_fixtures(review["synthetic_fixtures"]),
        "source_receipts": sources, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
