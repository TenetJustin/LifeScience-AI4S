"""Replay fixed metadata and reject unsupported edition and evidence conflations."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def relation(registry, predicate, doi):
    return any(item["relationType"] == predicate and item["relatedIdentifier"] == doi
               for item in registry["relatedIdentifiers"])


def release_pair_matches(item, prefix, nested_doi, concepts):
    registry = observed(f"{prefix}_DOI")
    archive = observed(f"{prefix}_ARCHIVE")
    return (
        nested_doi == archive["doi"] == registry["doi"]
        and item["concept_doi"] == archive["concept"]
        and relation(registry, "IsVersionOf", item["concept_doi"])
        and relation(concepts, "HasVersion", nested_doi)
        and archive["license"] == registry["rightsList"][0]["rightsIdentifier"] == item["archive_license"]
        and archive["access"] == "open"
    )


def biotime_identity(case):
    archive = observed("BIOTIME_ARCHIVE")
    native = observed("BIOTIME_NATIVE")
    registry = observed("BIOTIME_DOI")
    return (
        case["archive_public_version"] == native["version_label"] == "v4"
        and case["archive_structured_version"] is archive["metadata_version"] is registry["version"] is None
        and case["product_edition"] == "2.0" and f"BioTIME {case['product_edition']}" in archive["title"]
        and case["issued"] == archive["issued"]
        and "abundance estimates for species in sample events of ecological assemblages through time"
        in archive["description_anchors"]
        and not case["species_interaction_inferred_from_cooccurrence"]
    )


def version_chain_matches(case):
    archive_versions = {archive["doi"]: archive for archive in observed("BIOTIME_HISTORY")["releases"]}
    series = case["archive_series"]
    concept = observed("BIOTIME_CONCEPT")
    return (
        [item["archive_label"] for item in series] == ["v1", "v2", "v3", "v4"]
        and {item["doi"] for item in series} == set(archive_versions)
        and all(relation(concept, "HasVersion", item["doi"])
                and item["archive_label"] == observed(item["native_receipt"])["version_label"]
                and item["issued"] == archive_versions[item["doi"]]["issued"]
                and item["internal_revision"] == archive_versions[item["doi"]]["internal_revision"] for item in series)
        and len({item["internal_revision"] for item in series}) < len(series)
    )


def match_manifest(files, archive):
    directory = {item["name"]: item for item in archive["files"]}
    fields = ("name", "bytes", "repository_md5")
    return (
        len(files) == len(directory) == len({item["name"] for item in files})
        and all(all(item[field] == directory[item["name"]][field] for field in fields)
                and re.fullmatch(r"md5:[0-9a-f]{32}", item["repository_md5"]) for item in files)
        and all(RECORDS[item["head_receipt"]]["url"] == directory[item["name"]]["url"]
                and RECORDS[item["head_receipt"]]["method"] == "HEAD"
                and RECORDS[item["head_receipt"]]["status"] == 200
                and int(RECORDS[item["head_receipt"]]["headers"]["Content-Length"]) == item["bytes"]
                for item in files if "head_receipt" in item)
    )


def dopi_scope(case):
    archive = observed("DOPI1_ARCHIVE")
    registry = observed("DOPI1_DOI")
    dates = {item["dateType"]: item["date"] for item in registry["dates"]}
    return (
        case["historical_release_doi"] == archive["doi"]
        and case["historical_version"] == archive["metadata_version"] == observed("DOPI1_NATIVE")["version_label"]
        and case["historical_issued"] == archive["issued"] == dates["Issued"]
        and case["registry_available_field"] == dates["Available"] == "2019"
        and case["evidence_categories"] == ["direct_visit_observation", "inference_from_pollen_analysis"]
        and "Both direct observations and inferred observations via pollen analysis" in archive["description_anchors"]
        and not case["inferred_evidence_implies_effective_pollination"]
        and not case["historical_case_rebound_to_later_release"]
        and not case["binary_equivalence_between_publisher_supplement_and_archive_verified"]
    )


def article_matches(case, key):
    article = observed(key)
    online = [int(number) for number in case["article_published_online"].split("-")]
    return (
        case["article_doi"] == article["DOI"]
        and article["type"] == "journal-article"
        and article["published-online"]["date-parts"][0] == online
    )


def verify():
    bt = REVIEW["biotime"]
    dopi = REVIEW["dopi"]
    bt_archive = observed("BIOTIME_ARCHIVE")
    later = dopi["later_release"]
    wrong_edition = deepcopy(bt)
    wrong_edition["product_edition"] = "4.0"
    wrong_archive = deepcopy(dopi)
    wrong_archive["historical_release_doi"] = later["doi"]
    wrong_inference = deepcopy(dopi)
    wrong_inference["inferred_evidence_implies_effective_pollination"] = True
    wrong_cooccurrence = deepcopy(bt)
    wrong_cooccurrence["species_interaction_inferred_from_cooccurrence"] = True
    checks = {
        "fixed_sources_and_no_payload_http_methods": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and Counter(item["status"] for item in RECORDS.values()) == {200: 24, 403: 2}
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET" and item["status"] == 200)
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "biotime_product_label_native_archive_label_and_internal_revision_are_distinct": (
            biotime_identity(bt) and version_chain_matches(bt)
            and release_pair_matches(bt, "BIOTIME", bt["archive_doi"], observed("BIOTIME_CONCEPT"))
        ),
        "biotime_component_inventory_and_exact_head_matches": match_manifest(bt["manifest"], bt_archive),
        "biotime_article_citation_study_rights_and_independent_package_scope": (
            article_matches(bt, "BIOTIME_ARTICLE")
            and bt["article_doi"] in observed("BIOTIME_PROJECT")["anchors"]
            and not any(item["relatedIdentifier"] == bt["article_doi"] for item in observed("BIOTIME_DOI")["relatedIdentifiers"])
            and "you will find the licences for each study in the metadata table" in observed("BIOTIME_TERMS")["anchors"]
            and "License: MIT + file LICENSE" in observed("BIOTIME_CRAN")["anchors"]
            and f"DOI: {bt['software']['doi']}" in observed("BIOTIME_CRAN")["anchors"]
            and not bt["software"]["part_of_biotime_v4_manifest"] and not bt["underlying_reference_access_or_licences_cleared"]
        ),
        "dopi_historical_version_dates_archive_manifest_and_release_rights": (
            dopi_scope(dopi) and release_pair_matches(dopi, "DOPI1", dopi["historical_release_doi"], observed("DOPI_CONCEPT"))
            and match_manifest([dopi["historical_archive"]], observed("DOPI1_ARCHIVE"))
        ),
        "dopi_later_release_retains_distinct_inventory_and_exact_article_relation": (
            release_pair_matches(dopi, "DOPI2", later["doi"], observed("DOPI_CONCEPT"))
            and later["issued"] == observed("DOPI2_ARCHIVE")["issued"]
            and later["version"] == observed("DOPI2_NATIVE")["version_label"] == "2.0"
            and match_manifest(later["manifest"], observed("DOPI2_ARCHIVE"))
            and later["doi"] != dopi["historical_release_doi"]
            and article_matches(dopi, "DOPI_ARTICLE")
            and all(relation(observed(key), "IsMetadataFor", dopi["article_doi"]) for key in ("DOPI1_DOI", "DOPI2_DOI"))
            and dopi["formal_relation_type"] == "IsMetadataFor"
        ),
        "negative_cases_reject_edition_rebinding_and_scientific_overclaims": (
            not biotime_identity(wrong_edition) and not dopi_scope(wrong_archive)
            and not dopi_scope(wrong_inference) and not biotime_identity(wrong_cooccurrence)
        ),
        "no_full_text_payload_observation_or_gate_approval": (
            REVIEW["mapping_index"] == 90 and REVIEW["mapping_status"] == "same_local_conditions_candidate"
            and REVIEW["limits"]["g2"] == "open"
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["payload_downloads"] == 0
            and RECEIPTS["form_submissions"] == REVIEW["limits"]["form_submissions"] == 0
            and RECORDS["BIOTIME_PUBLISHER"]["status"] == RECORDS["DOPI_PUBLISHER"]["status"] == 403
            and not REVIEW["limits"]["actual_community_observations_or_interaction_edges_examined"]
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
