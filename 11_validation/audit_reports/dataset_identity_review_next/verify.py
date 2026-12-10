"""Replay public receipts and fixed project bindings for the Phase 14 sample."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, BUCKET, ENDPOINTS, world_key


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
SOURCES = {item["id"]: item for item in RECEIPTS["sources"]}


def observation(key):
    return SOURCES[key]["observed"]


def historical_binding_matches(row):
    original = subprocess.check_output(["git", "show", f"{BASELINE}:{row['source']}"], cwd=ROOT, text=True)
    if "identifier_source" in row:
        identified = subprocess.check_output(["git", "show", f"{BASELINE}:{row['identifier_source']}"], cwd=ROOT, text=True)
    else:
        identified = original
    return row["case_id"] in original and row["historical_identifier"] in identified


def world_edition_matches(edition, name, source_prefix):
    archive = observation(f"{source_prefix}_ARCHIVE")
    registered = observation(f"{source_prefix}_DOI")
    return (
        (edition["doi"], edition["doi_type"], name) == (
            registered["doi"], registered["types"]["resourceTypeGeneral"], registered["version"])
        and (edition["doi"], edition["concept_doi"], edition["issued"]) == (
            archive["doi"], archive["concept"], archive["archive_date"])
        and f"{edition['reference_year']} {name}" in archive["title"]
        and any(item["relationType"] == "IsVersionOf" and item["relatedIdentifier"] == edition["concept_doi"]
                for item in registered["relatedIdentifiers"])
        and registered["rightsList"][0]["rightsIdentifier"] == archive["license"] == "cc-by-4.0"
    )


def world_component_matches(component):
    receipt = SOURCES[component["id"]]
    kinds = {"model_classification": "Map", "input_quality_metadata": "InputQuality"}
    size = int(receipt["headers"]["Content-Length"]) if receipt["status"] == 200 else None
    return (
        component["role"] in kinds
        and receipt["url"] == BUCKET + world_key(component["tile"], kinds[component["role"]])
        and receipt["status"] == component["status"]
        and receipt["method"] == "HEAD"
        and component["bytes"] == size
        and "metadata_sha256" not in receipt
    )


def neon_release_matches(release):
    name = release["version"]
    year = name.split("-")[1]
    product = observation("NEON_PRODUCT")
    catalog = next(item for item in product["releases"] if item["release"] == name)
    published = observation(f"NEON_{year}_PAGE")
    registered = observation(f"NEON_V{year}_DOI")
    dates = {item["dateType"]: item["date"] for item in registered["dates"]}
    return (
        f"https://doi.org/{release['doi']}" == catalog["productDoi"]["url"] == published["identifier"]
        and release["doi"] == registered["doi"]
        and name == published["version"] == registered["version"]
        and release["issued"] == dates["Issued"] and release["collected"] == dates["Collected"]
        and release["issuer_description_license"] == published["license"] == "https://spdx.org/licenses/CC-BY-4.0"
        and release["datacite_rights"] == registered["rightsList"][0]["rightsIdentifier"] == "cc0 1.0"
        and release["head"] == SOURCES[f"NEON_{year}_FILE"]["status"] == 403
        and release["site_month_in_current_api"] == (name in product["harv_releases_with_2021_07"])
    )


def cited_animaltraits_release(animal):
    paper = observation("AT_PAPER")
    exact = next(item for item in animal["versions"] if item["version"] == "v1.0.7")
    return (
        animal["article_reference"] == paper["reference_anchor"]
        and animal["article_doi"] == paper["publisher_article_doi"]
        and animal["article_cited_release_doi"] == exact["doi"] != animal["article_doi"]
        and exact["doi"] in paper["reference"] and exact["version"] in paper["reference"]
        and animal["concept_doi"] not in paper["reference"]
    )


def verify():
    world = REVIEW["worldcover"]
    editions = world["release_dois"]
    v100, v200 = editions["v100"], editions["v200"]
    neon = REVIEW["neon"]
    animal = REVIEW["animaltraits"]
    v106, v107 = animal["versions"]
    animal_archives = [observation(key) for key in ("AT_V106_ARCHIVE", "AT_V107_ARCHIVE")]
    concept_versions = {item["relatedIdentifier"] for item in observation("AT_CONCEPT_DOI")["relatedIdentifiers"]
                        if item["relationType"] == "HasVersion"}
    wrong_concept = deepcopy(v200)
    wrong_concept["concept_doi"] = v100["concept_doi"]
    wrong_tile = deepcopy(world["components"][-1])
    wrong_tile["tile"] = "N00E006"
    wrong_rights = deepcopy(neon["release_records"][1])
    wrong_rights["issuer_description_license"] = "https://creativecommons.org/publicdomain/zero/1.0/"
    wrong_ref = deepcopy(animal)
    wrong_ref["article_cited_release_doi"] = animal["concept_doi"]
    checks = {
        "fixed_original_paths_and_bounded_responses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and all(historical_binding_matches(row) for row in REVIEW["existing_bindings"])
            and set(SOURCES) == set(ENDPOINTS)
            and all((SOURCES[key]["method"], SOURCES[key]["url"]) == endpoint[:2]
                    for key, endpoint in ENDPOINTS.items())
            and Counter(item["status"] for item in SOURCES.values()) == {200: 23, 403: 2, 404: 1}
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in SOURCES.values() if item["method"] == "GET")
        ),
        "six_unique_registered_release_dois_and_same_title_reviews": (
            len({v100["doi"], v200["doi"], v106["doi"], v107["doi"],
                 *(item["doi"] for item in neon["release_records"])}) == 6
            and len({item["title"] for item in animal_archives}) == 1
            and v106["doi"] != v107["doi"]
        ),
        "worldcover_reference_years_have_different_concept_dois": (
            world_edition_matches(v100, "v100", "WC_V100") and world_edition_matches(v200, "v200", "WC_V200")
            and v100["concept_doi"] != v200["concept_doi"] and not world["shared_concept_doi"]
            and all(item["doi"] in observation("WC_OWNER")["anchors"] for item in editions.values())
            and observation("WC_OWNER")["public_license_link"]
            and observation("WC_V200_ARCHIVE")["cites_worldcover_v100"]
        ),
        "worldcover_components_are_exact_per_tile_and_distinct_roles": (
            all(world_component_matches(item) for item in world["components"])
            and observation("WC_IQ_N00_LIST")["objects"] == []
            and observation("WC_IQ_S51_LIST")["objects"][0]["bytes"] == world["components"][-1]["bytes"]
            and not world["independent_truth_verified"]
        ),
        "neon_rights_diverge_and_both_directory_requests_are_restricted": (
            neon["product_code"] == observation("NEON_PRODUCT")["product"]
            and all(neon_release_matches(item) for item in neon["release_records"])
            and len(observation("NEON_POLICY")["anchors"]) == 4
            and neon["acquisition_date_determines_reuse"] and not neon["prior_2025_site_month_availability_proved"]
            and not neon["data_file_manifest_verified"]
        ),
        "animaltraits_exact_releases_have_own_archives_shared_concept_and_paper_citation": (
            {v106["doi"], v107["doi"]} <= concept_versions
            and all(release["doi"] == archive["doi"] and release["version"] == archive["version"]
                    and animal["concept_doi"] == archive["concept"] and animal["common_archive_date"] == archive["archive_date"]
                    and any(item["name"] == release["archive_name"] and item["bytes"] == release["archive_bytes"]
                            for item in archive["files"])
                    for release, archive in zip(animal["versions"], animal_archives))
            and animal_archives[0]["files"] != animal_archives[1]["files"]
            and cited_animaltraits_release(animal)
        ),
        "animaltraits_licence_document_matches_only_verified_archive": (
            observation("AT_V107_LICENSE")["cc0_text"]
            and any(item["name"] == "LICENSE" and item["archive_md5"] ==
                    "md5:" + observation("AT_V107_LICENSE")["document_md5_for_archive_match"]
                    for item in animal_archives[1]["files"])
            and all(item["name"] != "LICENSE" for item in animal_archives[0]["files"])
            and v106["exact_reuse_terms"] is None and not animal["third_party_inputs_reuse_verified"]
        ),
        "negative_fixtures_reject_concept_tile_rights_and_citation_confusions": (
            not world_edition_matches(wrong_concept, "v200", "WC_V200")
            and not world_component_matches(wrong_tile) and not neon_release_matches(wrong_rights)
            and not cited_animaltraits_release(wrong_ref)
        ),
        "no_payload_or_whole_catalogue_approval": (
            RECEIPTS["data_payload_requests"] == RECEIPTS["form_submissions"] == 0
            and not REVIEW["historical_bindings_changed"] and not REVIEW["audited_complete_catalog"]
            and REVIEW["g2"] == REVIEW["g3"] == "open" and REVIEW["recommended_task_status"] == "partial"
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
