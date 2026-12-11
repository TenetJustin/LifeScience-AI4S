"""Replay the two publisher DOI aliases, release records and permission cutover."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, BUNDLE, COMPONENT, DOIS, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return ROWS[key]["observed"]


def component_scope(case):
    item = observed("COMPONENT_PRODUCT")
    return (
        case["product_code"] == item["productCode"] == COMPONENT
        and case["portal_name"] == item["productName"] == "Carbon dioxide flux"
        and case["api_catalogue_status"] == item["productStatus"] == "FUTURE"
        and case["api_release_count"] == item["all_reported_release_count"] == 0
        and item["publisher_estimated_flux"]
        and case["publisher_reports_contained_in_bundle"] and item["publisher_identifies_bundle"]
        and case["publisher_reports_no_standalone_download"] and item["publisher_says_no_standalone_download"]
        and not any(case[key] for key in ("standalone_release_verified_by_portal_head",
                                          "using_inherited_doi_as_independent_dataset_allowed",
                                          "measured_flux_independently_verified"))
    )


def release_scope(version):
    year = version["year"]
    family = observed("BUNDLE_PRODUCT")
    release = observed("RELEASE_" + year)
    registry = observed("REGISTRY_" + year)
    match = next(row for row in family["selected_frozen_releases"] if row["release"] == version["version"])
    metadata = release["selected_products"]
    named_doi = "https://doi.org/" + version["doi"]
    component_page = observed("COMPONENT_PAGE_" + year)["datasets"][0]
    bundle_page = observed("BUNDLE_PAGE_" + year)["datasets"][0]
    by_type = {date["dateType"]: date["date"] for date in registry["dates"]}
    return (
        version["version"] == release["release"] == registry["version"]
        and version["doi"] == registry["doi"] == DOIS[year]
        and version["issued"] == by_type["Issued"] and version["collection_window"] == by_type["Collected"]
        and match["generationDate"] == release["generationDate"] == version["api_generation"]
        and metadata == [{"productCode": BUNDLE, "productName": "Bundled data products - eddy covariance", "productDoi": named_doi}]
        and match["productDoi"]["url"] == named_doi
        and ROWS["DOI_HEAD_" + year]["status"] == 302
        and ROWS["DOI_HEAD_" + year]["headers"]["Location"] == registry["url"] == ROWS["BUNDLE_PAGE_" + year]["url"]
        and ROWS["COMPONENT_HEAD_" + year]["status"] == 200
        and ROWS["COMPONENT_HEAD_" + year]["headers"]["Content-Type"].split(";")[0] == "text/html"
        and component_page["identifier"] == bundle_page["identifier"] == named_doi
        and COMPONENT in component_page["name"] and BUNDLE in bundle_page["name"]
        and registry["titles"][0]["title"].endswith("(" + BUNDLE + ")")
    )


def rights_scope(case):
    content = observed("ACCESS_AND_PERMISSION_CHANGE")
    pre_change = observed("PRE_CHANGE_COPY_SCOPE")
    return (
        case["publisher_change_announced"] == "2026-06-30"
        and all(content.values()) and all(pre_change.values())
        and all(observed("REGISTRY_" + year)["rightsList"][0]["rightsIdentifier"] == case["registry_rights_as_seen"] == "cc0 1.0"
                for year in DOIS)
        and all(observed("BUNDLE_PAGE_" + year)["datasets"][0]["license"]
                == case["current_portal_licence_as_seen"] == "https://spdx.org/licenses/CC-BY-4.0" for year in DOIS)
        and case["publisher_requires_authentication_for_new_downloads"]
        and case["previous_public_domain_scope_applies_to_actual_pre_change_copies"]
        and not case["old_registry_rights_alone_prove_new_download_cc0"]
        and not case["specific_copy_acquisition_or_reuse_verified"]
    )


def rejects(rule, case, key, value):
    altered = deepcopy(case)
    altered[key] = value
    return not rule(altered)


def verify():
    bundle, component, rights, limits = (REVIEW[k] for k in ("bundle", "component", "rights", "limits"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "exact_requests_and_redirect_results": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 14, 302: 2}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == decl[:2] for key, decl in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "component_identity_bound_to_bundle": "DP4.00067.001" in prior and component_scope(component),
        "two_fixed_bundle_releases_and_nonindependent_portal_aliases": (
            bundle["product_code"] == observed("BUNDLE_PRODUCT")["productCode"] == BUNDLE
            and bundle["api_catalogue_status"] == observed("BUNDLE_PRODUCT")["productStatus"] == "ACTIVE"
            and [row["year"] for row in bundle["releases"]] == ["2025", "2026"]
            and all(release_scope(release) for release in bundle["releases"])
            and bundle["portal_component_page_carries_bundle_doi_in_both_versions"]
            and not bundle["release_level_dates_prove_component_level_coverage"]
        ),
        "publisher_permission_cutover_and_original_registry_values": rights_scope(rights),
        "negative_examples_reject_duplicate_doi_identity_and_retroactive_download_rights": (
            rejects(component_scope, component, "standalone_release_verified_by_portal_head", True)
            and rejects(component_scope, component, "using_inherited_doi_as_independent_dataset_allowed", True)
            and rejects(rights_scope, rights, "old_registry_rights_alone_prove_new_download_cc0", True)
        ),
        "no_site_file_or_gate_changes": (
            limits["site_collection_or_file_body_requests"] == RECEIPTS["site_collection_or_file_body_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[key] for key in ("component_members_or_file_hash_verified", "historical_mapping_changed",
                                                "formal_admission", "record_level_or_operational_evidence_retained"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates|siteCodes)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    outcome = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(outcome, indent=2))
    raise SystemExit(0 if outcome["passed"] else 1)
