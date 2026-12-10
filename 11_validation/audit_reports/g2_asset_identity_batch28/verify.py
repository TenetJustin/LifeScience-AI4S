"""Replay the water-model and observed-water-quality metadata evidence offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(name):
    return RECORDS[name]["observed"]


def usgs_record_roles(scope):
    records = observed("USGS_AUTHOR_RECORDS")
    return (
        records["section_anchor"] == "Sec13" and records["separate_author_dataset_link"]
        and [row["title"] for row in scope["author_record_groups"]] == records["author_record_groups"]
        and "6. Model outputs" in records["author_record_groups"]
        and "8. Metabolism estimates and predictors" in records["author_record_groups"]
        and not scope["record_groups_are_exact_download_file_manifest"]
        and not scope["direct_process_rate_measurements_verified"]
        and not scope["neon_water_quality_verified_as_usgs_input"]
    )


def usgs_identity(annual):
    registry = observed("USGS_DOI")
    article = observed("USGS_ARTICLE_CROSSREF")
    indexes = {fields["dateType"]: fields["date"] for fields in registry["dates"]}
    publication_date = [int(field) for field in annual["article_publication_date"].split("-")]
    return (
        annual["data_doi"] == registry["doi"] and annual["article_doi"] == article["DOI"] != annual["data_doi"]
        and article["published"]["date-parts"][0] == publication_date
        and annual["registered_issued_year"] == indexes["Issued"]
        and annual["title_study_interval"] in registry["titles"][0]["title"]
        and annual["structured_dataset_version"] is registry["version"] is None
        and any(entry["relationType"] == "IsCitedBy" and entry["relatedIdentifier"] == article["DOI"]
                for entry in registry["relatedIdentifiers"])
        and any(entry["id"].casefold() == annual["data_doi"] for entry in article["relation"]["references"])
        and registry["url"].endswith("/" + annual["sciencebase_item_id"])
    )


def neon_edition(scope):
    registry = observed("NEON_DOI")
    publisher = observed("NEON_RELEASE_PAGE")
    product = observed("NEON_PRODUCT_API")
    release = observed("NEON_RELEASE_API")
    dates = {fields["dateType"]: fields["date"] for fields in registry["dates"]}
    return (
        scope["release_doi"] == registry["doi"] and publisher["identifier"] == "https://doi.org/" + scope["release_doi"]
        and release["productDoi"] == publisher["identifier"] == product["matched_release"]["productDoi"]["url"]
        and scope["product_id"] == product["productCode"] == release["productCode"]
        and scope["release"] == publisher["version"] == registry["version"] == release["release"]
        and scope["issued_date"] == dates["Issued"] and scope["data_collection"] == dates["Collected"]
        and scope["publisher_api_generation_datetime"] == release["generation_date"]
        and scope["public_metadata_release_catalogue_verified"] and not scope["anonymous_payload_route_tested"]
        and not scope["file_manifest_verified"]
        and "In-situ, sensor-based measurements" in release["observation_anchors"]
        and "dissolved oxygen" in release["observation_anchors"] and not scope["represents_metabolism_rate_or_flux"]
    )


def neon_license_boundary(scope):
    registry = observed("NEON_DOI")
    issuer = observed("NEON_RELEASE_PAGE")
    change = observed("NEON_EFFECTIVE_NOTICE")["anchors"]
    prior = observed("NEON_PRIOR_COPIES")["anchors"]
    return (
        scope["datacite_rights_label"] == registry["rightsList"][0]["rightsIdentifier"] == "cc0 1.0"
        and scope["publisher_release_page_current_license"] == issuer["license"] == "https://spdx.org/licenses/CC-BY-4.0"
        and scope["publisher_policy_effect_date"] == "2026-06-30" and "June 30, 2026" in change
        and "sign in or use an API token to download NEON data" in change and scope["new_download_login_or_token_required"]
        and bool(prior) and scope["prior_license_only_for_actual_pre_change_acquisition"]
        and not scope["publisher_release_calendar_date_proves_copy_acquisition"] and not scope["particular_copy_rights_resolved"]
    )


def verify():
    usgs, neon = REVIEW["usgs"], REVIEW["neon"]
    wrong_manifest = deepcopy(usgs)
    wrong_manifest["record_groups_are_exact_download_file_manifest"] = True
    wrong_input = deepcopy(usgs)
    wrong_input["neon_water_quality_verified_as_usgs_input"] = True
    wrong_measure = deepcopy(neon)
    wrong_measure["represents_metabolism_rate_or_flux"] = True
    wrong_license = deepcopy(neon)
    wrong_license["publisher_release_calendar_date_proves_copy_acquisition"] = True
    checks = {
        "official_fixed_sources_and_actual_access_outcomes": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(item["status"] for item in RECORDS.values()) == {200: 9, 403: 2}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint[:2] for key, endpoint in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["status"] == 200)
        ),
        "usgs_data_and_article_reciprocal_doi_identity": usgs_identity(usgs),
        "usgs_author_record_groups_and_source_manifest_blocker": (
            usgs_record_roles(usgs)
            and usgs["public_sciencebase_metadata_http"] == RECORDS["USGS_SCIENCEBASE"]["status"] == 403
            and usgs["usgs_mirror_metadata_http"] == RECORDS["USGS_DATA_CATALOG"]["status"] == 403
            and usgs["registered_license_assertion"] is None and observed("USGS_DOI")["rightsList"] == []
            and not usgs["file_urls_sizes_or_payload_rights_verified"]
        ),
        "neon_release_confirmed_across_publisher_api_page_and_doi": neon_edition(neon),
        "neon_publisher_and_doi_license_divergence_scope_verified": neon_license_boundary(neon),
        "negative_cases_reject_invented_manifest_exact_input_concentration_as_flux_and_old_license_transfer": (
            not usgs_record_roles(wrong_manifest) and not usgs_record_roles(wrong_input)
            and not neon_edition(wrong_measure) and not neon_license_boundary(wrong_license)
        ),
        "no_payload_no_coordinates_no_causal_or_gate_claim": (
            REVIEW["mapping_index"] == 95 and REVIEW["selected_scientific_cases"] == 2
            and RECEIPTS["research_payload_requests"] == REVIEW["transaction_limits"]["research_payload_requests"] == 0
            and RECEIPTS["site_coordinate_records_retained"] == REVIEW["transaction_limits"]["site_coordinate_records_retained"] == 0
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates|siteCodes)"\s*:', json.dumps(RECEIPTS), re.I) is None
            and REVIEW["transaction_limits"]["g2"] == "open"
            and REVIEW["transaction_limits"]["mapping_status"] == "same_local_conditions_candidate"
            and not any(REVIEW["transaction_limits"][field] for field in ("matching_subject_matter_confirms_exact_lineage",
                        "association_claims_promoted_to_causal", "formal_asset_admission"))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
