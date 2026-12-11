"""Check the fixed EDI citation, permission boundary and single mirrored HEAD."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import DAILY, DAILY_TARGET, DOI, EML, LANDING, LIMIT, PACKAGE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "259425eca2ebca0a92549eccad01e071161d861f"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def package_scope(record):
    registry = observed("H62-DATACITE")
    harvard = observed("H62-HARVARD")
    portal = observed("H62-EDI-PORTAL")
    return (
        record["owner_catalogue_id"] == "HF003" and record["owner_version_label"] == "v.37" and harvard["citation_matches_fixed_release"]
        and harvard["links_exact_package_metadata"] and record["edi_package_id"] == PACKAGE
        and record["doi"] == registry["doi"] == DOI and registry["types"]["resourceTypeGeneral"] == "Dataset"
        and record["issued_year"] == registry["publicationYear"] == 2024
        and registry["dates"] == [{"date": "2024", "dateType": "Issued"}] and record["exact_issued_date"] is None
        and record["doi_registered_utc"] == registry["registered"] == "2024-02-16T14:27:33.000Z"
        and record["registry_numeric_version"] is registry["version"] is None and record["datacite_rights_list"] == registry["rightsList"] == []
        and RECEIPTS["H62-DOI"]["location"] == registry["url"] == LANDING
        and record["edi_portal_response_status"] == RECEIPTS["H62-EDI-PORTAL"]["status"] == 200
        and not portal["body_contains_package_id"] and not portal["body_contains_hf003_title_phrase"]
        and not record["edi_portal_contains_package_metadata"] and portal["links_edi_data_policy"]
        and RECEIPTS["H62-EDI-EML"]["url"] == EML
        and record["edi_eml_response_status"] == RECEIPTS["H62-EDI-EML"]["status"] == 403
        and record["dataone_resolve_response_status"] == RECEIPTS["H62-DATAONE-RESOLVE"]["status"] == 503
        and record["dataone_system_metadata_response_status"] == RECEIPTS["H62-DATAONE-META"]["status"] == 503
        and not record["fixed_package_access_control_verified"] and not record["auth_requirement_or_embargo_inferred_from_errors"]
    )


def rights_scope(record):
    owner = observed("H62-HARVARD")
    policy = observed("H62-EDI-POLICY")
    return (
        record["licence_on_harvard_dataset_page"] == "CC0-1.0" and owner["shows_license_cc0"] and owner["links_cc0_spdx"]
        and record["owner_requests_notification_and_acknowledgement"]
        and owner["author_notification_requested"] and owner["calls_for_proper_acknowledgement"]
        and record["owner_consultation_strongly_encouraged"] and owner["consultation_strongly_encouraged"]
        and record["edi_global_policy_updated"] == policy["policy_display_updated"] == "2026-04-01"
        and record["policy_allows_package_specific_data_access_controls"]
        and all(policy[key] for key in (
            "supports_package_data_access_controls", "access_control_must_be_stated_in_package_metadata",
            "restricted_data_not_shared_to_dataone", "follows_depositor_rights_from_metadata", "describes_default_cc0_and_etiquette",
        ))
        and not record["fixed_package_is_freely_downloadable_inferred"]
        and not record["file_specific_training_or_redistribution_rules_verified"]
    )


def file_scope(record):
    link = RECEIPTS["H62-HARVARD-FILE-LINK"]
    target = RECEIPTS["H62-HARVARD-FILE-TARGET"]
    headers = target["headers"]
    return (
        observed("H62-HARVARD")["links_unversioned_author_csv"] and record["filename"] == DAILY.rsplit("/", 1)[1]
        and link["url"] == DAILY and link["method"] == target["method"] == "HEAD"
        and record["head_link_status"] == link["status"] == 302 and link["location"] == target["url"] == DAILY_TARGET
        and record["head_exact_target_status"] == target["status"] == 200
        and record["head_length"] == int(headers["Content-Length"]) == 13969
        and record["head_last_modified"] == headers["Last-Modified"] == "Sat, 10 Feb 2024 22:42:41 GMT"
        and record["head_etag"] == headers["ETag"]
        and not any(record[key] for key in (
            "file_content_verified", "identical_to_edi_package_file_verified", "head_modification_time_used_as_release_date",
        ))
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key][:2] and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["status"] == 200 and row["method"] == "GET")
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
    prior = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_scope_review']}"], cwd=ROOT))
    package, rights, component = (REVIEW[key] for key in ("package", "rights", "author_hosted_component"))
    return {
        "precise_requests_and_observed_access_statuses": (
            set(RECEIPTS) == set(SOURCES) and Counter(row["status"] for row in RECEIPTS.values()) == {200: 5, 302: 2, 403: 1, 503: 2}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "fixed_package_citation_and_unverified_file_access": package_scope(package),
        "publisher_cc0_and_edi_policy_layer": rights_scope(rights),
        "single_author_hosted_head_and_unverified_package_equivalence": file_scope(component),
        "rejects_doi_registration_as_release_or_permissions_from_200_or_503": (
            rejects(package_scope, package, exact_issued_date="2024-02-16", auth_requirement_or_embargo_inferred_from_errors=True)
            and rejects(rights_scope, rights, fixed_package_is_freely_downloadable_inferred=True)
            and rejects(file_scope, component, identical_to_edi_package_file_verified=True, head_modification_time_used_as_release_date=True)
        ),
        "existing_dreq_no_payload_geography_remote_updates_or_gate_change": (
            REVIEW["baseline"] == BASELINE and REVIEW["demand_id"] == prior["dreq"] == "DREQ-0190" and not prior["formal_approval"]
            and all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and re.search(r'"(?:coordinates|latitude|longitude|methods|coverage|files)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
