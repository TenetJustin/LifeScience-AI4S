"""Reconcile the ESA release, article and institutional permissions offline."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import ANCHORS, BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return ROWS[key]["observed"]


def relation(metadata, kind, target):
    return any(row["relationType"] == kind and row["relatedIdentifier"] == target for row in metadata["relatedIdentifiers"])


def issue(entry, tag):
    registry = observed(tag + "_UBFC_REGISTRY")
    article = observed(tag + "_JOURNAL")
    year, month, day = map(int, entry["article_online"].split("-"))
    return (
        entry["release"] == registry["version"] and entry["issued"] == registry["issued"]
        and entry["institutional_registry_doi"] == registry["doi"]
        and entry["esa_native_dataset_doi"] is None
        and entry["summary_article"] == article["DOI"] and article["type"] == "journal-article"
        and article["published-online"]["date-parts"] == [[year, month, day]]
        and observed(tag + "_PAPERS")["officially_links_journal"]
    )


def scientific_scope(case, early, full):
    before = observed("EDR3_UBFC_REGISTRY")
    after = observed("DR3_UBFC_REGISTRY")
    return (
        case["early_photometry_and_astrometry_are_base_of_full_release"]
        and case["esa_notes_g_band_correction"] and case["esa_full_release_adds_spectra_and_variability_products"]
        and not case["latest_release_is_identical_to_earlier"] and not case["whole_record_or_file_equivalence_verified"]
        and case["metadata_identifies_institutional_version_relations"]
        and relation(after, "IsNewVersionOf", early["institutional_registry_doi"])
        and relation(before, "IsPreviousVersionOf", full["institutional_registry_doi"])
        and relation(after, "IsCitedBy", full["summary_article"])
        and relation(before, "IsCitedBy", case["early_registry_citation_is_corrigendum"])
        and case["early_registry_citation_is_corrigendum"] == early["summary_article"] + "e"
        and observed("EDR3_PAPERS")["officially_links_corrigendum"]
    )


def rights_scope(case):
    return (
        case["esa_gaia_data"] == "CC BY-NC 3.0 IGO" and case["esa_commercial_use_requires_prior_authorisation"]
        and case["institutional_registries_report"] == "CC BY 3.0 Unported"
        and all("cc-by-3.0" in {item.get("rightsIdentifier") for item in observed(tag + "_UBFC_REGISTRY")["rightsList"]}
                for tag in ("EDR3", "DR3"))
        and case["journal_dr3_article_reports"] == "https://creativecommons.org/licenses/by/4.0"
        and observed("DR3_JOURNAL")["license"][0]["URL"] == case["journal_dr3_article_reports"]
        and case["rights_difference_unresolved_for_institutional_data"]
        and not case["symmetrically_transfer_any_article_or_registry_rights_to_esa_data"]
    )


def access_scope(case):
    return (
        observed("ESA_CREDITS")["links_both_native_doi_entries"]
        and all(ROWS[tag + "_ESA_DOI_ENTRY"]["status"] == case["native_entry_initial_status"] == 301
                and ROWS[tag + "_ESA_DOI_ENTRY"]["headers"]["Location"].startswith("http://esdcdoi.esac.esa.int/")
                and ROWS[tag + "_ESA_DOI_HTTPS_DIAGNOSTIC"]["status"] == case["native_entry_https_diagnostic_status"] == 302
                and ROWS[tag + "_ESA_DOI_HTTPS_DIAGNOSTIC"]["headers"]["Location"].endswith("/downtime_page.html")
                and ROWS[tag + "_DOCUMENTATION_HEAD"]["status"] == 200 for tag in ("EDR3", "DR3"))
        and ROWS["UNVERIFIED_DR3_DOI_CLAIM"]["status"] == 404
        and case["native_entry_downtime_redirect_present"] and case["guessed_data_doi_not_verified"]
        and not case["statistical_download_file_status_verified"]
    )


def rejects(rule, case, key, value, *extra):
    changed = deepcopy(case)
    changed[key] = value
    return not rule(changed, *extra)


def verify():
    earlier, later = REVIEW["editions"]
    scope, rights, access, limits = (REVIEW[key] for key in ("scope", "rights", "access", "limits"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "exact_requests_and_observed_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 13, 301: 2, 302: 2, 404: 1}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == target[:2] for key, target in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "release_content_dates_and_journal_citations": (
            "ESA Gaia DR3" in prior
            and all(set(observed(key)["anchors"]) == set(expected) and all(observed(key)["anchors"].values())
                    for key, expected in ANCHORS.items())
            and issue(earlier, "EDR3") and issue(later, "DR3") and scientific_scope(scope, earlier, later)
        ),
        "institutional_and_esa_rights_conflict_preserved": rights_scope(rights),
        "esa_native_doi_links_unresolved_and_science_files_not_identified": access_scope(access),
        "reject_redirect_or_registry_misidentification_and_rights_transfer": (
            rejects(issue, later, "esa_native_dataset_doi", later["institutional_registry_doi"], "DR3")
            and rejects(scientific_scope, scope, "latest_release_is_identical_to_earlier", True, earlier, later)
            and rejects(rights_scope, rights, "symmetrically_transfer_any_article_or_registry_rights_to_esa_data", True)
        ),
        "no_data_or_gate_changes": (
            limits["science_payload_requests"] == RECEIPTS["science_payload_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[key] for key in ("coordinates_or_measurement_values_retained",
                                                "formal_admission", "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
