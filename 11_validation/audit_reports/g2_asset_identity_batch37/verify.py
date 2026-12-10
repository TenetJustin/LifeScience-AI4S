"""Validate the independent SEER identities and permission boundaries offline."""

from collections import Counter
from copy import deepcopy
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
FILES = {
    "CSR_2017_OVERVIEW": ("CSR_2017_EDITION", "overview", "Overview in a single PDF"),
    "CSR_2017_PREVALENCE_TOPIC": ("CSR_2017_EDITION", "public_topic_prevalence", "Cancer Prevalence"),
    "CSR_2018_OVERVIEW": ("CSR_2018_EDITION", "overview", "Overview"),
    "CSR_2018_CASE_DEATH_COUNT_APPENDIX": (
        "CSR_2018_EDITION", "reported_counts_appendix_2014_2018", "Number of Incidence Cases/Deaths, 2014-2018"),
    "CSR_2018_STANDARD_ERROR_APPENDIX": (
        "CSR_2018_EDITION", "reported_rate_uncertainty_appendix_2014_2018", "Standard Errors of Incidence/Death Rates, 2014-2018"),
}


def component_scope(component):
    key = component["evidence"]
    record = RECORDS[key]
    owner, role, title = FILES[key]
    issuer = RECORDS[owner]["observed"]["issuer_links"][key]
    headers = record["headers"]
    return (
        component["owner_edition"] == owner and component["role"] == role
        and issuer["labels"] == [title] and record["url"] == issuer["url"] == record["effective_url"]
        and record["status"] == 200 and record["method"] == "HEAD"
        and headers["Content-Type"] == "application/pdf"
        and int(headers["Content-Length"]) == component["bytes"]
        and re.fullmatch(r'"[0-9a-f]+-[0-9a-f]+"', headers["ETag"]) is not None
    )


def boundaries(case):
    alias = RECORDS["CSR_2018_CANONICAL_ALIAS"]
    explorer = RECORDS["SEER_EXPLORER_LANDING"]
    edition = RECORDS["CSR_2018_EDITION"]
    return (
        case["prior_report_site_or_subsite_count_as_cited"] == 29
        and case["2018_edition_remaining_chapters_count"] == 5
        and case["site_specific_statistics_moved_to_seer_explorer_from"] == "2021-04-15"
        and alias["status"] == 302 and alias["headers"]["Location"] == edition["url"]
        and explorer["status"] == 301 and explorer["headers"]["Location"].endswith("/explorer/application.html")
        and not any(case[key] for key in (
            "explorer_landing_is_fixed_release_snapshot", "same_named_overview_is_identical_across_versions",
            "exact_source_database_for_individual_published_estimates_verified", "header_last_modified_is_issuer_release_date"))
    )


def rights_scope(case):
    return (
        case["nci_declares_report_public_domain"] and case["nci_allows_report_copying_without_permission"]
        and case["source_citation_appreciated"]
        and case["research_database_requires_separate_request_and_agreements_under_current_access_page"]
        and not case["report_rights_transfer_to_underlying_research_database"]
        and not case["historical_2020_release_terms_or_specific_training_clearance_verified"]
    )


def rejects(rule, case, key, value):
    modified = deepcopy(case)
    modified[key] = value
    return not rule(modified)


def verify():
    limits = REVIEW["limits"]
    prior = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_case_path']}"], cwd=ROOT, text=True))
    prior_case = next(row for row in prior["metadata_cases"] if row["id"] == REVIEW["case"])
    requested_components = REVIEW["components"]
    source_rights = REVIEW["rights"]
    product = REVIEW["product_boundary"]
    old_overview = RECORDS["CSR_2017_OVERVIEW"]
    new_overview = RECORDS["CSR_2018_OVERVIEW"]
    checks = {
        "fixed_allowlist_methods_statuses_and_no_redirect_following": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and not RECEIPTS["redirects_followed"] and not limits["redirects_followed"]
            and set(RECORDS) == set(SOURCES)
            and all((row["method"], row["url"]) == SOURCES[key] for key, row in RECORDS.items())
            and all(row["url"] == row["effective_url"] for row in RECORDS.values())
            and Counter(row["status"] for row in RECORDS.values()) == {200: 9, 301: 1, 302: 1}
            and all(("catalogue_sha256" in row) == (row["method"] == "GET") for row in RECORDS.values())
        ),
        "official_page_claims": all(
            set(RECORDS[key]["observed"]["anchors"]) == set(anchors)
            and all(RECORDS[key]["observed"]["anchors"].values()) for key, anchors in ANCHORS.items()
        ),
        "independent_publication_days_and_source_submission_months": (
            [(row["edition_label"], row["publication_date"], row["input_submission_month"]) for row in REVIEW["editions"]]
            == [("1975-2017", "2020-04-15", "2019-11"), ("1975-2018", "2021-04-15", "2020-11")]
            and [row["issuer_page"] for row in REVIEW["editions"]] == ["CSR_2017_EDITION", "CSR_2018_EDITION"]
        ),
        "precise_issue_components_and_unrelated_service_dates": (
            len(requested_components) == len(FILES)
            and {row["evidence"] for row in requested_components} == set(FILES)
            and all(component_scope(row) for row in requested_components)
            and old_overview["url"].split("/")[-1] == new_overview["url"].split("/")[-1]
            and old_overview["headers"]["ETag"] != new_overview["headers"]["ETag"]
            and [parsedate_to_datetime(x["headers"]["Last-Modified"]).date().isoformat()
                 for x in (old_overview, new_overview)] == ["2021-04-15", "2022-04-15"]
        ),
        "archived_report_versus_explorer_and_database": boundaries(product) and rights_scope(source_rights),
        "negative_examples_reject_explorer_snapshot_file_date_database_rights": (
            rejects(boundaries, product, "explorer_landing_is_fixed_release_snapshot", True)
            and rejects(boundaries, product, "header_last_modified_is_issuer_release_date", True)
            and rejects(rights_scope, source_rights, "report_rights_transfer_to_underlying_research_database", True)
            and rejects(component_scope, requested_components[1], "owner_edition", "CSR_2018_EDITION")
        ),
        "inherited_paths_and_no_payload_or_gate_changes": (
            REVIEW["mapping_index"] == 151 and REVIEW["candidate_paths"] == prior_case["candidate_paths"]
            and limits["database_and_report_file_bodies_requested"] == RECEIPTS["database_and_report_file_bodies_requested"] == 0
            and not any(limits[key] for key in ("sensitive_records_retained", "record_level_contents_verified",
                                                "historical_mapping_changed", "formal_admission"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
