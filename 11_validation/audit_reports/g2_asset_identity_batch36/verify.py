"""Replay edition dates, explicit revision scope and QOF output roles offline."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import ANCHORS, BASELINE, PUBLISHERS, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {entry["id"]: entry for entry in RECEIPTS["sources"]}
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ASSET_ROLES = {
    "QOF_2022_NAT_REG": ("2022-23", "mixed_national_and_regional", "at regional and national level"),
    "QOF_2023_NAT_REG_V11": ("2023-24", "mixed_national_and_regional", "at regional and national level"),
    "QOF_2023_CARDIO_PRACTICE_V11": ("2023-24", "mixed_cardiovascular_gp_practice", "cardiovascular group, at GP practice level"),
    "QOF_2023_ACHIEVEMENT_ONLY": ("2023-24", "achievement_all_practice_domains", "Achievement at practice level, all domains"),
    "QOF_2024_NAT_REG": ("2024-25", "mixed_national_and_regional", "at regional and national level"),
}


def asset_identity(candidate):
    publisher, keys = next((parent, children) for parent, children in PUBLISHERS.items()
                           if candidate["source_id"] in children)
    source_id = candidate["source_id"]
    period, role, title_part = ASSET_ROLES[source_id]
    web_file = RECORDS[source_id]
    publisher_card = RECORDS[publisher]["observed"]["selected_resource_cards"][source_id]
    headers = web_file["headers"]
    version = "v1.1" if web_file["url"].endswith("-v1.1.xlsx") else None
    return (
        candidate["period"] == period and candidate["role"] == role
        and candidate["filename_version"] == version
        and source_id in keys and web_file["method"] == "HEAD" and web_file["status"] == 200
        and web_file["url"] == web_file["effective_url"] == publisher_card["url"]
        and title_part in publisher_card["title"] and f"QOF {period}:" in publisher_card["title"]
        and headers["Content-Type"].split(";")[0] == XLSX
        and int(headers["Content-Length"]) == candidate["bytes"]
        and bool(headers["Last-Modified"]) and re.fullmatch(r'"[0-9a-f]+-\d+"', headers["ETag"]) is not None
    )


def correction_scope(case):
    expected = ["QOF_2023_NAT_REG_V11", "QOF_2023_CARDIO_PRACTICE_V11"]
    publisher = RECORDS["QOF_CURRENT_EDITION"]["observed"]
    return (
        case["reporting_period"] == "2023-24" and case["notice_date"] == "2024-09-03"
        and case["indicator_id"] == "CHOL001"
        and case["publisher_stated_change"] == "description in column headers"
        and case["confirmed_current_filenames_version_label"] == "v1.1"
        and case["objects"] == expected
        and sorted(RECORDS[key]["url"] for key in expected) == publisher["displayed_links_matching_corrected_file_stems"]
        and all(RECORDS[key]["headers"]["Last-Modified"].startswith("Tue, 03 Sep 2024") for key in expected)
        and case["original_same_year_workbook_locator"] is None
        and case["original_same_year_workbook_version_label"] is None
        and not case["worksheet_rows_or_numerical_change_verified"]
        and not case["notice_applies_to_2024_25"]
    )


def denominator_scope(case):
    return (
        case["concept"] == "registered population based on GP practice list sizes"
        and case["date_policy"] == "1 April immediately following the reporting year ending 31 March"
        and case["age_specific_registers_use_matching_age_subsets"]
        and case["previous_example_indicator"] == "LD003" and case["changed_example_indicator"] == "LD004"
        and case["example_register_coding_changed"] and case["example_description_unchanged"]
        and not any(case[key] for key in ("example_directly_comparable_across_change",
                                          "prevalence_role_inferred_for_achievement_only_file",
                                          "resident_population_or_service_effect_inferred"))
    )


def rejects(predicate, case, field, value):
    altered = deepcopy(case)
    altered[field] = value
    return not predicate(altered)


def verify():
    correction = REVIEW["correction"]
    denominator = REVIEW["denominator_and_comparability"]
    limits = REVIEW["limits"]
    old = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_review_path']}"], cwd=ROOT, text=True))
    old_case = next(case for case in old["metadata_cases"] if case["id"] == REVIEW["case"])
    checks = {
        "allowlisted_meta_pages_and_no_workbook_body_fetch": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and not RECEIPTS["redirects_followed"] and limits["redirects_followed"] is False
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == value for key, value in SOURCES.items())
            and all(row["status"] == 200 and row["url"] == row["effective_url"] for row in RECORDS.values())
            and all(("catalogue_body_sha256" in row) == (row["method"] == "GET") for row in RECORDS.values())
        ),
        "official_anchor_checks": all(
            set(RECORDS[key]["observed"]["anchors"]) == set(anchors)
            and all(RECORDS[key]["observed"]["anchors"].values()) for key, anchors in ANCHORS.items()
        ),
        "three_independent_reporting_periods": (
            [(row["reporting_period"], row["publication_date"], row["issuer_page_id"]) for row in REVIEW["editions"]] == [
                ("2022-23", "2023-09-07", "QOF_PRIOR_EDITION"),
                ("2023-24", "2024-08-29", "QOF_CURRENT_EDITION"),
                ("2024-25", "2025-08-28", "QOF_LATER_EDITION"),
            ]
        ),
        "five_issuer_cards_and_file_responses": (
            len(REVIEW["assets"]) == len(ASSET_ROLES)
            and {asset["source_id"] for asset in REVIEW["assets"]} == set(ASSET_ROLES)
            and all(asset_identity(asset) for asset in REVIEW["assets"])
        ),
        "same_year_description_notice_and_unknown_prior_file": correction_scope(correction),
        "registered_denominator_and_actual_noncomparability": denominator_scope(denominator),
        "reject_claims_of_numerical_change_active_original_file_or_later_notice": (
            rejects(correction_scope, correction, "worksheet_rows_or_numerical_change_verified", True)
            and rejects(correction_scope, correction, "original_same_year_workbook_locator", SOURCES["QOF_2022_NAT_REG"][1])
            and rejects(correction_scope, correction, "notice_applies_to_2024_25", True)
        ),
        "reject_equating_populations_comparability_and_achievement_roles": (
            rejects(denominator_scope, denominator, "example_directly_comparable_across_change", True)
            and rejects(denominator_scope, denominator, "resident_population_or_service_effect_inferred", True)
            and rejects(denominator_scope, denominator, "prevalence_role_inferred_for_achievement_only_file", True)
        ),
        "classification_and_gates_unchanged": (
            REVIEW["mapping_index"] == 151 and old_case["candidate_paths"] == REVIEW["candidate_paths"]
            and limits["workbook_body_requests"] == RECEIPTS["workbook_body_requests"] == 0
            and not any(limits[key] for key in ("formal_admission", "sensitive_records_retained", "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
