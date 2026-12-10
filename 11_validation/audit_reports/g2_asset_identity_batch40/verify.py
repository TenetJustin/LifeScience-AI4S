"""Recheck coverage, references and access limits for the two GSW releases."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import ANCHORS, BASELINE, EXTENDED, LEGACY, REVISED, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def historic_release(old, prior):
    return (
        old["release"] == prior["jrc"]["version"] == "1.4"
        and old["annual_asset_id"] == prior["jrc"]["id"] == LEGACY
        and old["annual_interval"] == [1984, 2021]
        and old["publisher_deprecates_version"] and old["public_catalog_available"]
        and not old["deprecation_proves_runtime_removed"]
    )


def recent_release(new):
    return (
        new["release"] == "1.5" and new["publisher_catalogue_update_displayed"] == "15-10-2026"
        and new["publisher_formal_release_date"] is None
        and new["long_term_summary_interval"] == [1984, 2024]
        and new["recomputed_yearly_collection"] == REVISED and new["recomputed_interval"] == [2016, 2021]
        and new["extended_yearly_collection"] == EXTENDED and new["extended_interval"] == [2022, 2024]
        and new["recomputation_source"] == "Landsat Collection 1"
        and new["extension_source"] == "Landsat Collection 2"
        and not new["yearly_extensions_contain_1984_2024"]
        and not new["historical_yearly_values_byte_equal_or_unchanged"]
        and new["official_release_catalog_reports_monthly_recurrence_limitation_in_both_versions"]
    )


def link_to_paper(paper):
    direct = ROWS["CROSSREF_2016_ARTICLE"]["observed"]
    first = RECEIPTS["initial_crossref_success"]
    return (
        direct == first["observed"] and first["url"] == ROWS["CROSSREF_2016_ARTICLE"]["url"]
        and first["status"] == 200 and re.fullmatch(r"[0-9a-f]{64}", first["metadata_sha256"])
        and paper["paper_doi"] == direct["DOI"] == "10.1038/nature20584"
        and direct["type"] == "journal-article" and direct["published"]["date-parts"] == [[2016, 12, 7]]
        and paper["paper_publication_date"] == "2016-12-07"
        and paper["only_paper_validated_version_of_record_interval"] == [1984, 2015]
        and not paper["v14_or_v15_inherits_the_original_validation"]
    )


def access_and_rights(case):
    probes = {"old": "GEE_LEGACY_ASSET_HEAD", "recomputed": "GEE_REVISED_ASSET_HEAD", "extension": "GEE_EXTENSION_ASSET_HEAD"}
    return (
        case["public_distribution_notice_with_attribution"] and case["dataset_and_paper_acknowledgement"]
        and case["required_if_publishing_map"] == "Source: EC JRC/Google"
        and case["independent_spdx_identifier_confirmed"] is None
        and all(ROWS[probe]["method"] == "HEAD" and case["anonymous_asset_head_statuses"][label] == ROWS[probe]["status"] == 404
                for label, probe in probes.items())
        and not case["underlying_restricted_runtime_permission_inferred"]
        and not case["asset_runtime_removed_or_permissions_inferred_from_head"]
    )


def rejects(predicate, instance, key, false_value):
    changed = deepcopy(instance)
    changed[key] = false_value
    return not predicate(changed)


def verify():
    review_objects = ("legacy", "newer", "publication", "access_and_rights", "limits")
    old, new, paper, rights, limits = (REVIEW[k] for k in review_objects)
    prior = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_case_path']}"], cwd=ROOT, text=True))
    guides = [ROWS[key] for key in ("JRC_2021_GUIDE_HEAD", "JRC_2024_GUIDE_HEAD")]
    return {
        "fixed_requirements_and_no_redirects_or_bodies": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 5, 404: 3}
            and limits["science_file_or_guide_body_requests"] == RECEIPTS["science_file_or_guide_body_requests"] == 0
            and not RECEIPTS["redirects_followed"] and not limits["redirects_followed"]
            and all((ROWS[key]["method"], ROWS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(row["effective_url"] == row["url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "official_release_and_catalogue_statements": all(
            set(ROWS[key]["observed"]["anchors"]) == set(required) and all(ROWS[key]["observed"]["anchors"].values())
            for key, required in ANCHORS.items()
        ),
        "separate_release_intervals_and_scientific_roles": historic_release(old, prior) and recent_release(new),
        "the_two_guide_objects_and_paper_validation_scope": (
            ROWS["JRC_RELEASE_CATALOGUE"]["observed"]["published_latest_guide_link"]
            and all(g["status"] == 200 and g["method"] == "HEAD" and g["headers"]["Content-Type"] == "application/pdf" for g in guides)
            and [int(g["headers"]["Content-Length"]) for g in guides] == [1367842, 1142853]
            and guides[0]["headers"]["ETag"] != guides[1]["headers"]["ETag"]
            and link_to_paper(paper) and REVIEW["intermediate_probe"]["status"] == 429
        ),
        "distinct_publisher_rights_and_asset_access": access_and_rights(rights),
        "negative_examples_reject_v15_overlap_equivalence_legacy_validation_and_permission": (
            rejects(recent_release, new, "yearly_extensions_contain_1984_2024", True)
            and rejects(recent_release, new, "historical_yearly_values_byte_equal_or_unchanged", True)
            and rejects(link_to_paper, paper, "v14_or_v15_inherits_the_original_validation", True)
            and rejects(access_and_rights, rights, "asset_runtime_removed_or_permissions_inferred_from_head", True)
        ),
        "no_coordinates_ground_truth_or_gate_changes": (
            REVIEW["existing_case"] == prior["case_id"] == "P08A-09"
            and not any(limits[k] for k in ("coordinates_outputs_or_models_retained", "guide_pdf_content_examined",
                                          "treated_as_worldcover_ground_truth", "historical_mapping_changed", "formal_admission"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
