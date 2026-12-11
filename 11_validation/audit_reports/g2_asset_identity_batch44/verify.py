"""Replay release, redirect, correction and rights evidence for the Defra yearbook."""

from collections import Counter
from copy import deepcopy
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import subprocess
from urllib.parse import urljoin

from collect import BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}
ODS = "application/vnd.oasis.opendocument.spreadsheet"


def observed(key):
    return ROWS[key]["observed"]


def edition(case):
    year = case["period"]
    volume = observed(f"DEFRA_{year}_VOLUME")
    chapter = observed(f"DEFRA_{year}_CROPS")
    return (
        case["publication_local_date"] == volume["first_published_at"].split("T")[0]
        and case["chapter_content_id"] == chapter["content_id"]
        and volume["title"] == f"Agriculture in the United Kingdom {year}"
        and any(row["title"] == "Chapter 7: Crops" and row["url"] == chapter["base_path"]
                for row in volume["selected_chapter_cards"])
        and chapter["listed_ods_urls"] == [ROWS[case["chapter_listed_ods_id"]]["url"]]
        and not case["historical_file_obtained"]
    )


def distribution(case):
    current = ROWS[case["rolling_catalogue_current_workbook"]]
    stated = [ROWS[f"CROPS_{year}_LISTED_HEAD"] for year in (2024, 2025)]
    headers = current["headers"]
    return (
        stated[0]["url"] != stated[1]["url"] and not case["both_listed_urls_are_same_initial_reference"]
        and case["both_listed_urls_redirect_to_same_file"]
        and all(row["status"] == 301 and row["method"] == "HEAD"
                and urljoin(row["url"], row["headers"]["Location"]) == current["url"] for row in stated)
        and current["status"] == 200 and headers["Content-Type"] == ODS
        and int(headers["Content-Length"]) == case["current_file_bytes"] == 179811
        and current["url"].endswith("/" + case["current_file_name"])
        and parsedate_to_datetime(headers["Last-Modified"]).date().isoformat() == case["current_service_date_as_utc_day"] == "2026-07-02"
        and not case["published_table_equivalence_verified"]
        and not case["current_file_version_id_or_content_hash_verified"]
    )


def revision(case):
    parent = observed("DEFRA_2025_VOLUME")
    crops = observed("DEFRA_2025_CROPS")
    livestock = observed("DEFRA_2025_LIVESTOCK")
    latest_note = parent["recorded_update_notes"][0]
    rolling = observed("DEFRA_ROLLING_CATALOGUE")
    file = ROWS["LIVESTOCK_2025_HEAD"]
    return (
        case["date_local"] == "2026-09-03"
        and latest_note["public_timestamp"].startswith(case["date_local"])
        and "Poultry data in Chapter 8" in latest_note["note"]
        and case["annual_report_update_mentions_chapter_eight"]
        and case["rolling_data_notice_mentions_chapters"] == [8, 14]
        and rolling["september_correction_specifies_other_chapters"]
        and case["crops_chapter_has_parent_update_timestamp"]
        and parent["public_updated_at"] == crops["public_updated_at"] == livestock["public_updated_at"]
        and all(latest_note["note"].find(word) == -1 for word in ("Crops", "Chapter 7"))
        and not case["explicit_2026_09_03_crop_value_revision_verified"]
        and livestock["listed_ods_urls"] == [file["url"]]
        and file["status"] == 200 and file["url"].endswith("/" + case["revised_livestock_attachment"])
        and int(file["headers"]["Content-Length"]) == case["revised_livestock_attachment_bytes"] == 142436
        and not case["link_to_specific_changed_worksheet_row_verified"]
    )


def rejects(predicate, instance, key, invalid):
    altered = deepcopy(instance)
    altered[key] = invalid
    return not predicate(altered)


def verify():
    limits, versions, shared, notice, rights = (REVIEW[key] for key in ("limits", "editions", "distribution", "revision", "rights"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "exact_http_methods_with_restricted_attachment_requests": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 11, 301: 3, 403: 1}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == entry[:2] for key, entry in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "official_published_years_chapter_attachments_and_shared_alias_destination": (
            "英国 2024 农业年鉴第 7 章" in prior and [d["period"] for d in versions] == [2024, 2025]
            and all(edition(case) for case in versions) and distribution(shared)
        ),
        "distinct_chapter_correction_is_not_attributed_to_crop_table": revision(notice),
        "rolling_catalogue_and_public_permission_statement": (
            all(observed("DEFRA_ROLLING_CATALOGUE").values())
            and urljoin(ROWS["DEFRA_SERIES_OLD_HEAD"]["url"], ROWS["DEFRA_SERIES_OLD_HEAD"]["headers"]["Location"])
            == ROWS["DEFRA_ROLLING_CATALOGUE"]["url"]
            and all(all(observed(f"DEFRA_{year}_PUBLIC").values()) for year in (2024, 2025))
            and rights["public_both_volumes_framework"] == "Open Government Licence v3.0, except where otherwise stated"
            and rights["government_reuse_terms_public"] and observed("GOV_TERMS")["government_general_reuse_rule"]
            and rights["issuer_legal_deed_access_status"] == ROWS["OGL_DIRECT"]["status"] == 403
            and not rights["workbook_specific_exception_checked"]
        ),
        "negative_examples_reject_current_file_identity_and_misassigned_correction": (
            rejects(distribution, shared, "published_table_equivalence_verified", True)
            and rejects(revision, notice, "explicit_2026_09_03_crop_value_revision_verified", True)
            and rejects(edition, versions[0], "historical_file_obtained", True)
        ),
        "no_payload_sensitive_records_or_gates": (
            limits["spreadsheet_body_requests"] == RECEIPTS["spreadsheet_body_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[k] for k in ("individual_values_positions_or_experimental_details_retained",
                                           "formal_admission", "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
