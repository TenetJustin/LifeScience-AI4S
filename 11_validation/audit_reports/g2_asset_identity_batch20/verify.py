"""Verify the review against the fixed public receipts, with targeted negative cases."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from collect import BASELINE, ENDPOINTS


HERE = Path(__file__).resolve().parent
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
REVIEW = json.loads((HERE / "review.json").read_text())


def relation_matches(review, by_id):
    relation = review["relationship"]
    return (
        relation["subject"] == by_id["FULL_DOI"]["observed"]["doi"]
        and relation["type"] == "HasPart"
        and relation["target"] == review["summary"]["concept_doi"]
        and relation["target"] != review["summary"]["version_doi"]
        and relation["specific_summary_version_embedded"] is None
        and not relation["same_binary_claim_verified"]
        and any(item["relationType"] == relation["type"] and item["relatedIdentifier"] == relation["target"]
                for item in by_id["FULL_DOI"]["observed"]["related_identifiers"])
    )


def file_matches(asset, record, head):
    document = asset["file"]
    fields = ("name", "size_bytes", "repository_checksum", "url")
    return (
        len(record["distribution"]) == 1
        and all(document[field] == record["distribution"][0][field] for field in fields)
        and head["url"] == document["url"]
        and head["method"] == "HEAD"
        and head["http_status"] == document["anonymous_head_status"] == 200
        and int(head["headers"]["Content-Length"]) == document["size_bytes"]
        and re.fullmatch(r"md5:[0-9a-f]{32}", document["repository_checksum"]) is not None
        and document["computed_payload_sha256"] is None
        and "metadata_sha256" not in head
    )


def edition_matches(asset, native_receipt):
    return asset["version"] == native_receipt["observed"]["version_label"]


def verify():
    by_id = {item["id"]: item for item in RECEIPTS["sources"]}
    summary = REVIEW["summary"]
    full = REVIEW["full"]
    spm_rec = by_id["SPM_RECORD"]["observed"]
    full_rec = by_id["FULL_RECORD"]["observed"]
    register = [by_id[key]["observed"] for key in ("SPM_DOI", "FULL_DOI")]
    known_spm = {entry["doi"]: entry for entry in by_id["SPM_VERSIONS"]["observed"]["releases"]}
    concept_relations = {entry["relatedIdentifier"] for entry in by_id["SPM_CONCEPT"]["observed"]["related_identifiers"]
                         if entry["relationType"] == "HasVersion"}
    ordered_versions = summary["version_series"]
    status_counts = Counter(item["http_status"] for item in by_id.values())
    invalid_relation = deepcopy(REVIEW)
    invalid_relation["relationship"]["target"] = summary["version_doi"]
    invalid_full = deepcopy(full)
    invalid_full["version"] = "v2"
    invalid_file = deepcopy(summary)
    invalid_file["file"]["size_bytes"] += 1
    fake_verification = deepcopy(full)
    fake_verification["file"]["computed_payload_sha256"] = sha256(b"synthetic").hexdigest()
    checks = {
        "fixed_baseline_and_recorded_public_requests": (
            RECEIPTS["baseline"] == REVIEW["baseline"] == BASELINE
            and set(by_id) == set(ENDPOINTS)
            and all((by_id[key]["method"], by_id[key]["url"]) == endpoint[:2]
                    for key, endpoint in ENDPOINTS.items())
            and status_counts == {200: 17, 403: 1}
            and by_id["IPBES_PROJECT"]["http_status"] == 403
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"]) for item in by_id.values()
                    if item["method"] == "GET" and item["http_status"] == 200)
        ),
        "v5_identity_issue_date_and_citation_are_distinct": (
            edition_matches(summary, by_id["SPM_PUBLIC_15673657"])
            and summary["version_doi"] == spm_rec["doi"] == "10.5281/zenodo.15673657"
            and summary["concept_doi"] == spm_rec["concept_doi"]
            and summary["issued"] == spm_rec["issued"] == "2025-06-16"
            and register[0]["issued_dates"][0]["date"] == summary["issued"]
            and f"Suggested citation: IPBES ({summary['recommended_citation_year']})." in spm_rec["citation_note"]
            and summary["concept_doi"] in spm_rec["citation_note"]
            and summary["approved_by_plenary_year_month"] == "2024-12"
            and "December 2024" in spm_rec["description"]
        ),
        "all_five_summary_releases_resolved": (
            [entry["label"] for entry in ordered_versions] == ["v1", "v2", "v3", "v4", "v5"]
            and {entry["doi"] for entry in ordered_versions} == set(known_spm) == concept_relations
            and all(known_spm[entry["doi"]]["issued"] == entry["issued"]
                    and by_id[f"SPM_PUBLIC_{known_spm[entry['doi']]['record_id']}"]["observed"]["version_label"]
                    == entry["label"] for entry in ordered_versions)
        ),
        "full_report_has_separate_registered_version": (
            edition_matches(full, by_id["FULL_PUBLIC"])
            and full["version_doi"] == full_rec["doi"] == register[1]["doi"] == "10.5281/zenodo.13850055"
            and full["concept_doi"] == full_rec["concept_doi"] != summary["concept_doi"]
            and full["issued"] == full_rec["issued"] == "2024-09-27"
            and len(by_id["FULL_VERSIONS"]["observed"]["releases"]) == 1
            and full_rec["doi"] in {entry["doi"] for entry in by_id["FULL_EXACT_SEARCH"]["observed"]["hits"]}
            and full["file_name_version_token"] in full["file"]["name"]
        ),
        "fixed_file_manifest_and_head_agree_for_both": (
            file_matches(summary, spm_rec, by_id["SPM_FILE_HEAD"])
            and file_matches(full, full_rec, by_id["FULL_FILE_HEAD"])
        ),
        "rights_confirmed_at_both_record_and_doi_levels": (
            all(record["repository_access"] == "open" and record["communities"] == ["ipbes"]
                and record["repository_license"] == REVIEW["rights"]["license_id"] for record in (spm_rec, full_rec))
            and all(item["rights"][0]["rightsIdentifier"] == REVIEW["rights"]["license_id"] for item in register)
            and len(by_id["CC_TERMS"]["observed"]["literal_terms"]) == 5
            and not REVIEW["rights"]["individual_third_party_material_reuse_verified"]
        ),
        "whole_part_relationship_uses_summary_concept_doi": relation_matches(REVIEW, by_id),
        "negative_cases_reject_misidentification": (
            not relation_matches(invalid_relation, by_id)
            and not edition_matches(invalid_full, by_id["FULL_PUBLIC"])
            and not file_matches(invalid_file, spm_rec, by_id["SPM_FILE_HEAD"])
            and not file_matches(fake_verification, full_rec, by_id["FULL_FILE_HEAD"])
        ),
        "no_payload_mapping_freeze_or_gate_approval": (
            RECEIPTS["distribution_payload_requests"] == REVIEW["conclusion"]["payload_downloads"] == 0
            and REVIEW["mapping_index"] == 226
            and REVIEW["conclusion"]["g2"] == "open"
            and REVIEW["conclusion"]["mapping_relationship"] == "partial_overlap_candidate"
            and not any(REVIEW["conclusion"][name] for name in (
                "a_track_conclusion_level_coverage_verified", "e_track_conclusion_level_coverage_verified",
                "decomposition_information_loss_verified", "mapping_freeze"))
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
