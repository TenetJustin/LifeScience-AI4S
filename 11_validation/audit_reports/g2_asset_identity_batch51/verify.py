"""Replay publisher versions, DOI relations, and the M1 scope boundary."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import DATA, LIMIT, REPORT, SCIENCEBASE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "189c36aead0c1144cc37990d8d80852997cb765a"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def upstream_scope(asset):
    source = observed("U51-RELEASE")
    registry = observed("U51-DATACITE")
    versions = source["version_history"]
    landing = RECEIPTS["U51-SCIENCEBASE"]
    return (
        asset["doi"] == registry["doi"] == DATA != REPORT
        and registry["types"]["resourceTypeGeneral"] == "Dataset"
        and asset["name"] == registry["titles"][0]["title"]
        and asset["publisher"] == registry["publisher"] == "U.S. Geological Survey"
        and source["contains_data_doi"] and asset["reference_year"] == 2015
        and versions == [
            {"event": "First posted", "date": asset["first_posted_date"], "version": asset["first_posted_version"]},
            {"event": "Revised", "date": asset["revised_date"], "version": asset["revised_version"]},
        ]
        and source["v2_described_as_water_use_estimates_for_2015"]
        and source["v1_available_by_request"] and asset["v1_access"] == "available_by_request_per_publisher"
        and asset["registry_issue_year"] == registry["publicationYear"] == 2017
        and registry["dates"] == [{"date": "2017", "dateType": "Issued"}]
        and asset["publisher_citation_year"] == source["citation_year"] == 2020
        and asset["registry_version_field"] is registry["version"] is None
        and not asset["distinct_doi_for_each_edition_verified"]
        and asset["registry_rights"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and asset["rights_scope"] == "registered_dataset"
        and landing["url"] == registry["url"] == SCIENCEBASE
        and asset["distribution_landing_head_status"] == landing["status"] == 403
        and asset["version_2_file_identity"] is None and not asset["file_checksum_verified"]
    )


def report_scope(report):
    registry = observed("U51-CROSSREF")
    agency = observed("U51-REPORT")
    dataset_registry = observed("U51-DATACITE")
    return (
        report["doi"] == registry["DOI"] == REPORT != DATA
        and report["role"] == "series_report" and report["registry_type"] == registry["type"] == "report-component"
        and report["series_number"] == agency["series_number"] == "1441"
        and report["publication_year"] == agency["citation_year"] == registry["published"]["date-parts"][0][0] == 2018
        and agency["official_pdf_pointer"] and observed("U51-RELEASE")["links_separate_report"]
        and report["report_to_dataset_relation"] == "is-supplemented-by"
        and registry["supplement_assertions"][0]["asserted-by"] == "subject"
        and registry["supplement_assertions"][0]["id"].lower() == DATA
        and dataset_registry["specific_report_relation"] == [{
            "relatedIdentifierType": "DOI", "relatedIdentifier": "https://doi.org/" + REPORT,
            "relationType": report["dataset_to_report_relation"],
        }]
        and report["dataset_to_report_relation"] == "IsCitedBy"
        and report["report_pdf_head_status"] == RECEIPTS["U51-REPORT-PDF"]["status"] == 403
        and not report["dataset_cc0_applied_to_report"]
    )


def observation_scope(scope):
    source = observed("U51-RELEASE")
    return (
        source["includes_livestock_use"] and source["observation_scope_county_aggregate"]
        and scope["role"] == "animal_production_resource_use"
        and scope["observation_unit"] == "行政汇总单元 × 用水类别 × 统计参考年"
        and not any(scope[key] for key in (
            "supports_direct_environmental_response", "supports_causal_effect",
            "forces_fit_to_cropland_leaf", "changes_candidate_mapping",
        ))
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key]
        and not row["followed_redirect"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, record, **mutations):
    for key, value in mutations.items():
        candidate = deepcopy(record)
        candidate[key] = value
        if rule(candidate):
            return False
    return True


def verify():
    prior = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    category = next(item for item in prior["categories"] if item["code"] == REVIEW["authority_code"])
    asset = REVIEW["asset"]
    report = REVIEW["report"]
    scope = REVIEW["scientific_role"]
    return {
        "exact_public_metadata_and_head_blocks_preserved": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 4, 403: 2}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "publisher_editions_registry_years_rights_and_pending_file": upstream_scope(asset),
        "distinct_report_and_registered_relations": report_scope(report),
        "prior_authority_record_and_observation_boundary": (
            REVIEW["baseline"] == BASELINE and category["metadata_source"] == REVIEW["prior_case"]
            and category["case_role"] == scope["role"]
            and scope["related_existing_candidates_for_boundary_review"] == [row["node"] for row in category["paths"]]
            and observation_scope(scope)
        ),
        "rejects_wrong_edition_doi_file_identity_licence_and_causation": (
            rejects(upstream_scope, asset, revised_version="1.0", registry_issue_year=2020,
                    registry_version_field="2.0", version_2_file_identity="assumed")
            and rejects(report_scope, report, doi=DATA, dataset_cc0_applied_to_report=True)
            and rejects(observation_scope, scope, supports_direct_environmental_response=True,
                        supports_causal_effect=True, forces_fit_to_cropland_leaf=True)
        ),
        "no_payload_locations_admission_or_gate_change": (
            all(not value for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:latitude|longitude|coordinates|withdrawal_value)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
