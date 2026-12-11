"""Replay distinct map, validation-document and independent-label evidence scopes."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import CROSSREF_SUBJECT, DATACITE_SUBJECT, DOI, HISTORICAL, LIMIT, REPORT, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(path_key):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW[path_key]}"], cwd=ROOT, text=True)


def observed(key):
    return RECEIPTS[key]["observed"]


def map_scope(record):
    registry = observed("W58-MAP-DOI")
    portal = observed("W58-ESA")
    return (
        record["doi"] == registry["doi"] == DOI and registry["types"]["resourceTypeGeneral"] == "Dataset"
        and record["edition"] == registry["version"] == "v200" and record["map_reference_year"] == 2021
        and record["issued"] == "2022-10-28" and registry["dates"] == [{"date": record["issued"], "dateType": "Issued"}]
        and registry["rightsList"][0]["rightsIdentifier"] == record["data_product_licence"].lower() == "cc-by-4.0"
        and record["license_scope"] == "published_worldcover_data_product"
        and portal["has_worldcover_2021_v200_label"] and portal["links_dataset_license"] and portal["dataset_acknowledgement_required"]
    )


def report_scope(record, prior, prior_bytes):
    portal = observed("W58-ESA")
    head = RECEIPTS["W58-PVR2"]
    headers = head["headers"]
    terms = observed("W58-VITO-TERMS")
    return (
        record["role"] == "official_independent_validation_documentation"
        and record["version"] == prior["document_version"] == "2.0"
        and record["issue_date_from_prior_cover_read"] == prior["issue_date"] == "2022-10-25"
        and portal["states_independent_statistical_and_spatial_roles"]
        and {"href": REPORT, "label": "Product Validation Report V2.0."} in portal["validation_report_links"]
        and head["url"] == REPORT and head["method"] == "HEAD" and record["head_status"] == head["status"] == 200
        and head["content_type"] == "application/pdf"
        and record["head_content_length"] == int(headers["Content-Length"]) == prior_bytes == 2671365
        and record["head_last_modified"] == headers["Last-Modified"] == "Sat, 29 Oct 2022 20:30:32 GMT"
        and record["head_etag"] == headers["ETag"] and record["matches_prior_content_length"]
        and headers["x-amz-checksum-sha256"] is headers["x-amz-meta-license"] is None
        and not record["content_hash_recomputed"] and record["document_doi_verified"] is None
        and observed("W58-REPORT-DATACITE") == {"query": DATACITE_SUBJECT, "total": 0, "returned_count": 0}
        and observed("W58-REPORT-CROSSREF") == {"query": CROSSREF_SUBJECT, "returned_count": 4, "matching_dois": []}
        and RECEIPTS["W58-VITO-TERMS"]["url"] in portal["footer_terms_links"]
        and terms["website_intellectual_property_clause"] and not terms["mentions_worldcover"] and not terms["mentions_named_report"]
        and not record["document_redistribution_permission_verified"] and not record["inherits_map_data_license"]
    )


def sample_scope(record, prior):
    return (
        record["source_role"] == "statistical_reference_CGLS_LC_2021_adaptation"
        and record["adaptation_target_year"] == prior["scope"]["expected_year"] == 2021
        and record["prior_source_record_years"] == "2015–2019"
        and record["prior_source_record_years"] in at_baseline("prior_reference_report")
        and prior["scope"]["observation_year"] is None and prior["label_provenance"]["training_disjoint_confirmed"] is None
        and prior["distribution"]["access"] == "not_public_per_publisher"
        and not prior["distribution"]["rights_verified"] and record["sample_doi_verified"] is prior["reference_release_id"] is None
        and record["prior_scope_accepted_as_method_evidence_only"] and prior["decision"] == "method_evidence_only"
        and not any(record[key] for key in (
            "sample_observation_dates_confirmed", "public_distribution", "sample_licence_verified",
            "local_truth_verified", "training_disjointness_verified",
        ))
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key][:2] and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, record, **mutations):
    for key, value in mutations.items():
        changed = deepcopy(record)
        changed[key] = value
        if rule(changed):
            return False
    return True


def verify():
    prior = json.loads(at_baseline("prior_reference_review"))
    prior_receipts = json.loads(at_baseline("prior_reference_receipts"))
    old = REVIEW["historical_report"]
    reference = REVIEW["reference_samples"]
    report = REVIEW["report"]
    method_document = prior["candidate"]["method_document"]
    prior_bytes = prior_receipts[method_document["evidence_id"]]["bytes"]
    return {
        "bounded_metadata_only_requests_and_headers": (
            set(RECEIPTS) == set(SOURCES) and Counter(row["status"] for row in RECEIPTS.values()) == {200: 7, 503: 1}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "map_data_product_licence_and_exact_independent_report_identity": (
            REVIEW["baseline"] == BASELINE and REVIEW["case_id"] == prior["case_id"] == "P08A-09"
            and map_scope(REVIEW["map"]) and report_scope(report, method_document, prior_bytes)
        ),
        "v100_historical_link_discrepancy_and_exact_status": (
            old["portal_target_filename"] == HISTORICAL.rsplit("/", 1)[1]
            and {"href": HISTORICAL, "label": old["portal_display_label"]} in observed("W58-ESA")["validation_report_links"]
            and old["linked_location_head_status"] == RECEIPTS["W58-PVR1-CURRENT"]["status"] == 200
            and old["old_domain_head_status"] == RECEIPTS["W58-PVR1-OLD"]["status"] == 503
            and not old["equated_to_v200_report"]
        ),
        "date_references_not_evidence_of_public_samples_or_local_truth": sample_scope(reference, prior["candidate"]),
        "rejects_misassigned_licence_checksum_and_truth_claims": (
            rejects(lambda row: report_scope(row, method_document, prior_bytes), report,
                    inherits_map_data_license=True, content_hash_recomputed=True, document_doi_verified=DOI)
            and rejects(lambda row: sample_scope(row, prior["candidate"]), reference,
                        public_distribution=True, sample_licence_verified=True, local_truth_verified=True)
        ),
        "no_report_pdf_map_samples_methods_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:latitude|longitude|coordinates|methods|geolocation|files)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
