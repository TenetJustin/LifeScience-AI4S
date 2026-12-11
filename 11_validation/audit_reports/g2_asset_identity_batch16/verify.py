#!/usr/bin/env python3
"""Replay identity and rights boundary assertions without requesting the data."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    observations = read("source_receipts.json")
    audit = read("review.json")
    hcap = audit["cases"]["HRS-HCAP"]
    nyc = audit["cases"]["NYC-2015-STREET-TREE"]
    city = observations["TREE-01"]
    city_v1 = observations["TREE-02"]
    city_head = observations["TREE-04"]
    expected_response = {"HCAP-05": 302, "HCAP-06": 302, "HCAP-08": 404, "HCAP-09": 404, "TREE-05": 404}
    release_checks = []
    for item, site_id, crossref_id, doi_head in zip(
        hcap["public_metadata_products"], ("HCAP-01", "HCAP-02"),
        ("HCAP-03", "HCAP-04"), ("HCAP-05", "HCAP-06"), strict=True
    ):
        site = observations[site_id]
        registry = observations[crossref_id]
        redirect = observations[doi_head]
        release_checks.append(
            item["doi"].casefold() == registry["DOI"].casefold()
            and item["version"] in registry["title"][0]
            and registry["published"]["date-parts"][0] == [2024, 9]
            and registry["type"] == "dataset" and registry["license"] is None
            and redirect["redirect_target"] == registry["resource"]["primary"]["URL"]
            and all(site["locators_found"].values())
        )
    paper = observations["HCAP-07"]
    field_by_name = {entry["field"]: entry for entry in city["field_metadata"]}
    checks = {
        "official_sources_and_expected_resolver_or_coverage_limits": (
            len(observations) == 14 and all(row["status"] == expected_response.get(key, 200)
                                          for key, row in observations.items())
        ),
        "two_distinct_hcap_products_have_registry_and_provider_support": all(release_checks),
        "paper_not_claimed_to_use_later_hcap_releases": (
            hcap["prior_publication"]["doi"] == paper["DOI"]
            and paper["published"]["date-parts"][0][0] == hcap["prior_publication"]["publication_year"] == 2022
            and hcap["exact_2022_analysis_release"] is None
            and hcap["asset_reuse_permission"] is None
        ),
        "tree_official_catalogue_and_dictionary": (
            city["id"] == nyc["identifier"] and city["provenance"] == "official"
            and city_v1["dataUpdatedAt"] == nyc["directory_data_updated_at"]
            and city_v1["metadataUpdatedAt"] == nyc["directory_metadata_updated_at"]
            and city["attachments"][0]["assetId"] == nyc["dictionary_attachment_id"]
            and all(observations["TREE-03"]["locators_found"].values())
            and int(field_by_name["tree_id"]["non_null_count"]) == nyc["tree_id_directory_non_null_count"]
        ),
        "tree_head_does_not_assert_file_size_or_use_rights": (
            city_head["method"] == "HEAD" and city_head["status"] == nyc["anonymous_csv_head_http_status"]
            and city_head["headers"]["Content-Length"] == str(nyc["http_response_content_length"])
            and nyc["actual_csv_bytes_measured"] is None and nyc["exact_immutable_release_id"] is None
            and city["licenseId"] is None and city_v1["license"] is None and nyc["dataset_specific_license"] is None
        ),
        "scope_without_payload_or_admission": all(audit[field] is False for field in (
            "requested_clinical_data_or_ecological_payload", "formal_admission", "g2_approved"
        )),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
