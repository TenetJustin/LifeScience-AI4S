"""Replay identity and evidence-role decisions from the recorded public responses."""
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, ONS_FILENAME, PVR_ANCHORS, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["sources"]}


def worldcover_role(case):
    pvr = RECORDS["ESA_PVR"]["observed"]["anchor_present"]
    method = RECORDS["CGLS_CROSSREF"]["observed"]
    return (
        case["target_tile"] == "N00E006" and case["map_release"] == "2021 v200"
        and case["comparison_map_release"] == "2020 v100"
        and case["visual_comparators"] == ["2020 v100", "Google Earth VHR images", "Sentinel-2 median composites"]
        and set(pvr) == set(PVR_ANCHORS) and all(pvr.values())
        and case["historical_method_paper_doi"] == method["DOI"] == "10.1016/j.rse.2021.112686"
        and method["title"] == [PVR_ANCHORS["p24_method_citation_title"]]
        and case["historical_method_paper_type"] == method["type"] == "journal-article"
        and method["published"]["date-parts"] == [[2021, 12]] and method["relation"] == {}
        and case["historical_report_head_status"] == RECORDS["ESA_OLD_PVR_HEAD"]["status"] == 503
        and not any(case[key] for key in (
            "statistical_reference_public", "visual_comparison_reference_is_tile_truth",
            "historical_method_paper_is_sample_release", "map_difference_used_as_observed_land_cover_change",
            "local_independent_labels_verified", "local_label_access_or_license_verified"))
    )


def ons_release_scope(case):
    bulletin = RECORDS["ONS_BULLETIN"]["observed"]
    edition = RECORDS["ONS_EDITION"]["observed"]
    file = RECORDS["ONS_XLSX_HEAD"]
    terms = RECORDS["ONS_TERMS"]["observed"]
    return (
        case["coverage_edition_year"] == 2023
        and case["bulletin_date"] == bulletin["displayed_release_date"] == "10 October 2024"
        and case["catalogue_displayed_date"] == edition["displayed_release_date"] == "25 September 2026"
        and bulletin["dataset_series_link"] and bulletin["series_referenced_at_bulletin_release"]
        and bulletin["selected_workbook_links"] == []
        and edition["dataset_series_link"] and edition["latest_version_heading"] and edition["previous_dates_purpose"]
        and edition["selected_workbook_links"] == [{"url": file["url"], "edition_label": case["catalogue_file_label"]}]
        and case["catalogue_file_label"] == "Latest"
        and file["status"] == 200 and file["method"] == "HEAD"
        and file["headers"]["Content-Type"].split(";")[0] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        and file["headers"]["Content-Disposition"] == f'attachment; filename="{ONS_FILENAME}"'
        and case["distribution_filename"] == ONS_FILENAME
        and case["head_etag"] == file["headers"]["ETag"]
        and file["headers"]["Last-Modified"] is None and file["headers"]["Content-Length"] is None
        and all(case[key] is None for key in (
            "file_revision_date", "file_bytes", "file_content_hash", "distribution_version_immutable_id"))
        and bulletin["ogl_footer"] and edition["ogl_footer"] and terms["ogl_general_terms"]
        and bulletin["ogl_footer_url"] == edition["ogl_footer_url"] == terms["ogl_footer_url"]
        and "except where otherwise stated" in case["catalogue_rights_statement"]
        and not case["file_specific_exceptions_or_training_terms_independently_verified"]
        and not case["bulletin_and_file_content_equality_verified"]
        and not case["true_service_exposure_verified"]
    )


def reject_replacement(predicate, case, key, value):
    modified = deepcopy(case)
    modified[key] = value
    return not predicate(modified)


def verify():
    limits, worldcover, ons = (REVIEW[key] for key in ("limits", "worldcover", "ons"))
    checks = {
        "baseline_allowlist_and_captured_headers": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and set(SOURCES) == set(RECORDS)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == expected for key, expected in SOURCES.items())
            and sum(row["status"] == 200 for row in RECORDS.values()) == 6
            and all(re.fullmatch(r"[0-9a-f]{64}", row["source_document_sha256"])
                    for row in RECORDS.values() if row["method"] == "GET")
            and all("source_document_sha256" not in row for row in RECORDS.values() if row["method"] == "HEAD")
        ),
        "worldcover_separate_statistics_visual_comparison_and_article_scope": worldcover_role(worldcover),
        "ons_edition_latest_attachment_bulletin_and_rights_scope": ons_release_scope(ons),
        "reject_visual_comparator_and_old_method_paper_as_new_sample_release": (
            reject_replacement(worldcover_role, worldcover, "visual_comparison_reference_is_tile_truth", True)
            and reject_replacement(worldcover_role, worldcover, "historical_method_paper_is_sample_release", True)
            and reject_replacement(worldcover_role, worldcover, "map_difference_used_as_observed_land_cover_change", True)
        ),
        "reject_inferred_bulletin_file_dates_rights_and_hash": (
            reject_replacement(ons_release_scope, ons, "file_revision_date", ons["bulletin_date"])
            and reject_replacement(ons_release_scope, ons, "file_revision_date", ons["catalogue_displayed_date"])
            and reject_replacement(ons_release_scope, ons, "file_content_hash", ons["head_etag"])
            and reject_replacement(ons_release_scope, ons, "file_specific_exceptions_or_training_terms_independently_verified", True)
        ),
        "no_payload_authentication_or_gate_changes": (
            limits["g2"] == limits["g3"] == "open"
            and not limits["historical_mapping_changed"] and not limits["formal_admission"]
            and limits["research_payload_requests"] == RECEIPTS["research_payload_requests"] == 0
            and limits["authenticated_requests"] == RECEIPTS["authenticated_requests"] == 0
            and re.search(r'"(?:coordinates|longitude|latitude)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, indent=2))
    raise SystemExit(0 if outcome["passed"] else 1)
