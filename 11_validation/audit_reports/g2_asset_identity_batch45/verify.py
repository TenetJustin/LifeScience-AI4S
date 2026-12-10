"""Recheck CDS identities, the two ERA5T correction windows and rights scope."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess
from urllib.parse import urljoin

from collect import ANCHORS, BASELINE, CDS, DATA_DOIS, PAPER, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {row["id"]: row for row in RECEIPTS["sources"]}


def evidence(name):
    return ROWS[name]["observed"]


def catalogue_identity(product):
    key = product["programme_key"]
    doi = product["doi"]
    registry = evidence(key + "_REGISTRY")
    resolver = ROWS[key + "_DOI_HEAD"]
    return (
        doi == DATA_DOIS[key] == registry["doi"] and registry["titles"] == [{"title": product["title"]}]
        and registry["version"] is None and registry["relatedIdentifiers"] == []
        and registry["dates"] == [{"date": "2018", "dateType": "Issued"}]
        and resolver["status"] == 302 and resolver["headers"]["Location"] == registry["url"] == CDS + "/doi/" + doi
        and all(evidence(key + "_CATALOGUE").values())
    )


def correction_scope(case):
    return (
        case["windows"] == [["2021-09-01", "2021-12-13"], ["2024-07-01", "2024-11-17"]]
        and case["final_differs_from_era5t"]
        and case["document_contains_stale_once_wording_alongside_two_named_cases"]
        and case["old_cds_disk_preliminary_copy_unavailable_after_overwrite"]
        and not case["original_provisional_snapshot_currently_verified"]
        and not case["identified_difference_for_each_specific_variable_or_file"]
    )


def rights_scope(case):
    article = evidence("PRIMARY_ARTICLE")
    return (
        case["cds_product_terms"] == "CC BY 4.0" and case["cds_licence_page_revision"] == 1
        and all(evidence("CDS_LICENCE_PAGE").values()) and all(evidence("CDS_LICENCE_TEXT").values())
        and all(evidence(key + "_REGISTRY")["rightsList"] == [] for key in DATA_DOIS)
        and not case["datacite_has_explicit_rights"]
        and case["paper_doi"] == article["DOI"] == PAPER and article["type"] == "journal-article"
        and case["paper_issued"] == "2020-06-15" and article["published"]["date-parts"] == [[2020, 6, 15]]
        and article["license"][0]["URL"] == "http://creativecommons.org/licenses/by/4.0/"
        and case["paper_licence_is_separately_registered"]
        and not case["paper_rights_used_to_license_dataset"]
        and not case["terms_or_visibility_establish_previous_file_access"]
    )


def rejects(predicate, case, key, value):
    changed = deepcopy(case)
    changed[key] = value
    return not predicate(changed)


def verify():
    products = REVIEW["catalogued_products"]
    catalogues, corrected, rights, limits = (REVIEW[key] for key in ("catalogues", "recorded_corrections", "rights", "limits"))
    current_doc = evidence("ECMWF_CURRENT_DOCUMENT")
    old_doc = ROWS["ECMWF_HISTORICAL_DOC_HEAD"]
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "exact_methods_redirect_outcomes_and_payload_bounds": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 8, 302: 3}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == decl[:2] for key, decl in SOURCES.items())
            and all(row["effective_url"] == row["url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
            and old_doc["status"] == 302 and urljoin(old_doc["url"], old_doc["headers"]["Location"])
            == ROWS["ECMWF_CURRENT_DOCUMENT"]["url"]
        ),
        "two_distinct_exact_cds_products_and_timestamps": (
            len(products) == 2 and {p["programme_key"] for p in products} == set(DATA_DOIS)
            and all(catalogue_identity(product) for product in products)
            and current_doc["links_both_cds_products"]
            and catalogues["published_as_seen"] == "2018-06-14" and catalogues["catalogue_updated_as_seen"] == "2026-12-10"
            and catalogues["dataset_registries_give_only_year_issued"] == "2018"
            and not catalogues["catalogue_refresh_is_a_fixed_data_release"] and not catalogues["registries_identify_provisional_versions"]
        ),
        "consolidation_two_corrections_and_original_provisional_limit": (
            set(current_doc["correction_and_access_anchors"]) == set(ANCHORS)
            and all(current_doc["correction_and_access_anchors"].values())
            and correction_scope(corrected)
        ),
        "publisher_dataset_permission_and_separate_publication": current_doc["links_publication"] and rights_scope(rights),
        "negative_examples_reject_missing_window_provisional_snapshot_or_licence_transfer": (
            rejects(correction_scope, corrected, "windows", [["2021-09-01", "2021-12-13"]])
            and rejects(correction_scope, corrected, "original_provisional_snapshot_currently_verified", True)
            and rejects(rights_scope, rights, "paper_rights_used_to_license_dataset", True)
        ),
        "retains_independent_measurement_scope_and_gates": (
            "ERA5 将观测和先前模式预报通过同化生成网格再分析" in prior
            and limits["science_payload_requests"] == RECEIPTS["science_payload_requests"] == 0
            and not RECEIPTS["redirects_followed"] and not limits["redirects_followed"]
            and not any(limits[key] for key in ("saved_scientific_values_methods_or_positions",
                                                "historical_mapping_changed", "formal_admission",
                                                "direct_weather_measurements_or_ground_truth_confirmed"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }


if __name__ == "__main__":
    checks = verify()
    report = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["passed"] else 1)
