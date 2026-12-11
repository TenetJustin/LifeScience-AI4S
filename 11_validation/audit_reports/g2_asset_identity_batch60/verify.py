"""Replay NEON editions, guide metadata and their intentionally separate scope."""

from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import DOIS, GUIDES, LIMIT, P, QUICK_START, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "f9b63038907b83980ac9e41fffe893c5195e274a"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(key):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW[key]}"], cwd=ROOT))


def observed(key):
    return RECEIPTS[key]["observed"]


def edition_scope(year, record):
    registrar = observed(f"P60-DATACITE-{year}")
    release = observed(f"P60-ISSUE-{year}")
    product = observed("P60-PRODUCT")
    page = observed(f"P60-PAGE-{year}")["dataset_rows"]
    doi_url = "https://doi.org/" + DOIS[year]
    dates = {row["dateType"]: row["date"] for row in registrar["dates"]}
    listed = next(row for row in product["release_records"] if row["release"] == "RELEASE-" + year)
    return (
        REVIEW["product"] == product["productCode"] == P and record["doi"] == registrar["doi"] == DOIS[year]
        and record["label"] == release["release"] == registrar["version"] == listed["release"] == "RELEASE-" + year
        and record["issued"] == dates["Issued"] and record["collection_interval"] == dates["Collected"]
        and record["release_api_generated_utc"] == release["generationDate"] == listed["generationDate"]
        and release["product_rows"] == [{"productCode": P, "productName": product["productName"], "productDoi": doi_url}]
        and listed["productDoi"]["url"] == doi_url and registrar["relatedIdentifiers"] == []
        and release["selected_product_entry_keys"] == ["productCode", "productDescription", "productDoi", "productName"]
        and record["release_specific_dictionary_id"] is None
        and record["registered_rights"] == "CC0-1.0" and registrar["rightsList"][0]["rightsIdentifier"] == "cc0 1.0"
        and len(page) == 1 and page[0]["identifier"] == doi_url and page[0]["version"] == record["label"]
        and record["current_portal_rights"] == "CC-BY-4.0" and page[0]["license"].endswith(record["current_portal_rights"])
        and registrar["url"] == RECEIPTS[f"P60-PAGE-{year}"]["url"]
    )


def guide_scope(record, previous, prior_receipts):
    specs = observed("P60-PRODUCT")["selected_specs"]
    dates = previous["neon_case"]["guides"]
    releases = REVIEW["releases"]
    return (
        record["vF_date_from_prior_title_page"] == dates["F"] == "2025-05-07"
        and record["vG_date_from_prior_title_page"] == dates["G"] == "2026-03-16"
        and releases["2025"]["issued"] < dates["F"] < releases["2026"]["issued"] < dates["G"]
        and not dates["exact_release_guide_binding_verified"]
        and {row["specNumber"] for row in specs} == {GUIDES["G"], QUICK_START}
        and record["current_product_catalogue_guide"] == GUIDES["G"]
        and record["current_product_catalogue_quick_start"] == QUICK_START
        and specs[0]["specNumber"] == GUIDES["G"] and specs[0]["specSize"] == record["vG_head_length"]
        and all(row["keys"] == ["specDescription", "specId", "specNumber", "specSize", "specType", "specUrl"] for row in specs)
        and all(observed(f"P60-ISSUE-{year}")["release_artifact_types"] == [record["issue_catalogue_artifact_type"]]
                for year in releases)
        and record["issue_catalogue_artifact_type"] == "MANIFEST_AVAILABLE"
        and all(receipt["headers"]["Content-Disposition"] == f'attachment; filename="{GUIDES[letter]}.pdf"'
                and receipt["content_type"] == "application/pdf"
                and int(receipt["headers"]["Content-Length"]) == record[f"v{letter}_head_length"]
                == next(row["response_bytes"] for row in prior_receipts["source_records"] if row["id"] == f"NEON_PHENO_GUIDE_V{letter}")
                for letter, receipt in ((key, RECEIPTS[f"P60-GUIDE-{key}"]) for key in GUIDES))
        and not any(record[key] for key in (
            "current_guide_applies_retroactively", "guide_equals_release_dictionary",
            "manifest_inspected", "guide_bytes_verified_by_digest_this_round",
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
    prior = at_baseline("prior_science_review")
    prior_receipts = at_baseline("prior_guide_receipts")
    prior_policy = at_baseline("prior_copy_policy_review")["policy"]
    scope = REVIEW["scientific_scope"]
    releases = REVIEW["releases"]
    docs = REVIEW["document_scope"]
    return {
        "only_nine_bounded_metadata_and_head_receipts": (
            set(RECEIPTS) == set(SOURCES) and all(row["status"] == 200 for row in RECEIPTS.values())
            and all(receipt_valid(key, row) for key, row in RECEIPTS.items())
            and sum(row["method"] == "HEAD" for row in RECEIPTS.values()) == 2
        ),
        "fixed_doi_dates_collection_window_and_licence_layers": (
            set(releases) == set(DOIS) and all(edition_scope(year, row) for year, row in releases.items())
            and releases["2025"]["collection_interval"] == "2013-08-01/2023-12-31"
            and releases["2026"]["collection_interval"] == "2013-08-01/2024-12-31"
            and prior_policy["pre_change_downloaded_copies_keep_cc0"]
            and not prior_policy["old_release_automatically_grants_cc0_for_new_download"]
        ),
        "product_level_documents_and_unverified_release_dictionary": guide_scope(docs, prior, prior_receipts),
        "existing_candidate_scope_and_unverified_missing_value_semantics": (
            REVIEW["baseline"] == BASELINE and REVIEW["demand_id"] == prior["dreq_id"] == "DREQ-0190"
            and scope["mapping_row"] == 52
            and [scope["candidate_a"], scope["candidate_e"]] == prior["conditional_paths_only"]
            and scope["candidate_role"] == "direct_phenophase_status_on_observation_date"
            and not any(scope[key] for key in (
                "release_specific_missingness_encoding_verified", "derived_onset_peak_end_validated", "formally_admitted",
            ))
        ),
        "rejects_crossed_doi_guides_as_dictionaries_and_licence_transfer": (
            rejects(lambda row: edition_scope("2025", row), releases["2025"], doi=DOIS["2026"],
                    release_specific_dictionary_id=GUIDES["F"], current_portal_rights="CC0-1.0")
            and rejects(lambda row: guide_scope(row, prior, prior_receipts), docs,
                        current_guide_applies_retroactively=True, guide_equals_release_dictionary=True, manifest_inspected=True)
        ),
        "no_data_guide_body_locations_methods_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open" and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:coordinates|latitude|longitude|siteCodes|methods|files|locationAffected)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
