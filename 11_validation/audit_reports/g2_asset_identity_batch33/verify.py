"""Reconcile frozen NHS publication, distribution and rights evidence offline."""
from copy import deepcopy
from datetime import date
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import subprocess

from collect import ANCHORS, BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["sources"]}
EDITION = RECORDS["NHS_EDITION"]["observed"]


def timeline(case):
    correction = case["subnational_age_specific_rate_correction"]
    restatement = case["population_census_restatement"]
    dashboard = case["dashboard"]
    return (
        case["edition"] == "England 2022"
        and case["original_bulletin_publication_date"] == "2024-10-17"
        and correction["announced"] == "2024-11-12"
        and correction["affected_tables"] == [1, 2, 3, 4]
        and correction["corrected_components"] == ["Government office regions", "Cancer alliances", "Integrated care boards"]
        and not correction["numerator_change_confirmed"]
        and correction["file_release_date_from_http_last_modified"] is None
        and restatement["announced"] == "2025-06-05"
        and restatement["diagnosis_years"] == [2012, 2022] and restatement["reference_census_year"] == 2021
        and restatement["publicly_stated_quantities"] == ["incidence counts", "incidence rates"]
        and restatement["download_geography"] == "England only"
        and restatement["download_quantities"] == ["counts", "age-standardised rates"]
        and not restatement["individual_cell_or_change_direction_verified"]
        and dashboard["documented_available_years"] == [2001, 2023]
        and dashboard["documented_regional_compare_years"] == [2013, 2022]
        and dashboard["region_scope_evidence"] and not dashboard["matching_snapshot_or_export_verified"]
        and dashboard["rate_unit"] == "new cancer registrations per 100,000 population"
        and dashboard["age_standardisation"] == "weighted average of age-specific rates"
    )


def release_objects(case):
    roles = {
        "NHS_CURRENT_ZIP": ("new_june_2025", "rebased_download_archive", "NEW, published June 2025", "application/zip"),
        "NHS_HISTORICAL_ODS_ZIP": ("superseded", "historical_opendocument_archive", "SUPERSEEDED", "application/zip"),
        "NHS_HISTORICAL_CSV_ZIP": ("superseded", "historical_machine_readable_archive", "SUPERSEEDED", "application/zip"),
        "NHS_HISTORICAL_METADATA_ZIP": ("superseded", "historical_companion_metadata_archive", "SUPERSEEDED", "application/zip"),
        "NHS_APPENDIX_ODS": ("no_supersession_label", "cancer_group_definition_appendix", "Appendix A - cancer group definitions", "application/vnd.oasis.opendocument.spreadsheet"),
    }
    if len(case) != len(roles) or {row["source_id"] for row in case} != set(roles):
        return False
    etags = set()
    for row in case:
        key = row["source_id"]
        record = RECORDS[key]
        status, role, official_label, mime = roles[key]
        link = EDITION["selected_release_links"][key]
        headers = record["headers"]
        modified = parsedate_to_datetime(headers["Last-Modified"]).date()
        announcement = REVIEW["publication"]["population_census_restatement" if key == "NHS_CURRENT_ZIP" else "subnational_age_specific_rate_correction"]["announced"]
        if not (
            record["method"] == "HEAD" and record["status"] == 200
            and row["publisher_status"] == status and row["role"] == role
            and link["url"] == record["url"] == record["effective_url"]
            and link["official_card"].startswith(official_label)
            and headers["Content-Type"] == mime
            and int(headers["Content-Length"]) == row["content_length"]
            and re.fullmatch(r'"[0-9a-f]{32}(?:-\d+)?"', headers["ETag"])
            and modified <= date.fromisoformat(announcement)
        ):
            return False
        etags.add(headers["ETag"])
    return len(etags) == len(roles)


def rights(case):
    return (
        case["publisher_release_links_via_licence_metadata"]
        and EDITION["licence_metadata"] == [RECORDS["NHS_TERMS"]["url"]]
        and case["source_term"] == "current version of the Open Government Licence, except where specified"
        and case["attribution_required"] and case["commercial_use_under_site_and_ogl_terms"]
        and not case["archive_internal_exceptions_checked"]
        and case["independent_training_permission_determination"] is None
    )


def reject_timeline(group, field, value):
    altered = deepcopy(REVIEW["publication"])
    altered[group][field] = value
    return not timeline(altered)


def verify():
    limits = REVIEW["limits"]
    prior = REVIEW["baseline_reconciliation"]
    original = subprocess.check_output(["git", "show", f"{BASELINE}:{prior['previous_path']}"], cwd=ROOT, text=True)
    wrong_archives = deepcopy(REVIEW["release_objects"])
    wrong_archives[0]["publisher_status"] = "superseded"
    wrong_rights = deepcopy(REVIEW["rights"])
    wrong_rights["independent_training_permission_determination"] = True
    checks = {
        "allowlisted_public_pages_and_file_head_only": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and len(RECEIPTS["sources"]) == len(RECORDS) == len(SOURCES)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == entry for key, entry in SOURCES.items())
            and all(row["status"] == 200 for row in RECORDS.values())
            and all(("catalogue_sha256" in row) == (row["method"] == "GET") for row in RECORDS.values())
        ),
        "official_page_source_anchors": all(
            set(RECORDS[key]["observed"]["anchor_present"]) == set(anchors)
            and all(RECORDS[key]["observed"]["anchor_present"].values()) for key, anchors in ANCHORS.items()
        ),
        "separate_bulletin_correction_restatement_and_dashboard": timeline(REVIEW["publication"]),
        "five_file_roles_and_head_checks": release_objects(REVIEW["release_objects"]),
        "publisher_reuse_rules_scope_and_credit": rights(REVIEW["rights"]),
        "prior_record_preserved": (
            REVIEW["mapping_index"] == 151 and REVIEW["candidate_paths"] == ["A07.09.01", "E03.05.01.01"]
            and prior["previous_sentence"] in original and not limits["historical_mapping_changed"]
        ),
        "negative_examples_reject_numerator_file_date_geography_and_dashboard_conflation": (
            reject_timeline("subnational_age_specific_rate_correction", "numerator_change_confirmed", True)
            and reject_timeline("subnational_age_specific_rate_correction", "file_release_date_from_http_last_modified", "2024-11-11")
            and reject_timeline("population_census_restatement", "download_geography", "England and subnational")
            and reject_timeline("dashboard", "matching_snapshot_or_export_verified", True)
        ),
        "negative_examples_reject_supersession_and_unverified_training_permission": (
            not release_objects(wrong_archives) and not rights(wrong_rights)
        ),
        "no_payload_or_formal_admission": (
            limits["research_payload_requests"] == RECEIPTS["research_payload_requests"] == 0
            and limits["authenticated_requests"] == RECEIPTS["authenticated_requests"] == 0
            and not any(limits[key] for key in ("formal_admission", "archive_members_verified",
                                                "archive_content_digests_computed", "permanent_version_id_verified"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
