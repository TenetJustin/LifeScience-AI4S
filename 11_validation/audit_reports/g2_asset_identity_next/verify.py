#!/usr/bin/env python3
"""Offline replay of the two bounded asset identity decisions."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    review = read("review.json")
    receipts = read("source_receipts.json")
    heart = review["cases"]["P03-24"]
    paper = review["cases"]["P03-21"]
    archive = heart["exact_published_record"]
    record = receipts["CARD-02"]
    datacite = receipts["CARD-04"]
    versions = receipts["CARD-03"]["records"]
    inventory = receipts["PMC-05"]
    expected_files = [f"{n:02d}.tar.gz" for n in range(1, 25)]
    checks = {
        "publisher_binds_doi_and_two_resolutions": all(receipts["CARD-01"]["locators_found"].values()),
        "record_identity_and_manifest": record["doi"] == archive["doi"] == datacite["doi"]
        and record["published"] == archive["issued"]
        and record["rights"].casefold() == archive["license"].casefold()
        and datacite["resource_type"] == "Dataset"
        and archive["container_count"] == len(record["file_listing"])
        and [row["key"] for row in record["file_listing"]] == expected_files,
        "concept_and_record_roles": record["concept_doi"] == archive["concept_doi"]
        and any(
            row["relationType"] == "IsVersionOf" and row["relatedIdentifier"] == archive["concept_doi"]
            for row in datacite["related"]
        ),
        "revision_cannot_supply_version": len(versions) == 1
        and versions[0]["doi"] == archive["doi"]
        and record["record_revision"] == archive["record_revision"] == versions[0]["revision"]
        and record["creator_version"] is None and archive["asset_version"] is None
        and versions[0]["version"] is None and datacite["version"] is None
        and receipts["CARD-05"]["locators_found"]["new_version_has_own_pid"],
        "cardiac_search_limits_explicit": receipts["CARD-06"]["query_result_count"] == 0
        and receipts["CARD-07"]["status"] == 403
        and heart["primary_a"] is None and heart["primary_e"] is None,
        "pmc_distribution_version_and_rights_checked": all(
            all(receipts[ident]["locators_found"].values()) for ident in ("PMC-01", "PMC-02", "PMC-03", "PMC-04")
        ),
        "inventory_has_fixed_identity": inventory["status"] == 200
        and inventory["source_bucket"] == paper["confirmed_upstream"]["bucket"]
        and inventory["created_at"] == paper["confirmed_upstream"]["inventory_timestamp_utc"]
        and inventory["inventory_schema_version"] == paper["confirmed_upstream"]["inventory_schema_version"]
        and inventory["inventory_component_count"] == paper["confirmed_upstream"]["listed_inventory_components"],
        "upstream_registry_not_project_subset": paper["project_subset_release"] is None
        and paper["verified_item_level_rights"] is None,
        "metadata_without_admission": review["dataset_payload_fetched"] is False
        and review["formal_admission"] is False and review["g2_approved"] is False,
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    raise SystemExit(int(not outcome["passed"]))
