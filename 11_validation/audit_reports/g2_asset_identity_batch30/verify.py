"""Check fixed public publisher records and actual HEAD outcomes for two releases."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from collect import BASELINE, DRYAD, DRYAD_VERSION, GFZ_FILENAME, GFZ_INDEX, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def doi_relation(meta, kind, identifier):
    return any(item["relationType"] == kind and item["relatedIdentifier"] == identifier
               for item in meta["relatedIdentifiers"])


def gfz_scope(review):
    registry = observed("GFZ_REGISTRY")
    publisher = observed("GFZ_OWNER_METADATA")
    paper = observed("GFZ_ARTICLE")
    return (
        registry["doi"] == publisher["doi"] == review["data_doi"]
        and registry["version"] == publisher["version"] == review["archive_version"] == "1.1"
        and all({date["dateType"]: date["date"] for date in src["dates"]} == review["registered_dates"]
                for src in (registry, publisher))
        and all(src["rightsList"][0]["rightsIdentifier"].casefold() == review["licence"].casefold()
                for src in (registry, publisher))
        and review["licence"] == "CC-BY-NC-4.0"
        and paper["DOI"] == review["article_doi"] and paper["type"] == "journal-article"
        and all(doi_relation(src, "IsSupplementTo", review["article_doi"]) for src in (registry, publisher))
        and not review["open_data_header_proves_commercial_permission"]
        and review["publication_date_and_attachment_http_last_modified_are_distinct"]
    )


def gfz_file_matches(review):
    owner = observed("GFZ_OWNER")
    file = review["attachment"]
    result = RECORDS["GFZ_FILE"]
    h = result["headers"]
    index = urlsplit(GFZ_INDEX)
    return (
        owner["publisher_download_url_in_record"] and owner["publisher_primary_link_present"]
        and RECORDS["GFZ_PRIMARY"]["status"] == 302 and RECORDS["GFZ_DATA_REDIRECT"]["status"] == 301
        and RECORDS["GFZ_PRIMARY"]["redirect_host_path"] == [index.hostname, index.path.rstrip("/")]
        and RECORDS["GFZ_DATA_REDIRECT"]["redirect_host_path"] == [index.hostname, index.path]
        and observed("GFZ_INDEX")["listed_exact_file"] and file["name"] == GFZ_FILENAME
        and file["url"] == result["url"] == GFZ_INDEX + file["name"]
        and result["method"] == "HEAD" and result["status"] == file["anonymous_head_status"] == 200
        and int(h["Content-Length"]) == file["length_header_bytes"] and h["Content-Type"] == "application/zip"
        and h["Last-Modified"] == file["last_modified_header"] and h["ETag"] == file["etag_header"]
        and not file["file_contents_and_sha256_verified"]
    )


def dryad_role_matches(review, map_doi):
    publisher = observed("DRYAD_DATASET")
    registry = observed("DRYAD_REGISTRY")
    paper = observed("BIRD_ARTICLE")
    comparison_article = observed("GFZ_ARTICLE")["DOI"]
    return (
        review["dataset_doi"] == registry["doi"] and publisher["identifier"] == "doi:" + review["dataset_doi"]
        and paper["DOI"] == review["article_doi"]
        and any(item["relationship"] == review["author_publication_relationship"] == "primary_article"
                and item["identifier"] == "https://doi.org/" + paper["DOI"] for item in publisher["relatedWorks"])
        and doi_relation(registry, "IsCitedBy", review["article_doi"])
        and review["cited_gfz_article_doi"] == comparison_article != map_doi
        and {"doi": comparison_article, "citation_key": review["crossref_atlas_reference_key"]} in paper["exact_selected_references"]
        and not any(item["doi"].casefold() == map_doi for item in paper["exact_selected_references"])
        and not review["exact_gfz_archive_version_used_by_bird_dataset_verified"]
        and not review["actual_record_level_join_or_causal_effect_verified"]
        and not review["license_can_be_inherited_by_other_gfz_archive"]
    )


def dryad_version_files(review):
    registry = observed("DRYAD_REGISTRY")
    publisher = observed("DRYAD_DATASET")
    version = observed("DRYAD_VERSION")
    filelist = observed("DRYAD_FILES")
    official = {int(entry["metadata_path"].split("/")[-1]): entry for entry in filelist["files"]}
    return (
        publisher["official_version_path"] == review["archive_internal_version_path"] == DRYAD_VERSION
        and DRYAD + version["official_file_list"] == RECORDS["DRYAD_FILES"]["url"]
        and str(review["version_index"]) == registry["version"]
        and review["version_index"] == publisher["versionNumber"] == version["versionNumber"] == 9
        and review["published_calendar_date"] == publisher["publicationDate"] == version["publicationDate"]
        and review["api_visibility"] == publisher["visibility"] == version["visibility"] == "public"
        and review["api_version_status_verbatim"] == publisher["versionStatus"] == version["versionStatus"] == "submitted"
        and registry["rightsList"][0]["rightsIdentifier"].casefold() == review["archive_license"].casefold()
        and review["archive_license"] in publisher["license"]
        and len(official) == filelist["total"] == review["component_count"] == 10
        and all(entry["version_path"] == DRYAD_VERSION for entry in filelist["files"])
        and all(row["name"] == official[row["file_id"]]["name"]
                and row["size_bytes"] == official[row["file_id"]]["size"]
                and row["sha256_as_recorded_by_dryad"] == official[row["file_id"]]["digest"]
                and official[row["file_id"]]["digest_type"] == "sha-256" for row in review["selected_records"])
        and not review["publisher_file_digests_are_computed_against_local_payload"]
    )


def access_results(review):
    rows = {row["file_id"]: row for row in review["selected_records"]}
    official = {int(item["metadata_path"].split("/")[-1]): item for item in observed("DRYAD_FILES")["files"]}
    tests = ((489216, "DRYAD_GUIDE_WEB", "DRYAD_GUIDE_API"), (489215, "DRYAD_TRAITS_WEB", "DRYAD_TRAITS_API"))
    return all(
        RECORDS[web]["url"] == f"{DRYAD}/downloads/file_stream/{file_id}"
        and RECORDS[api]["url"] == DRYAD + official[file_id]["official_download_path"]
        and RECORDS[web]["status"] == rows[file_id]["anonymous_web_head"] == 403
        and RECORDS[api]["status"] == rows[file_id]["anonymous_api_head"] == 401
        and RECORDS[web]["method"] == RECORDS[api]["method"] == "HEAD"
        for file_id, web, api in tests
    )


def verify():
    gfz, dry = REVIEW["gfz"], REVIEW["dryad"]
    wrong_license = deepcopy(gfz)
    wrong_license["open_data_header_proves_commercial_permission"] = True
    wrong_source = deepcopy(dry)
    wrong_source["exact_gfz_archive_version_used_by_bird_dataset_verified"] = True
    wrong_access = deepcopy(dry)
    wrong_access["selected_records"][1]["anonymous_api_head"] = 200
    wrong_file_hash = deepcopy(dry)
    wrong_file_hash["publisher_file_digests_are_computed_against_local_payload"] = True
    checks = {
        "fixed_addresses_actual_access_outcomes_and_no_body_on_head": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(item["status"] for item in RECORDS.values()) == {200: 11, 403: 2, 401: 2, 302: 1, 301: 1}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET")
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "gfz_publisher_registry_rights_dates_and_exact_archive_file": gfz_scope(gfz) and gfz_file_matches(gfz),
        "dryad_v9_public_metadata_and_ten_component_entries": dryad_version_files(dry),
        "dryad_file_metadata_does_not_establish_anonymous_payload_access": access_results(dry),
        "bird_article_atlas_citation_does_not_prove_exact_gfz_dataset_version": dryad_role_matches(dry, gfz["data_doi"]),
        "negative_cases_reject_license_linkage_access_and_checksum_overclaims": (
            not gfz_scope(wrong_license) and not dryad_role_matches(wrong_source, gfz["data_doi"])
            and not access_results(wrong_access) and not dryad_version_files(wrong_file_hash)
        ),
        "no_payload_sensitive_observation_windows_or_gate_change": (
            REVIEW["selected_cases"] == 2 and REVIEW["mapping_index"] == 97 and REVIEW["limits"]["g2"] == "open"
            and REVIEW["limits"]["mapping_status"] == "same_local_conditions_candidate"
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and RECEIPTS["observation_location_or_window_records_retained"] == REVIEW["limits"]["observation_location_or_window_records_retained"] == 0
            and not REVIEW["limits"]["formal_admission"] and not REVIEW["limits"]["historical_mapping_changed"]
            and re.search(r'"(?:coordinates|latitude|longitude|geoLocations|methods|usageNotes)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
