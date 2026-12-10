#!/usr/bin/env python3
"""Verify stored identities and document boundaries without reading file payloads."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    sources = read("source_receipts.json")
    review = read("review.json")
    challenge = review["cases"]["P03-18"]
    nutrition = review["cases"]["P03-23"]
    listing = {
        row["path"]: row["size"]
        for ident in ("GLC-04", "GLC-05")
        for row in sources[ident]["named_entries"]
        if not row["directory"]
    }
    anchors = ("GLC-01", "GLC-02", "SR-01", "SR-02", "SR-03", "SR-04")
    checks = {
        "public_sources_and_auth_barrier": len(sources) == 13
        and all(row["status"] == (401 if ident == "GLC-06" else 200) for ident, row in sources.items()),
        "source_text_anchors_recovered": all(all(sources[ident]["locators_found"].values()) for ident in anchors),
        "official_share_three_listed_observation_components": (
            {"/PresenceOnlyOccurrences/", "/PresenceAbsenceSurveys/"}
            <= {row["path"] for row in sources["GLC-03"]["named_entries"]}
            and all(listing[item["file"]] == item["listed_bytes"] for item in challenge["actual_listed_files"])
        ),
        "organiser_reference_and_actual_filenames_distinguished": not any(
            "/" + path in listing for path in challenge["organiser_text_paths"]
        ),
        "toolkit_license_not_dataset_rights": (
            challenge["related_toolkit_license"] == sources["GLC-07"]["code_license"] == "MIT"
            and challenge["dataset_license"] is None and challenge["standalone_occurrence_release"] is None
        ),
        "sr_header_pairs_with_publisher_downloads": all(
            sources[ident]["method"] == "HEAD"
            and sources[ident]["url"].endswith(binding["file"])
            and sources[ident]["response_headers"]["Content-Length"] == str(binding["head_bytes"])
            and sources[ident]["response_headers"]["Content-Type"] == "application/zip"
            and "sha256" not in sources[ident]
            for ident, binding in zip(("SR-05", "SR-06"), nutrition["distributions"], strict=True)
        ),
        "release_and_transfer_metadata_separated": (
            nutrition["edition_month"] == "2018-04" and nutrition["official_rights"] == "CC0-1.0"
            and sources["SR-05"]["response_headers"]["Last-Modified"] != sources["SR-06"]["response_headers"]["Last-Modified"]
            and nutrition["content_hash_verified"] is False and nutrition["actual_file_rows_verified"] is False
        ),
        "no_data_release_access_or_admission_claim": all(
            review[field] is False for field in ("full_data_payload_downloaded", "formal_admission", "g2_approved")
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
