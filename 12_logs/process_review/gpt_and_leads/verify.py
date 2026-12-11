"""Replay repository witnesses for the Phase 15.01 and 15.04 process review."""

import json
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
INDEX = json.loads((DIRECTORY / "index.json").read_text(encoding="utf-8"))
BASELINE = INDEX["baseline"]


def require(condition, context):
    if not condition:
        raise ValueError(context)


@cache
def source(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return subprocess.check_output(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT,
    ).decode("utf-8-sig")


def data(path):
    return json.loads(source(path))


def check_index():
    counts = Counter()
    locators = set()
    ids = set()
    for row in INDEX["entries"]:
        require(row["id"] not in ids, row["id"])
        ids.add(row["id"])
        require(row["attribution"] and row["disposition"] and row["boundary"], row["id"])
        counts[row["task"]] += 1
        for path, marker in row["sources"]:
            require(marker in source(path), f"{row['id']} {path}: {marker}")
            locators.add((path, marker))
    require(set(counts) == set(INDEX["tasks"]), "task coverage")
    return {"entries_by_task": counts, "unique_locators": len(locators),
            "distinct_source_files": len({path for path, _ in locators})}


def assignment_keys(path):
    records = data(path)["assignments"]
    keys = {(row["asset_id"], row["scheme"]) for row in records}
    require(len(keys) == len(records), f"duplicate asset-track key: {path}")
    return keys


def check_gpt_research():
    export = data("07_evidence/phase_02/chat_access.json")
    require(export["phase_02_truncated"] and export["phase_04_truncated"], "retained export flags")
    require(all(export[key] is None for key in (
        "source_matrix", "raw_scores", "source_sensitivity_presets",
    )), "conversation export originally lacked these components")

    phase02 = "02_taxonomy/phase_02/"
    imported = assignment_keys(phase02 + "reconciliation/gpt-original.json")
    trial = assignment_keys(phase02 + "assignments.json")
    adjudicated = assignment_keys(phase02 + "reconciliation/audited-revision.json")
    rows = [len(keys) for keys in (imported, trial, adjudicated)]
    require(rows == [120, 150, 120] and imported == adjudicated <= trial, "Phase 02 version coverage")
    scores = data(phase02 + "reconciliation/score-comparison.json")["same_weight_comparison"]
    for author in ("gpt", "codex_on_gpt_preset"):
        require(scores["Default"][author]["A"] < scores["Default"][author]["E"],
                f"default comparison direction: {author}")
        require(scores["RetrievalPriority"][author]["A"] > scores["RetrievalPriority"][author]["E"],
                f"retrieval comparison direction: {author}")

    gpt = data("07_evidence/phase_03/gpt_v1.0/validation.json")
    require(gpt["totals"] == {"A": 310, "E": 332} and gpt["mapping_count"] == 226,
            "reconstruction structural receipt")
    phase03 = "02_taxonomy/phase_03/"
    versions = [len(data(path)["mappings"]) for path in (
        phase03 + "baseline/crosswalk.json", phase03 + "review/crosswalk.json",
        "02_taxonomy/m1/crosswalk.json",
    )]
    require(versions == [226, 226, 227], "Phase 03 and M1 version coverage")
    conflicts = data(phase03 + "review/conflict_register.json")["items"]
    require(len(conflicts) == 18, "Phase 03 independent conflicts")
    checkpoint = data("TASK_TRACKER.json")["gates"]
    require(checkpoint["G1"] == "passed_dual_track" and
            all(checkpoint[g] == "open" for g in ("G2", "G3", "G4", "G5")), "Gate scope")
    reviews = data("07_evidence/governance/m1_science_intake.json")["sources"]
    require(len({row["comment_id"] for row in reviews}) == 8, "registered review records")
    return {
        "archived_export_truncated": {"phase02": True, "phase04": True},
        "phase02_assignment_rows": dict(zip(("gpt_workbook", "codex_trial", "reviewed"), rows)),
        "weight_presets_compared_in_prior_record": len(scores),
        "phase03_nodes": gpt["totals"],
        "crosswalk_rows_by_version": dict(zip(("gpt_baseline", "codex_review", "m1_candidate"), versions)),
        "independent_phase03_conflict_records": len(conflicts),
        "registered_pr2_review_records": len(reviews),
        "gates_at_baseline": checkpoint,
    }


def check_leads():
    attempts = data("12_logs/codex_execution/acquisition/gpt-review-sources.json")["attempts"]
    gb_pdf = next(row for row in attempts if row["id"] == "GB-CAS-PDF")
    gb_catalogue = next(row for row in attempts if row["id"] == "GB-CATALOG")
    require(gb_pdf["http_status"] == 404 and gb_catalogue["http_status"] == 200,
            "national standard fallback receipt")

    scopus = data("11_validation/audit_reports/indexing_classification_next/verification.json")[
        "scopus_asjc"
    ]
    require(scopus["table_codes"] == 334 and
            all(scopus[k] == 0 for k in ("changed_code_label_or_area", "added_codes", "removed_codes"))
            and not scopus["named_production_release_and_separately_linked_workbook_verified"],
            "scope of ASJC table receipt")

    cases = data("02_taxonomy/phase_03/review/stress_cases.json")["cases"]
    geo = next(row for row in cases if row["case_id"] == "P03-18")
    require(geo["review_status"] == "revision_proposed" and
            (geo["gpt_a"], geo["gpt_e"]) == ("A06.03.03", "E02.02.01.03") and
            (geo["primary_a"], geo["primary_e"]) == ("A10.04.02", "E06.03.01.02") and
            geo["gpt_a"] in geo["a_competing_or_reference"] and
            geo["gpt_e"] in geo["e_competing_or_reference"],
            "GeoLifeCLEF fixed competition and occurrence distinction")

    prefix = data("11_validation/audit_reports/phase04_recovery_next/evidence.json")
    historic = prefix["historical_prefix"]
    registered = next(row for row in data("07_evidence/evidence_registry.json")["evidence"]
                      if row["id"] == historic["evidence_id"])
    require(historic["bytes_verified"] == registered["source_bytes"] == 39997 and
            historic["sha256_verified"] == registered["source_sha256"] and
            historic["historical_tail_status"] == "not_recovered", "known Phase 04 prefix limit")
    standard = prefix["independent_source"]
    require(standard["version"] == "1.0" and standard["http_status"] == 200 and
            standard["role"] == "public_primary_standard_supporting_metadata_method_only",
            "Croissant verification scope")

    head = data("11_validation/asset_pilot_precheck/live_receipts.json")["object_head"]
    reference = data("11_validation/asset_pilot_precheck_next/reference_review.json")
    checks = data("11_validation/asset_pilot_precheck_next/check_result.json")
    require(head["method"] == "HEAD" and head["status"] == 200 and
            head["content_length"] == "2552807" and reference["tile"] == "N00E006",
            "WorldCover header bound")
    require(reference["candidate"]["distribution"]["access"] == "not_public_per_publisher" and
            not reference["dataset_payload_fetched"] and not checks["g3_accepted"] and
            not checks["eligible_for_review"] and sum(checks["checks"].values()) == 1,
            "WorldCover reference and acceptance limit")

    return {
        "national_standard_original_http": gb_pdf["http_status"],
        "national_standard_publisher_catalogue_http": gb_catalogue["http_status"],
        "scopus_web_table_codes_in_prior_receipt": scopus["table_codes"],
        "scopus_production_and_workbook_verified": False,
        "geolifeclef_review": geo["review_status"],
        "phase04_registered_prefix_bytes": historic["bytes_verified"],
        "phase04_historical_tail": historic["historical_tail_status"],
        "croissant_recorded_source_locators": len(standard["locators"]),
        "worldcover_head_declared_bytes": int(head["content_length"]),
        "worldcover_documentation_checks_met": sum(checks["checks"].values()),
        "worldcover_documentation_checks_total": len(checks["checks"]),
        "worldcover_actual_payload_fetched": False,
        "worldcover_g3_accepted": False,
    }


def main():
    result = {
        "baseline": BASELINE,
        "index": check_index(),
        "task_15_01": check_gpt_research(),
        "task_15_04": check_leads(),
        "scope": "retained repository records and comparisons; no live retrieval or new scientific validation",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
