#!/usr/bin/env python3
"""Verify saved publication and file-header observations offline."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def file_map(receipt):
    return {row["key"]: row for row in receipt["files"]}


def verify():
    sources = read("source_receipts.json")
    report = read("review.json")
    traits = report["cases"]["AnimalTraits"]
    fra = report["cases"]["FRA2025"]
    older = file_map(sources["AT-01"])
    newer = file_map(sources["AT-02"])
    bitstreams = {row["name"]: row for row in sources["FRA-04"]["declared_files"]}
    release_checks = {}
    for binding, repo_key, doi_key, head_key in zip(
        traits["releases"], ("AT-01", "AT-02"), ("AT-03", "AT-04"), ("AT-06", "AT-07"), strict=True
    ):
        repository = sources[repo_key]
        registry = sources[doi_key]
        header = sources[head_key]
        csv = file_map(repository)["observations.csv"]
        release_checks[binding["version"]] = (
            repository["doi"] == registry["doi"] == binding["doi"]
            and repository["concept_doi"] == traits["asset_family_doi"]
            and repository["version"] == registry["version"] == binding["version"]
            and repository["record_created"].startswith(binding["record_creation"])
            and repository["declared_publication_date"] == traits["registered_issue_date_both_editions"]
            and repository["license_id"] == binding["indexed_license"]
            and repository["names_scientific_scope"]
            and header["method"] == "HEAD" and header["resolved_url"] == csv["links"]["self"]
            and header["response_headers"]["Content-Length"] == str(csv["size"])
            == str(binding["observation_csv_head_bytes"])
        )
    checks = {
        "bounded_sources_executed": len(sources) == 15 and all(
            row["status"] == (302 if ident == "FRA-06" else 200) for ident, row in sources.items()
        ),
        "two_trait_versions_and_observation_headers": all(release_checks.values()),
        "matching_observation_registers_and_distinct_source_archives": (
            all(
                older[name]["size"] == newer[name]["size"] and older[name]["checksum"] == newer[name]["checksum"]
                for name in traits["named_files_with_same_registered_size_and_md5"]
            )
            and older["animaltraits.github.io-1.0.6.zip"]["checksum"]
            != newer["animaltraits.github.io-1.0.7.zip"]["checksum"]
            and traits["observations_payload_verified"] is False
        ),
        "license_document_binds_only_verified_trait_version": (
            sources["AT-05"]["cc0_title_present"] and sources["AT-05"]["waiver_present"]
            and sources["AT-05"]["license_document_md5"] == traits["checked_license_document_md5"]
            and newer["LICENSE"]["checksum"] == "md5:" + traits["checked_license_document_md5"]
            and "LICENSE" not in older
            and traits["releases"][0]["verified_specific_licence"] is None
            and traits["releases"][1]["verified_specific_licence"] == "CC0-1.0"
        ),
        "fra_book_and_bundle_not_dataset_release": (
            sources["FRA-01"]["DOI"] == fra["publication_doi"]
            and sources["FRA-01"]["type"] == fra["crossref_kind"]
            and sources["FRA-02"]["doi"] == "https://doi.org/" + fra["publication_doi"]
            and sources["FRA-02"]["license"] == fra["publication_license"]
            and sources["FRA-02"]["uuid"] == fra["repository_item"]
            and sources["FRA-03"]["original_bundle_ids"] == [fra["original_bundle"]]
            and fra["specific_data_subset_id"] is None and fra["specific_data_subset_license"] is None
        ),
        "fra_listed_file_metadata_not_binary_access_confirmation": (
            all(
                bitstreams[entry["file"]]["sizeBytes"] == entry["bytes"]
                and bitstreams[entry["file"]]["checkSum"]["value"] == entry["md5_reported"]
                for entry in fra["registered_report_distributions"]
            )
            and sources["FRA-05"]["response_headers"]["Content-Type"]
            == fra["registered_report_distributions"][0]["header_media_type"]
            and "Content-Length" not in sources["FRA-05"]["response_headers"]
            and sources["FRA-06"]["redirect_target"].endswith("cd6709en.html")
            and sources["FRA-07"]["public_table_download_guidance"]
            and sources["FRA-08"]["portal_page_title"]
            and fra["report_binary_head_verified"] is False
        ),
        "no_content_use_or_gate_approval": all(report[field] is False for field in (
            "embedded_scientific_payload_downloaded", "formal_admission", "g2_approved"
        )),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
