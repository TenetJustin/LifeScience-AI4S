"""Offline verification of the fixed UKBMS publisher metadata and HEAD receipts."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, COLLECTION, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {entry["id"]: entry for entry in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def release_matches(item):
    prefix = item["source_prefix"]
    owner = observed(prefix + "_OWNER")
    registered = observed(prefix + "_DOI")
    catalogue_period = owner["temporalExtents"][0]
    return (
        item["uuid"] == owner["id"] and item["doi"] == registered["doi"]
        and item["doi"] in {entry["code"] for entry in owner["resourceIdentifiers"]}
        and str(item["year_label"]) in owner["title"] == registered["titles"][0]["title"]
        and item["datacite_structured_version"] is registered["version"] is None
        and item["publisher_publication_date"] == owner["datasetReferenceDate"]["publicationDate"]
        and registered["publicationYear"] == 2025
        and item["catalogue_extent"] == f"{catalogue_period['begin']}/{catalogue_period['end']}"
        and item["distribution_field_format"] == owner["distributionFormats"][0]["type"] == "text/csv"
        and not item["is_absolute_population_size"] and not item["is_multispecies_composite"]
    )


def file_header_matches(item, receipt):
    return (
        receipt["url"] == item["url"] and receipt["method"] == "HEAD"
        and receipt["status"] == item["head_status"] == 200
        and receipt["headers"]["Content-Disposition"] == f'attachment; filename="{item["name"]}"'
        and "Content-Length" not in receipt["headers"] and "ETag" not in receipt["headers"]
        and item["bytes"] is None and item["digest"] is None and "metadata_sha256" not in receipt
    )


def distribution_matches(item):
    prefix = item["source_prefix"]
    owner = observed(prefix + "_OWNER")
    landing = observed(prefix + "_LANDING")
    download = next(entry for entry in owner["onlineResources"] if entry["function"] == "download")
    support = next(entry for entry in owner["onlineResources"] if entry["function"] == "information")
    gate = RECORDS[prefix + "_GATE"]
    return (
        item["distribution_landing_url"] == download["url"] == gate["redirect_to"]
        and download["eidcDistribution"] and not support["eidcDistribution"]
        and gate["status"] == 302 and gate["method"] == "HEAD"
        and landing["download_prompt"] and landing["zip_links"] == [item["content_zip"]["url"]]
        and support["url"] == item["support_zip"]["url"] != item["content_zip"]["url"]
        and not item["internal_file_manifest_verified"]
        and file_header_matches(item["content_zip"], RECORDS[prefix + "_DATA_HEAD"])
        and file_header_matches(item["support_zip"], RECORDS[prefix + "_SUPPORT_HEAD"])
    )


def lineage_is_bounded(review):
    boundary = review["lineage_boundary"]
    coll, trend = review["releases"]
    owner = observed("TRENDS_OWNER")
    registry = observed("TRENDS_DOI")
    registered_doi_relations = {entry["relatedIdentifier"] for entry in registry["relatedIdentifiers"]}
    return (
        "annual Collated Indices for each species" in owner["lineage"]
        and "a relative measure of butterfly abundance across sites" in observed("COLLATED_OWNER")["description_anchors"]
        and "linear trends, over varying time periods, for the Collated Indices of individual butterfly species" in owner["description_anchors"]
        and coll["doi"] not in registered_doi_relations
        and all(entry["target"] != coll["uuid"] for entry in owner["relationships"])
        and trend["doi"] != coll["doi"]
        and not boundary["exact_derivation_relation_verified"]
        and not boundary["species_level_coverage_or_counts_verified"]
        and not boundary["raw_observation_sources_replaced_by_indices"]
    )


def rights_are_bounded(review):
    auth = review["authorization"]
    conditions = observed("EIDC_TERMS")["anchors"]
    return (
        auth["resource_specific_license"] in conditions
        and "the citation, including the Digital Object Identifier" in conditions
        and "attribution statement should be included with any information or images derived" in conditions
        and auth["publisher_requires_complete_citation_including_doi"]
        and auth["publisher_requires_derived_information_or_image_attribution"]
        and RECORDS["GENERAL_OGL"]["status"] == auth["general_ogl_url_status"] == 403
        and all(observed(item["source_prefix"] + "_OWNER")["licences"][0]["uri"] == auth["terms_url"]
                and observed(item["source_prefix"] + "_DOI")["rightsList"][0]["rightsUri"] == auth["terms_url"]
                for item in review["releases"])
        and "Please read and complete our Data Request Form" in observed("REQUEST_TERMS")["anchors"]
        and auth["raw_data_request_form_required_per_publisher"]
        and not auth["archive_license_transfers_to_unobtained_raw_records"]
        and not auth["application_submitted"]
    )


def verify():
    releases = REVIEW["releases"]
    parent = observed("COLLECTION")
    members = {identity["code"] for item in parent["selected_members"] for identity in item["resourceIdentifiers"]}
    wrong_distribution = deepcopy(releases[0])
    wrong_distribution["content_zip"], wrong_distribution["support_zip"] = wrong_distribution["support_zip"], wrong_distribution["content_zip"]
    wrong_lineage = deepcopy(REVIEW)
    wrong_lineage["lineage_boundary"]["exact_derivation_relation_verified"] = True
    wrong_rights = deepcopy(REVIEW)
    wrong_rights["authorization"]["archive_license_transfers_to_unobtained_raw_records"] = True
    wrong_date = deepcopy(releases[1])
    wrong_date["publisher_publication_date"] = "2024-12-31"
    checks = {
        "fixed_request_addresses_and_payload_boundaries": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(item["status"] for item in RECORDS.values()) == {200: 13, 302: 2, 403: 1}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint[:2] for key, endpoint in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET" and item["status"] == 200)
        ),
        "two_exact_editions_coverage_publication_and_group_role_distinct": (
            len(releases) == len({item["doi"] for item in releases}) == 2
            and all(release_matches(item) for item in releases)
            and releases[0]["publisher_publication_date"] != releases[1]["publisher_publication_date"]
        ),
        "publisher_landing_archives_and_support_urls_verified_separately": all(distribution_matches(item) for item in releases),
        "same_collection_without_inferred_exact_input_release": (
            REVIEW["collection"]["uuid"] == parent["id"] == COLLECTION
            and REVIEW["collection"]["title"] == parent["title"]
            and {item["doi"] for item in releases} <= members
            and all(any(relation["target"] == COLLECTION for relation in observed(item["source_prefix"] + "_OWNER")["relationships"])
                    for item in releases)
            and not REVIEW["collection"]["shared_collection_proves_exact_file_lineage"] and lineage_is_bounded(REVIEW)
        ),
        "specific_license_provenance_citation_and_raw_access_boundaries": rights_are_bounded(REVIEW),
        "negative_cases_reject_zip_role_exact_lineage_license_transfer_and_year_confusion": (
            not distribution_matches(wrong_distribution) and not lineage_is_bounded(wrong_lineage)
            and not rights_are_bounded(wrong_rights) and not release_matches(wrong_date)
        ),
        "no_payload_or_gate_approval": (
            REVIEW["selected_case_count"] == 2 and REVIEW["mapping_index"] == 89
            and REVIEW["limits"]["g2"] == "open" and REVIEW["limits"]["mapping_status"] == "same_local_conditions_candidate"
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["data_payloads_fetched"] == RECEIPTS["form_submissions"] == 0
            and not any(REVIEW["limits"][flag] for flag in (
                "changes_to_historical_mappings", "file_contents_or_exact_hashes_checked", "formal_asset_admission"))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
