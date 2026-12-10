"""Replay named USDA versions, patch and rights evidence offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import ANCHORS, ARTICLE_DOI, BASELINE, CATALOGUED, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {row["id"]: row for row in RECEIPTS["sources"]}
FDC_CARDS = {
    "SR28_FDC_ASCII": ("sr28_full_ascii_archive", "SR28ASC.zip"),
    "SR28_FDC_PATCH": ("sr28_may_2016_patch", "SR28UPD0516.zip"),
    "SR28_FDC_DOCUMENTATION": ("sr28_technical_documentation", "PDF Documentation"),
    "SR_LEGACY_FDC_JSON": ("2018_final_json_archive", "April 2018 (JSON)"),
    "SR_LEGACY_FDC_CSV": ("2018_final_csv_archive", "April 2018 (CSV)"),
}


def edition_scope(old, new):
    return (
        old["edition"] == "SR28" and old["first_issued_month"] == "2015-09"
        and old["revision_month"] == "2016-05"
        and old["cited_edition"] == "Release 28 (Slightly revised). Version Current: May 2016."
        and old["separate_patch_role"] == "May 2016 patch"
        and not old["archive_ascii_is_original_unmodified_2015_bytes_verified"]
        and new["edition"] == "SR Legacy" and new["issued_month"] == "2018-04"
        and new["publisher_final_standard_reference_release"]
        and not any(new[key] for key in ("identical_to_earlier_sr28_or_patch", "json_and_csv_semantic_equivalence_verified",
                                        "dietary_intake_or_health_outcome_verified"))
    )


def compare_file_pairs(details):
    cards = ROWS["USDA_RELEASE_CATALOGUE"]["observed"]["selected_catalogue_cards"]
    all_ids = {*CATALOGUED, "SR28_ARS_ASCII", "SR28_ARS_PATCH"}
    if set(details) != all_ids or len(details) != 7:
        return False
    for source, component in details.items():
        headers = ROWS[source]["headers"]
        if not (
            ROWS[source]["status"] == 200 and ROWS[source]["method"] == "HEAD"
            and int(headers["Content-Length"]) == component["bytes"]
            and headers["ETag"] and headers["Last-Modified"]
        ):
            return False
    for source, (role, label) in FDC_CARDS.items():
        if not (details[source]["role"] == role and cards[source]["url"] == ROWS[source]["url"]
                and cards[source]["label"] == label):
            return False
    for fdc, ars in (("SR28_FDC_ASCII", "SR28_ARS_ASCII"), ("SR28_FDC_PATCH", "SR28_ARS_PATCH")):
        if not (
            ROWS[fdc]["url"].split("/")[-1] == ROWS[ars]["url"].split("/")[-1]
            and details[fdc]["role"] == details[ars]["role"]
            and details[fdc]["bytes"] == details[ars]["bytes"]
            and ROWS[fdc]["headers"]["ETag"] != ROWS[ars]["headers"]["ETag"]
            and ROWS[fdc]["headers"]["Last-Modified"] != ROWS[ars]["headers"]["Last-Modified"]
        ):
            return False
    return True


def rights_scope(case):
    paper = ROWS["ARTICLE_PUBLISHER_REGISTRATION"]["observed"]
    return (
        case["fdc_data_stated_licence"] == "CC0 1.0" and case["source_credit_requested"]
        and not case["separate_sr28_ars_file_specific_grant_verified"]
        and case["paper_doi"] == paper["DOI"] == ARTICLE_DOI and paper["type"] == "journal-article"
        and case["paper_month"] == "2022-03" and paper["published"]["date-parts"] == [[2022, 3]]
        and [case["paper_copyright_notice"]] == paper["publisher_copyright"] and paper["relation"] == {}
        and ROWS["USDA_DATA_DOCUMENTATION"]["observed"]["link_to_general_fdc_paper"]
        and case["paper_role"] == "USDA FDC documentation cites this paper as a general overview"
        and not case["paper_is_fixed_data_archive_or_file_specific_license"]
    )


def rejects(predicate, base, key, value):
    modified = deepcopy(base)
    modified[key] = value
    return not predicate(modified)


def verify():
    limits = REVIEW["limits"]
    old, new = REVIEW["earlier_release"], REVIEW["later_release"]
    rights = REVIEW["rights_and_references"]
    components = {row["source"]: row for row in REVIEW["components"]}
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_evidence']}"], cwd=ROOT, text=True)
    wrong_patch = deepcopy(components)
    wrong_patch["SR28_FDC_PATCH"]["role"] = "2018_final_csv_archive"
    return {
        "fixed_allowlist_status_and_no_redirect_or_body": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 11, 404: 2}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
            and limits["archive_or_pdf_body_requests"] == RECEIPTS["archive_or_pdf_body_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
        ),
        "official_views_and_prior_scope": (
            all(set(ROWS[key]["observed"]["anchors"]) == set(anchors) and all(ROWS[key]["observed"]["anchors"].values())
                for key, anchors in ANCHORS.items())
            and all(code in prior for code in REVIEW["candidate_paths"])
        ),
        "edition_date_and_patch_scope": edition_scope(old, new),
        "component_cards_legacy_formats_and_two_server_pairs": (
            len(REVIEW["components"]) == len(components) and compare_file_pairs(components)
        ),
        "data_cc0_paper_copyright_and_suggested_citation_separated": rights_scope(rights),
        "negative_examples_reject_unmodified_first_snapshot_wrong_patch_or_paper_license": (
            not compare_file_pairs(wrong_patch)
            and rejects(lambda older: edition_scope(older, new), old, "archive_ascii_is_original_unmodified_2015_bytes_verified", True)
            and rejects(lambda later: edition_scope(old, later), new, "json_and_csv_semantic_equivalence_verified", True)
            and rejects(rights_scope, rights, "paper_is_fixed_data_archive_or_file_specific_license", True)
        ),
        "no_payload_content_equivalence_or_gate_changes": (
            not any(limits[k] for k in ("formal_admission", "historical_mapping_changed",
                                       "same_file_bytes_proved_between_servers", "record_level_values_or_transformations_verified"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
