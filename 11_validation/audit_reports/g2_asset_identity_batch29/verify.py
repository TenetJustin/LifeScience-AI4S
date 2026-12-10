"""Replay selected SeaFlux and NOAA archive identity and access receipts offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, NOAA_DERIVED, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def relation(record, predicate, identifier):
    return any(item["relationType"] == predicate and item["relatedIdentifier"] == identifier
               for item in record["relatedIdentifiers"])


def manifest(record):
    return {item["name"]: item for item in record["inventory"]}


def same_label_still_different(case):
    earlier = case["other_record_same_version_and_issued"]
    versions = {item["doi"]: item for item in observed("SEA_HISTORY")["same_label_releases"]}
    now = versions[case["dataset_doi"]]
    other = versions[earlier["doi"]]
    first, second = manifest(now), manifest(other)
    grid_name = next(file["name"] for file in case["verified_attachment_heads"] if file["id"] == "SEA_GRID_HEAD")
    changed = [name for name in sorted(first.keys() | second.keys())
               if first.get(name, {}).get("archive_md5") != second.get(name, {}).get("archive_md5")]
    return (
        now["doi"] != other["doi"] and now["version"] == other["version"] == case["release_version"] == earlier["version"]
        and now["issued"] == other["issued"] == case["issued"] == earlier["issued"]
        and changed == earlier["changed_manifest_names"] == [grid_name]
        and second[grid_name]["archive_md5"] == earlier["earlier_gridded_manifest_md5"] != first[grid_name]["archive_md5"]
        and second[grid_name]["size_bytes"] == earlier["earlier_gridded_manifest_size_bytes"] != first[grid_name]["size_bytes"]
        and relation(observed("SEA_CONCEPT_DOI"), "HasVersion", other["doi"])
        and not earlier["may_be_substituted_for_exact_author_release"]
    )


def sea_file_matches(item):
    official = manifest(observed("SEA_ARCHIVE"))[item["name"]]
    result = RECORDS[item["id"]]
    return (
        result["method"] == "HEAD" and result["status"] == 200 and result["url"] == official["url"]
        and int(result["headers"]["Content-Length"]) == official["size_bytes"] == item["size_bytes"]
        and result["headers"]["Content-Disposition"] == f"attachment; filename={item['name']}"
        and official["archive_md5"] == item["archive_md5"]
        and re.fullmatch(r"md5:[0-9a-f]{32}", item["archive_md5"]) is not None
        and "metadata_sha256" not in result
    )


def noaa_quote_and_scope(case):
    registry = observed("NOAA_DOI")
    owner = observed("NOAA_OWNER")
    return (
        case["dataset_doi"] == registry["doi"]
        and case["accession"] in registry["url"] and case["owner_metadata_catalogue"] == RECORDS["NOAA_OWNER"]["url"]
        and case["structured_version"] is registry["version"] is None
        and case["dataset_doi_license_declaration"] is None and registry["rightsList"] == []
        and "[indicate subset used]" in owner["anchors"] and "Accessed [date]" in owner["anchors"]
        and case["owner_usage_terms_require_indicating_used_subset_and_access_date_in_citation"]
        and case["owner_disclaimer_observed"]
        and "calculated from in situ oceanographic subsurface profile data" in owner["anchors"]
        and not case["public_headers_prove_reuse_license"] and not case["reported_content_or_change_is_boundary_energy_flux"]
        and not case["individual_in_situ_observations_or_actual_file_values_examined"]
        and not case["http_header_dates_prove_immutable_release_history"] and not case["payload_hash_verified"]
    )


def noaa_file_matches(item):
    head = RECORDS[item["id"]]
    h = head["headers"]
    return (
        observed("NOAA_OWNER")["official_https_directory_link"] and observed("NOAA_ROOT_INDEX")["derived_path_present"]
        and item["name"] in observed("NOAA_DERIVED_INDEX")["selected_filenames"]
        and head["url"] == NOAA_DERIVED + item["name"] and head["method"] == "HEAD" and head["status"] == 200
        and h["Content-Type"] == "application/x-netcdf"
        and int(h["Content-Length"]) == item["size_bytes"] and h["ETag"] == item["http_etag"]
        and h["Last-Modified"] == item["http_last_modified"] and "metadata_sha256" not in head
    )


def verify():
    sea = REVIEW["seaflux"]
    noaa = REVIEW["noaa_ocean_heat"]
    publisher = observed("SEA_ARCHIVE")
    registry = observed("SEA_RELEASE_DOI")
    article = observed("SEA_ARTICLE_DOI")
    bad_release = deepcopy(sea)
    bad_release["other_record_same_version_and_issued"]["may_be_substituted_for_exact_author_release"] = True
    bad_file = deepcopy(noaa["verified_attachment_heads"][0])
    bad_file["id"] = noaa["verified_attachment_heads"][1]["id"]
    bad_rights = deepcopy(noaa)
    bad_rights["public_headers_prove_reuse_license"] = True
    bad_quantity = deepcopy(noaa)
    bad_quantity["reported_content_or_change_is_boundary_energy_flux"] = True
    statuses = Counter(item["status"] for item in RECORDS.values())
    checks = {
        "fixed_metadata_and_head_scope_with_observed_access_outcomes": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and statuses == {200: 16, 301: 1} and RECORDS["NOAA_LANDING"]["status"] == 301
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET" and item["status"] == 200)
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "seaflux_exact_version_role_article_and_rights_description": (
            sea["dataset_doi"] == publisher["doi"] == registry["doi"]
            and sea["concept_doi"] == publisher["concept_doi"] and relation(registry, "IsVersionOf", sea["concept_doi"])
            and sea["release_version"] == publisher["version"] == registry["version"] == observed("SEA_NATIVE")["version"]
            and sea["issued"] == publisher["issued"] == registry["dates"][0]["date"]
            and sea["archive_license"] == publisher["license"] == registry["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
            and sea["archive_file_count"] == len(publisher["inventory"]) == 9
            and relation(registry, "IsCitedBy", sea["preprint_doi_in_archive_registry"])
            and sea["author_article_doi"] == article["DOI"]
            and any(item["id"] == sea["preprint_doi_in_archive_registry"] for item in article["relation"]["has-preprint"])
            and sea["article_exact_data_availability_link_verified"] and observed("SEA_AUTHOR_RECORD")["author_archive_link_seen"]
            and not sea["underlying_input_product_licenses_verified_separately"]
        ),
        "seaflux_same_label_and_date_do_not_establish_identical_release": same_label_still_different(sea),
        "seaflux_attachment_heads_and_model_versus_state_roles": (
            len(sea["verified_attachment_heads"]) == 3 and all(sea_file_matches(item) for item in sea["verified_attachment_heads"])
            and "globally integrated sea-air CO2 fluxes" in publisher["authors_public_anchors"]
            and "downloaded from various sources" in publisher["authors_public_anchors"]
            and not sea["source_state_table_is_flux_measurement"]
            and not sea["physical_output_contains_inferred_biological_contribution_by_itself"]
            and not sea["direct_flux_observations_or_payload_hashes_verified"]
        ),
        "noaa_accession_and_fixed_current_objects_with_citation_and_license_limits": (
            len({item["name"] for item in noaa["verified_attachment_heads"]}) == 2
            and all(noaa_file_matches(item) for item in noaa["verified_attachment_heads"])
            and noaa_quote_and_scope(noaa)
        ),
        "negative_examples_reject_same_tag_substitution_wrong_attachment_and_license_or_flux_equivalence": (
            not same_label_still_different(bad_release) and not noaa_file_matches(bad_file)
            and not noaa_quote_and_scope(bad_rights) and not noaa_quote_and_scope(bad_quantity)
        ),
        "no_payload_coordinates_causal_or_gate_approval": (
            REVIEW["mapping_index"] == 95 and REVIEW["scientific_cases_reviewed"] == 2
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and RECEIPTS["station_coordinate_records_retained"] == REVIEW["limits"]["station_coordinate_records_retained"] == 0
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
            and REVIEW["limits"]["g2"] == "open" and REVIEW["limits"]["mapping_status"] == "same_local_conditions_candidate"
            and not any(REVIEW["limits"][key] for key in ("formal_asset_admission", "biological_cause_or_driver_attributed", "historical_mapping_changed"))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
