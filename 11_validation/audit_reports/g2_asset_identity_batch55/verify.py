"""Replay the fixed NEON DOI, release, licence timing and scientific boundaries."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import DOIS, LIMIT, PRODUCT, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "b0349fca23a58585c837fd567f76f5334196ceea"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def verify_edition(year, record):
    release = observed(f"N55-RELEASE-{year}")
    registry = observed(f"N55-REGISTRY-{year}")
    portal = observed(f"N55-PAGE-{year}")["dataset_rows"]
    doi_head = RECEIPTS[f"N55-DOI-{year}"]
    product = observed("N55-PRODUCT")
    version = f"RELEASE-{year}"
    doi_url = "https://doi.org/" + DOIS[year]
    product_version = next(row for row in product["selected_releases"] if row["release"] == version)
    dates = {row["dateType"]: row["date"] for row in registry["dates"]}
    return (
        product["productCode"] == REVIEW["product"] == PRODUCT
        and product["productName"] == REVIEW["title"] and product["mentions_counts"]
        and record["release"] == release["release"] == registry["version"] == version
        and record["doi"] == registry["doi"] == DOIS[year]
        and release["product_rows"] == [{"productCode": PRODUCT, "productName": REVIEW["title"], "productDoi": doi_url}]
        and product_version["productDoi"]["url"] == doi_url
        and record["issued"] == dates["Issued"] and record["collection_interval"] == dates["Collected"]
        and record["release_api_generated_utc"] == release["generationDate"] == product_version["generationDate"]
        and record["product_doi_generated_utc"] == product_version["productDoi"]["generationDate"]
        and record["registry_rights"] == "CC0-1.0" and registry["rightsList"][0]["rightsIdentifier"] == "cc0 1.0"
        and registry["identifiers"] == [{"identifier": PRODUCT, "identifierType": "NEON Data Product ID"}]
        and registry["describes_species_identification"] and registry["relatedIdentifiers"] == []
        and len(portal) == 1 and portal[0]["identifier"] == portal[0]["url"] == doi_url
        and portal[0]["version"] == version
        and portal[0]["license"] == "https://spdx.org/licenses/" + record["portal_rights"]
        and record["portal_rights"] == "CC-BY-4.0"
        and doi_head["status"] == 302 and doi_head["location"] == registry["url"] == RECEIPTS[f"N55-PAGE-{year}"]["url"]
    )


def policy_scope(policy):
    return (
        all(observed("N55-POLICY").values()) and all(observed("N55-PRIOR-COPY").values())
        and policy["change_announcement_date"] == "2026-06-30"
        and all(policy[key] for key in (
            "download_requires_login_or_api_token", "pre_change_downloaded_copies_keep_cc0", "new_downloads_require_attribution",
        ))
        and not policy["old_release_automatically_grants_cc0_for_new_download"]
        and not policy["acquired_copy_and_its_terms_verified"]
    )


def scientific_scope(scope):
    return (
        scope["allowed_role"] == "within_survey_event_species_observation_and_count"
        and scope["independent_cross_event_matrix_doi"] is None
        and not any(scope[key] for key in (
            "unrecorded_event_is_zero", "duplicate_resolution_and_comparable_effort_verified", "scope_promotes_formal_type",
        ))
    )


def receipt_valid(key, row):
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
    prior = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    case = next(row for row in prior["records"] if row["demand_id"] == REVIEW["demand_id"])
    editions = REVIEW["editions"]
    policy = REVIEW["policy"]
    scope = REVIEW["scientific_scope"]
    return {
        "only_fixed_metadata_sources_and_unfollowed_doi_headers": (
            set(RECEIPTS) == set(SOURCES) and Counter(row["status"] for row in RECEIPTS.values()) == {200: 9, 302: 2}
            and all(receipt_valid(key, row) for key, row in RECEIPTS.items())
        ),
        "distinct_releases_publisher_dois_and_collection_boundaries": (
            set(editions) == set(DOIS) and all(verify_edition(year, row) for year, row in editions.items())
            and editions["2025"]["doi"] != editions["2026"]["doi"]
            and editions["2025"]["collection_interval"].endswith("2023-07-31")
            and editions["2026"]["collection_interval"].endswith("2024-07-31")
        ),
        "current_portal_licence_and_historical_copies_separate": policy_scope(policy),
        "event_scope_keeps_independent_matrix_and_formal_type_open": (
            REVIEW["baseline"] == BASELINE and REVIEW["demand_id"] == "DREQ-0234"
            and case["disposition"] == "narrow_scope_ready_for_independent_review"
            and scope["candidate_paths"] == prior["conditional_paths"]
            and scope["candidate_mapping_row"] == prior["candidate_mapping_row"] == 90
            and scientific_scope(scope)
        ),
        "rejects_swapped_doi_old_licence_and_matrix_scope_inferences": (
            rejects(lambda row: verify_edition("2026", row), editions["2026"], doi=DOIS["2025"], portal_rights="CC0-1.0")
            and rejects(policy_scope, policy, old_release_automatically_grants_cc0_for_new_download=True)
            and rejects(scientific_scope, scope, independent_cross_event_matrix_doi=DOIS["2026"], unrecorded_event_is_zero=True)
        ),
        "no_payload_coordinates_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:geoLocations|siteCodes|coordinates|latitude|longitude|descriptions|files)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
