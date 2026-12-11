"""Verify map citation scope and leave unresolved report and sample rights distinct."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import ATTRIBUTION, DATA_CITE, DOI, LIMIT, QUERY, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "0bc80a715e31709b5e26daa6e50b83fb62ab3d00"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def map_scope(record):
    citation = observed("W59-ESA-CITATION")
    about = observed("W59-ESA-ABOUT")
    aws = observed("W59-DISTRIBUTOR")
    return (
        record["doi"] == DOI and citation["v200_doi_in_map_citation"] and aws["links_worldcover_v200_doi"]
        and record["title"] == "ESA WorldCover 10 m 2021 v200" and record["reference_year"] == 2021
        and record["official_release_date"] == about["states_map_release_date"] == "2022-10-28"
        and about["names_esa_as_project_initiator"] and record["project_initiator"] == "European Space Agency"
        and about["names_consortium_for_2021_product"] and record["production_body_for_map"] == "ESA WorldCover consortium"
        and aws["dataset_descriptions"] == [{
            "type": record["registry_object_type"], "name": "ESA WorldCover", "license": "CC-BY 4.0",
            "source_organization_display": record["source_organization_display_in_aws"],
        }]
        and record["registry_object_type"] == "Dataset" and record["source_organization_display_in_aws"] == "VITO"
        and record["current_data_licence"] == "CC BY 4.0"
        and record["attribution_template"] == citation["map_attribution_template"] == ATTRIBUTION
        and citation["map_citation_scope"] == DATA_CITE and record["publisher_citation_scope"] == "map_used_as_data_source"
    )


def report_scope(record, prior):
    citation = observed("W59-ESA-CITATION")
    aws = observed("W59-DISTRIBUTOR")
    notice = observed("W59-VITO-CANONICAL")
    raw_target = RECEIPTS["W59-VITO-NOTICE-INTERIM"]["location"]
    return (
        record["title"] == "WorldCover Product Validation Report V2.0" and record["version"] == prior["version"] == "2.0"
        and record["issued_from_previous_cover_evidence"] == prior["issue_date_from_prior_cover_read"] == "2022-10-25"
        and record["vito_release_notice_display_date"] == notice["notice_display_date"] == "2022-10-25"
        and record["public_catalogue_role"] == "official_project_validation_documentation"
        and citation["pvr_is_validation_link"] and citation["names_independent_validation_roles"]
        and record["statistical_validation_organization"] == "Wageningen University"
        and record["spatial_validation_organization"] == "IIASA"
        and notice["names_wageningen_as_independent_validator"] and notice["mentions_product_validation_report"]
        and notice["links_project_data_access"] and aws["links_canonical_notice"] and not aws["links_pvr_download"]
        and RECEIPTS["W59-VITO-NOTICE-LINK"]["location"] == SOURCES["W59-VITO-NOTICE-INTERIM"][1]
        and raw_target == "https://remotesensing.vito.be//news/worldcover-taking-it-next-level"
        and raw_target.replace(".be//news", ".be/news") == SOURCES["W59-VITO-CANONICAL"][1]
        and all(record[key] is None for key in (
            "formal_report_publisher_verified", "official_report_specific_citation_verified", "exact_report_licence_verified",
        ))
        and not record["inherits_map_citation_or_licence"] and not record["aws_data_source_organization_implies_report_publisher"]
    )


def reference_scope(record, prior):
    data = observed("W59-REFERENCE-LOOKUP")
    return (
        data["query"] == QUERY and data["total"] == data["returned_count"] == record["bounded_dataset_title_search_hits"] == 0
        and RECEIPTS["W59-WUR-INDEX"]["status"] == 403
        and record["prior_report_declares_reference_samples_not_public"] and not prior["public_distribution"]
        and record["published_reference_sample_doi_verified"] is prior["sample_doi_verified"] is None
        and not any(record[key] for key in ("global_nonexistence_inferred", "reference_reuse_rights_verified", "local_pilot_truth_verified"))
    )


def receipt_is_valid(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key] and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, record, **changes):
    for key, value in changes.items():
        changed = deepcopy(record)
        changed[key] = value
        if rule(changed):
            return False
    return True


def verify():
    prior = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    report = REVIEW["report"]
    reference = REVIEW["reference_registration"]
    return {
        "exact_public_metadata_and_explicit_access_blocks": (
            set(RECEIPTS) == set(SOURCES) and Counter(row["status"] for row in RECEIPTS.values()) == {200: 5, 302: 1, 301: 1, 403: 1}
            and all(receipt_is_valid(key, row) for key, row in RECEIPTS.items())
        ),
        "consortium_map_product_citation_and_vito_dataset_source": (
            REVIEW["baseline"] == BASELINE and REVIEW["case_id"] == prior["case_id"] == "P08A-09"
            and map_scope(REVIEW["map"]) and prior["map"]["doi"] == DOI
        ),
        "report_validation_roles_and_unknown_publisher_rights_distinct": report_scope(report, prior["report"]),
        "bounded_reference_lookup_and_unchanged_nonpublic_sample_role": reference_scope(reference, prior["reference_samples"]),
        "rejects_dataset_credit_and_licence_misapplication_and_unproven_reference": (
            rejects(lambda row: report_scope(row, prior["report"]), report,
                    formal_report_publisher_verified="VITO", inherits_map_citation_or_licence=True, exact_report_licence_verified="CC BY 4.0")
            and rejects(lambda row: reference_scope(row, prior["reference_samples"]), reference,
                        published_reference_sample_doi_verified=DOI, local_pilot_truth_verified=True, global_nonexistence_inferred=True)
        ),
        "no_payload_methods_spatial_features_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open" and len(REVIEW["remaining"]) == 2
            and not any(row["url"].endswith(".pdf") for row in RECEIPTS.values())
            and re.search(r'"(?:latitude|longitude|coordinates|geoLocations|methods|files)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    result = verify()
    print(json.dumps({"checks": result, "passed": all(result.values())}, indent=2))
    raise SystemExit(0 if all(result.values()) else 1)
