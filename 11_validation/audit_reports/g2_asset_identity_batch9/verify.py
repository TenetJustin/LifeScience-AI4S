#!/usr/bin/env python3
"""Replay asset identity and boundary assertions from saved public metadata."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    report = read("review.json")
    sources = read("source_receipts.json")
    gedi = report["cases"]["GEDI_L4B"]
    sprint = report["cases"]["SPRINT"]
    granules = sources["GEDI-06"]["bounded_listing"]
    expected_errors = {
        "GEDI-07": 403, "GEDI-08": 403, "GEDI-09": 404, "GEDI-10": 403,
        "SPRINT-06": 404, "SPRINT-07": 404,
    }
    version_anchors = {}
    for version, doi_key, cmr_key in (("2", "GEDI-02", "GEDI-04"), ("2.1", "GEDI-03", "GEDI-05")):
        item = gedi["versions"][version]
        registry = sources[doi_key]
        catalogue = sources[cmr_key]
        periods = [date["date"] for date in registry["dates"] if date["dateType"] == "Collected"]
        version_anchors[version] = (
            registry["version"] == catalogue["version"] == version
            and registry["doi"].casefold() == catalogue["doi"].casefold() == item["doi"].casefold()
            and catalogue["concept_id"] == item["collection_concept_id"]
            and periods == [item["observation_period"]]
            and not registry["rightsList"]
            and "standard error" in catalogue["summary"]
        )
    checks = {
        "public_metadata_and_access_failures_distinguished": (
            len(sources) == 17 and all(row["status"] == expected_errors.get(ident, 200)
                                      for ident, row in sources.items())
        ),
        "gedi_two_repository_versions_fixed": all(version_anchors.values()),
        "gedi_publisher_and_constraints_observed": (
            all(sources["GEDI-01"]["locators_found"].values())
            and sources["GEDI-05"]["storage_indicates_protected_data"] is True
            and sources["GEDI-05"]["constraints"]["LicenseURL"]["Linkage"] == sources["GEDI-09"]["url"]
            and gedi["versions"]["2.1"]["item_reuse_license"] is None
        ),
        "gedi_distinct_two_registered_granules": (
            [item["granule_concept_id"] for item in granules] == gedi["versions"]["2.1"]["selected_granule_concept_ids"]
            and sources["GEDI-06"]["registered_granule_count"] == gedi["versions"]["2.1"]["registered_granules"]
            and granules[0]["granule_id"].endswith("_SE.tif")
            and granules[1]["granule_id"].endswith("_V2.tif")
            and all(
                item["registered_distribution"][0]["Checksum"]["Algorithm"] == "SHA-256"
                and len(item["registered_distribution"][0]["Checksum"]["Value"]) == 64
                for item in granules
            )
            and gedi["registered_checksum_is_payload_verification"] is False
        ),
        "sprint_releases_and_component_catalogue": all(
            all(sources[ident]["locators_found"].values()) for ident in ("SPRINT-01", "SPRINT-02", "SPRINT-03")
        ),
        "sprint_trial_exposes_scientific_endpoint_not_repository_id": (
            sprint["trial_registration"] == sources["SPRINT-05"]["nct_id"]
            and sprint["repository_accession"] != sprint["trial_registration"]
            and sources["SPRINT-05"]["min_age"] == "50 Years"
            and all(phrase in sources["SPRINT-05"]["primary_outcome"]
                    for phrase in ("Myocardial Infarction", "Stroke", "CVD Death"))
            and sprint["age_75_plus_standalone_release"] is None
        ),
        "sprint_catalogue_terms_separate_from_project_permission": (
            all(sources["SPRINT-04"]["locators_found"].values())
            and sprint["project_specific_reuse_permission"] is None
            and sprint["current_package_version"] is None
        ),
        "scope_no_payload_or_formal_admission": all(
            report[field] is False for field in ("data_payload_requested", "formal_admission", "gate_approved")
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
