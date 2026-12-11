#!/usr/bin/env python3
"""Replay DOI graph, version roles and corroborating public headers."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def relation(row, kind, target):
    return any(link["relationType"] == kind and link["relatedIdentifier"] == target
               for link in row["relatedIdentifiers"])


def matching_head(record, head, name, size):
    entry = next(item for item in record["selected_archives"] if item["name"] == name)
    return (
        entry["content_locator"] == head["resolved_url"] == head["url"]
        and head["method"] == "HEAD"
        and head["content_length"] == str(entry["bytes"]) == str(size)
        and entry["registered_checksum"].startswith("md5:")
        and "sha256" not in head
    )


def verify():
    manifest = read("review.json")
    receipts = read("source_receipts.json")
    original = manifest["original_scientific_asset"]
    derivation = manifest["derived_software"]
    archive = original["sample_container"]
    source_record = receipts["CARD-13-02"]
    source_doi = receipts["CARD-13-03"]
    software_concept = receipts["CARD-13-10"]
    source_uri = original["record_doi"]
    source_concept = original["concept_doi"]
    software_uri = derivation["concept_doi"]
    releases = {entry["doi"]: entry["version"] for entry in derivation["releases"]}
    bindings = zip(
        derivation["releases"], ("CARD-13-06", "CARD-13-07"), ("CARD-13-08", "CARD-13-09"),
        ("CARD-13-14", "CARD-13-15"), strict=True,
    )
    verified_releases = {}
    for published, zen_id, dc_id, head_id in bindings:
        record = receipts[zen_id]
        index = receipts[dc_id]
        head = receipts[head_id]
        verified_releases[published["version"]] = (
            record["doi"] == index["doi"] == published["doi"]
            and record["concept_doi"] == software_uri
            and record["declared_version"] == index["version"] == published["version"]
            and record["resource_type"] == index["types"]["resourceTypeGeneral"] == derivation["resource_type"]
            and record["maintainers"] == [derivation["maintainer"]]
            and record["declared_publication_date"] == published["declared_published"]
            and record["repository_record_created"].startswith(published["record_created_prefix"])
            and record["license_id"].casefold() == index["rightsList"][0]["rightsIdentifier"].casefold()
            == published["license"].casefold()
            and relation(index, "IsDerivedFrom", source_uri)
            and relation(index, "IsVersionOf", software_uri)
            and not relation(index, "IsVersionOf", source_concept)
            and matching_head(record, head, published["archive"], published["registered_bytes"])
        )
    checks = {
        "all_fixed_metadata_requests_observed": len(receipts) == 15 and all(
            row["status"] == 200 and "error" not in row for row in receipts.values()
        ),
        "discovery_preserves_only_selected_software": {
            row["doi"] for row in receipts["CARD-13-01"]["retained_exact_software_results"]
        } == set(releases) | {software_uri},
        "source_doi_and_version_history_separate": (
            source_record["doi"] == source_doi["doi"] == source_uri
            and source_record["resource_type"] == source_doi["types"]["resourceTypeGeneral"] == original["resource_type"]
            and source_record["declared_version"] is source_doi["version"] is original["version"] is None
            and source_record["record_revision"] == original["revision"] == 2
            and source_record["license_id"].casefold() == original["published_license"].casefold()
            and relation(source_doi, "IsVersionOf", source_concept)
            and relation(receipts["CARD-13-04"], "HasVersion", source_uri)
            and receipts["CARD-13-05"]["versions"] == [{"doi": source_uri, "version": None}]
        ),
        "original_archive_sample_has_public_headers": (
            source_record["registered_file_count"] == original["registered_containers"]
            and matching_head(source_record, receipts["CARD-13-13"], archive["name"], archive["registered_bytes"])
        ),
        "software_release_versions_and_derivation_confirmed": all(verified_releases.values()),
        "software_family_not_source_version_family": (
            {row["doi"]: row["version"] for row in receipts["CARD-13-11"]["versions"]} == releases
            and all(relation(software_concept, "HasVersion", doi) for doi in releases)
            and not relation(receipts["CARD-13-04"], "HasVersion", software_uri)
            and receipts["CARD-13-07"]["states_source_geometry_separate"]
            and receipts["CARD-13-07"]["states_1_1_0_software_relationship"]
        ),
        "related_repository_has_own_license": (
            receipts["CARD-13-12"]["repository"] == derivation["related_software"]["url"]
            and receipts["CARD-13-12"]["license"] == "MIT" == derivation["related_software"]["repository_license"]
            and relation(receipts["CARD-13-09"], "IsSupplementTo", derivation["related_software"]["url"])
        ),
        "historical_v2_unbound_and_no_payload": (
            original["historical_label_binding_confirmed"] is False
            and original["primary_a"] is None and original["primary_e"] is None
            and derivation["new_scientific_cohort_release_verified"] is False
            and all(manifest[field] is False for field in (
                "archive_payload_requested", "archive_digest_calculated", "formal_admission", "g2_approved"
            ))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    raise SystemExit(int(not outcome["passed"]))
