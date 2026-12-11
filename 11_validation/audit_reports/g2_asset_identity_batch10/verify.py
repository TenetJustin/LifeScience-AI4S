#!/usr/bin/env python3
"""Replay the ecology asset identity checks from saved source receipts."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    sources = read("source_receipts.json")
    report = read("review.json")
    ram = report["cases"]["P03-26"]
    trait = report["cases"]["P03-27"]
    zenodo = sources["RAM-02"]
    doi = sources["RAM-03"]
    head = sources["RAM-06"]
    registered_file = zenodo["files"][0]
    document_anchors = ("RAM-01", "RAM-05", "TRY-01", "TRY-02", "TRY-03", "TRY-04", "TRY-05", "TRY-06")
    checks = {
        "bounded_public_endpoints_observed": len(sources) == 12
        and all(row["status"] == 200 and "error" not in row for row in sources.values()),
        "original_document_locations_recovered": all(
            all(sources[ident]["locators_found"].values()) for ident in document_anchors
        ),
        "ram_release_citation_and_metadata_match": (
            zenodo["doi"] == doi["doi"] == ram["doi"]
            and zenodo["version"] == doi["version"] == ram["version"]
            and zenodo["record_revision"] == ram["record_revision"]
            and zenodo["released"] == ram["release_date"]
            and zenodo["concept_doi"] == ram["concept_doi"]
            and sources["RAM-04"]["listing"] == [{"doi": ram["doi"], "version": ram["version"]}]
            and any(
                relation["relatedIdentifier"] == ram["concept_doi"] and relation["relationType"] == "IsVersionOf"
                for relation in doi["relatedIdentifiers"]
            )
            and zenodo["license"].casefold() == ram["published_license"].casefold()
            and doi["rightsList"][0]["rightsIdentifier"].casefold() == ram["published_license"].casefold()
        ),
        "ram_head_only_matches_registered_object": (
            len(zenodo["files"]) == 1
            and registered_file["key"] == ram["archive"]["file"]
            and head["method"] == "HEAD"
            and head["actual_url"] == registered_file["links"]["self"]
            and head["content_length"] == str(registered_file["size"]) == str(ram["archive"]["registered_bytes"])
            and "sha256" not in head
            and registered_file["checksum"] == ram["archive"]["registered_checksum"]
            and ram["archive"]["checksum_actually_calculated"] is False
        ),
        "try_current_release_separate_from_legacy_document": (
            trait["maintainer_release"] == "7" and trait["legacy_database_page_version"] == "6"
            and trait["maintainer_v7_taxonomic_backbone"] != trait["legacy_database_page_taxonomic_backbone"]
        ),
        "try_export_and_item_permissions_not_inferred": all(
            trait[field] is None
            for field in ("specific_v7_download_record", "specific_v7_dataset_doi", "selected_record_level_rights")
        ),
        "no_admission_or_payload": all(
            report[field] is False for field in ("data_payload_downloaded", "formal_admission", "g2_approved")
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
