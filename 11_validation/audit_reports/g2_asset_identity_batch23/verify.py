"""Replay the identity, role and permissions evidence from the fixed source receipts."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, SOURCES, SST_DIRECTORY, SST_FILE_NAME


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def related(record, predicate, target):
    return any(item["relationType"] == predicate and item["relatedIdentifier"] == target
               for item in record["relatedIdentifiers"])


def official_manifest_matches(review):
    entries = {item["name"]: item for item in observed("SAL_ARCHIVE")["files"]}
    files = review["files"]
    return (
        len(files) == len(entries) == len({file["name"] for file in files}) == 3
        and all(file["bytes"] == entries[file["name"]]["bytes"]
                and file["repository_md5"] == entries[file["name"]]["repository_md5"]
                and re.fullmatch(r"md5:[0-9a-f]{32}", file["repository_md5"]) for file in files)
        and all(RECORDS[file["head"]]["method"] == "HEAD" and RECORDS[file["head"]]["status"] == 200
                and RECORDS[file["head"]]["url"] == entries[file["name"]]["url"]
                and int(RECORDS[file["head"]]["headers"]["Content-Length"]) == file["bytes"]
                for file in files if file["head"])
    )


def code_scope_matches(record):
    archive_source = observed("SAL_OLD_CODE_LINK")
    article_source = observed("SAL_PLOS_CODE_LINK")
    return (
        record["github_repository_numeric_id"] == archive_source["id"] == article_source["id"]
        and record["canonical_repository"] == archive_source["full_name"] == article_source["full_name"]
        and RECORDS["SAL_OLD_CODE_LINK"]["resolved_url"].endswith(f"/repositories/{archive_source['id']}")
        and RECORDS["SAL_PLOS_CODE_LINK"]["url"].endswith(record["paper_label"])
        and record["archive_label"].split("/")[-1] in observed("SAL_ARCHIVE")["author_anchors"]
        and record["paper_label"].split("/")[-1] in observed("SAL_AUTHOR_ARTICLE")["anchors"]
        and record["code_license_from_repository_metadata"] is archive_source["license"] is article_source["license"] is None
        and not record["inherits_archive_license_automatically"]
        and not record["exact_code_commit_run_by_article_verified"]
    )


def role_scope_matches(case):
    return (
        f"Data extracted from {case['temperature_input']}" in observed("SAL_ARCHIVE")["author_anchors"]
        and "CoralTemp" in observed("SAL_AUTHOR_ARTICLE")["anchors"]
        and "associations were weak" in observed("SAL_AUTHOR_ARTICLE")["anchors"]
        and case["mapping_96_competes_with_100"] and not case["oisst_used_by_study_verified"]
        and not case["paired_values_or_causal_recovery_verified"]
    )


def daily_object_matches(case):
    day = case["daily_file"]
    head = RECORDS[day["head_receipt"]]
    directory = observed(day["official_listing"])
    return (
        day["name"] == SST_FILE_NAME and day["name"] in directory["anchors"]
        and head["url"] == SST_DIRECTORY + day["name"] and head["method"] == "HEAD"
        and day["anonymous_head_status"] == head["status"] == 200
        and day["header_bytes"] == int(head["headers"]["Content-Length"])
        and day["header_etag"] == head["headers"]["ETag"]
        and day["header_last_modified"] == head["headers"]["Last-Modified"]
        and day["encoded_date"].replace("-", "") in day["name"] and day["filename_release_token"] in day["name"]
        and day["verified_payload_digest"] is None and not case["archive_bitwise_immutability_verified"]
    )


def verify():
    sal = REVIEW["salish"]
    noaa = REVIEW["noaa_oisst"]
    archive = observed("SAL_ARCHIVE")
    sal_doi = observed("SAL_DATACITE")
    noaa_doi = observed("SST_DATA_DOI")
    code_record = sal["code_locator_history"]
    bad_role = deepcopy(sal)
    bad_role["oisst_used_by_study_verified"] = True
    bad_code = deepcopy(code_record)
    bad_code["inherits_archive_license_automatically"] = True
    bad_date = deepcopy(noaa)
    bad_date["daily_file"]["encoded_date"] = "2021-01-02"
    bad_content = deepcopy(noaa)
    bad_content["daily_file"]["verified_payload_digest"] = "fictional_digest"
    checks = {
        "fixed_sources_actual_status_and_public_metadata_only": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(item["status"] for item in RECORDS.values()) == {200: 17}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET")
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "salish_fixed_version_concept_authors_article_and_dataset_rights": (
            sal["archive_doi"] == archive["doi"] == sal_doi["doi"]
            and sal["concept_doi"] == archive["concept"]
            and sal["native_release_label"] == observed("SAL_NATIVE")["version_label"] == "v1"
            and sal["structured_version_field"] is archive["structure_version"] is sal_doi["version"] is None
            and sal["issued"] == archive["issued"] == sal_doi["dates"][0]["date"]
            and related(sal_doi, "IsVersionOf", sal["concept_doi"])
            and related(observed("SAL_CONCEPT"), "HasVersion", sal["archive_doi"])
            and [item["doi"] for item in observed("SAL_HISTORY")["releases"]] == [sal["archive_doi"]]
            and sal["article_doi"] == observed("SAL_ARTICLE_DOI")["DOI"] != sal["archive_doi"]
            and observed("SAL_ARTICLE_DOI")["published-online"]["date-parts"][0] == [2025, 12, 2]
            and sal["article_online"] == "2025-12-02" and sal["article_declares_exact_archive"]
            and sal["archive_doi"] in observed("SAL_AUTHOR_ARTICLE")["anchors"]
            and sal["dataset_license"] == archive["license"] == sal_doi["rightsList"][0]["rightsIdentifier"]
            and not sal["underlying_source_terms_verified"]
        ),
        "salish_component_manifest_and_observed_access_heads": official_manifest_matches(sal),
        "salish_old_code_and_paper_code_locator_agree_without_license_inheritance": code_scope_matches(code_record),
        "salish_scientific_inputs_and_competing_endpoints": role_scope_matches(sal),
        "noaa_v2_1_product_article_citation_and_unknown_license_field": (
            noaa["registered_doi"] == noaa_doi["doi"]
            and f"Version {noaa['product_release']}" in noaa_doi["titles"][0]["title"]
            and noaa["registered_structured_version"] is noaa_doi["version"] is None
            and "OISST v2.1 replaced v2 on April 1, 2020" in observed("SST_PRODUCT")["anchors"]
            and "V2 stopped production on April 26, 2020" in observed("SST_PRODUCT")["anchors"]
            and noaa["owner_replacement_date"] == "2020-04-01" and noaa["owner_v2_production_end_date"] == "2020-04-26"
            and noaa["registered_record_id"] in noaa_doi["url"] == RECORDS["SST_OWNER_RECORD"]["url"]
            and noaa["method_article_doi"].casefold() == observed("SST_ARTICLE_DOI")["DOI"].casefold() != noaa["registered_doi"]
            and noaa["owner_citation_requires_used_subset"] and "[indicate subset used]" in observed("SST_OWNER_RECORD")["anchors"]
            and noaa_doi["rightsList"] == [] and noaa["registered_license"] is None
            and not noaa["data_license_inferred_from_metadata_visibility"]
        ),
        "noaa_exact_daily_header_separate_from_payload_identity": daily_object_matches(noaa),
        "negative_inputs_reject_source_substitution_license_transfer_date_or_digest_claim": (
            not role_scope_matches(bad_role) and not code_scope_matches(bad_code)
            and not daily_object_matches(bad_date) and not daily_object_matches(bad_content)
        ),
        "g2_no_payload_and_no_admission": (
            RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and REVIEW["limits"]["g2"] == "open" and REVIEW["selected_cases"] == 2
            and not any(REVIEW["limits"][key] for key in ("mapping_conditions_changed", "underlying_observations_examined", "formal_asset_admission"))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
