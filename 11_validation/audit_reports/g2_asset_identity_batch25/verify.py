"""Replay fixed archive and import receipts without contacting their publishers."""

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


def relation(record, predicate, target):
    return any(item["relationType"] == predicate and item["relatedIdentifier"] == target
               for item in record["relatedIdentifiers"])


def inventory_matches(wood):
    official = {item["name"]: item for item in observed("WOOD_ARCHIVE")["files"]}
    inventory = wood["inventory"]
    return (
        len(inventory) == len(official) == len({entry["name"] for entry in inventory}) == 8
        and all(entry["bytes"] == official[entry["name"]]["bytes"]
                and entry["repository_md5"] == official[entry["name"]]["repository_md5"]
                and re.fullmatch(r"md5:[0-9a-f]{32}", entry["repository_md5"]) for entry in inventory)
        and all(RECORDS[entry["header_receipt"]]["method"] == "HEAD"
                and RECORDS[entry["header_receipt"]]["status"] == 200
                and RECORDS[entry["header_receipt"]]["url"] == official[entry["name"]]["url"]
                and int(RECORDS[entry["header_receipt"]]["headers"]["Content-Length"]) == entry["bytes"]
                for entry in inventory if entry["header_receipt"])
        and not wood["file_checksums_recomputed_from_payload"]
        and not wood["component_has_independent_doi_verified"]
    )


def wood_article_boundary(wood):
    article = observed("WOOD_ARTICLE")
    v1 = observed("WOOD_PREDECESSOR")
    description = observed("WOOD_ARCHIVE")["author_anchors"]
    article_date = [int(part) for part in wood["article_online"].split("-")]
    return (
        wood["author_article_doi"].casefold() == article["DOI"].casefold()
        and f"https://doi.org/{wood['author_article_doi']}" in description
        and article["published-online"]["date-parts"][0] == article_date
        and wood["older_project_edition_doi"] == v1["doi"] in description
        and wood["older_project_current_registry_version_field"] == v1["version"]
        and wood["ancestor_record_license"] == v1["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and not wood["exact_article_analysis_uses_june_v22_verified"]
        and not wood["archive_license_transfers_to_predecessor_or_source_studies"]
    )


def wcvp_source_boundary(case):
    importer = observed("WCVP_IMPORT")
    current = RECORDS["WCVP_UPSTREAM_HEAD"]
    headers = current["headers"]
    return (
        case["historical_source_url"] == importer["downloadUri"] == current["url"]
        and case["importer_recorded_md5"] == importer["md5"].lower()
        and case["current_upstream_header_md5_hex"] == headers["provider_md5_hex"]
        and re.fullmatch(r"[0-9a-f]{32}", case["current_upstream_header_md5_hex"])
        and case["current_upstream_header_md5_hex"] != case["importer_recorded_md5"]
        and case["current_upstream_generation"] == headers["x-goog-generation"]
        and case["current_upstream_header_bytes"] == int(headers["Content-Length"])
        and case["current_upstream_head_status"] == current["status"] == 200 and current["method"] == "HEAD"
        and not case["import_specific_download_available_verified"]
        and not case["exact_import_source_payload_verified_via_current_url"]
    )


def wcvp_rights_scope(case):
    return (
        case["project_generic_license_label"] == observed("WCVP_PROJECT")["license"] == "cc by"
        and case["exact_version_doi_license_declared"] is None and observed("WCVP_VERSION_DOI")["rightsList"] == []
        and not case["exact_reuse_of_current_or_historical_copies_cleared"]
        and case["kew_author_version10_doi"] == observed("KEW_VERSION10")["doi"] != case["version_doi"]
        and case["kew_archive_version_label"] == observed("KEW_VERSION10")["version"] == "10"
    )


def verify():
    wood, wcvp = REVIEW["wood_density"], REVIEW["wcvp"]
    archive = observed("WOOD_ARCHIVE")
    wood_doi = observed("WOOD_VERSION_DOI")
    project = observed("WCVP_PROJECT")
    importer = observed("WCVP_IMPORT")
    wcvp_doi = observed("WCVP_VERSION_DOI")
    wrong_source_hash = deepcopy(wcvp)
    wrong_source_hash["importer_recorded_md5"] = wcvp["current_upstream_header_md5_hex"]
    wrong_rights = deepcopy(wcvp)
    wrong_rights["exact_version_doi_license_declared"] = "CC BY 4.0"
    wrong_paper = deepcopy(wood)
    wrong_paper["exact_article_analysis_uses_june_v22_verified"] = True
    wrong_bytes = deepcopy(wood)
    wrong_bytes["inventory"][0]["bytes"] += 1
    checks = {
        "fixed_official_source_inventory_and_actual_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(receipt["status"] for receipt in RECORDS.values()) == {200: 15, 307: 1}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint[:2] for key, endpoint in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET" and item["status"] == 200)
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "wood_same_title_family_fixed_v22_and_current_rights": (
            wood["release_version"] == observed("WOOD_NATIVE")["version_label"] == archive["version"] == wood_doi["version"]
            and wood["release_doi"] == archive["doi"] == wood_doi["doi"]
            and wood["issued"] == archive["issued"] == wood_doi["dates"][0]["date"]
            and relation(wood_doi, "IsVersionOf", wood["concept_doi"])
            and set(wood["archive_series_exact_dois"]) == {item["doi"] for item in observed("WOOD_HISTORY")["releases"]}
            and all(relation(observed("WOOD_CONCEPT_DOI"), "HasVersion", doi) for doi in wood["archive_series_exact_dois"])
            and wood["archive_license"] == archive["license"] == wood_doi["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
        ),
        "wood_component_roles_header_sizes_and_separate_article_doi": (
            inventory_matches(wood) and wood_article_boundary(wood)
            and "Wood density estimates are derived from hierarchical (random effects) models" in archive["author_anchors"]
            and "In addition, we also provide the underlying raw wood density database" in archive["author_anchors"]
            and not wood["species_reference_contains_only_direct_individual_measurements"]
        ),
        "wcvp_exact_import_and_registry_version_label": (
            wcvp["checklistbank_project_id"] == project["key"] == importer["datasetKey"] == 2000
            and wcvp["import_attempt"] == project["attempt"] == importer["attempt"] == 246
            and wcvp["import_status"] == importer["status"] == "finished"
            and wcvp["import_finished_as_reported"] == importer["finished"] == project["imported"]
            and wcvp["import_download_as_reported"] == importer["download"]
            and wcvp["distribution_format"] == importer["format"] == "dwca"
            and wcvp["version_doi"] == project["versionDoi"] == wcvp_doi["doi"]
            and wcvp["version_label"] == project["version"] == project["issued"] == wcvp_doi["version"]
            and wcvp["concept_doi"] == project["doi"] == observed("WCVP_CONCEPT_DOI")["doi"]
            and relation(wcvp_doi, "IsVersionOf", wcvp["concept_doi"])
            and project["type"] == "taxonomic" and not wcvp["direct_occurrence_observation_claim"]
        ),
        "wcvp_current_supplier_header_differs_from_historical_import_digest": wcvp_source_boundary(wcvp),
        "wcvp_generic_project_license_and_author_archive_keep_own_scope": wcvp_rights_scope(wcvp),
        "negative_cases_reject_digest_substitution_license_inference_article_rebinding_and_size_change": (
            not wcvp_source_boundary(wrong_source_hash) and not wcvp_rights_scope(wrong_rights)
            and not wood_article_boundary(wrong_paper) and not inventory_matches(wrong_bytes)
        ),
        "no_payload_no_formal_admission_or_gate_approval": (
            REVIEW["selected_case_count"] == 2 and REVIEW["mapping_index"] == 84
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and REVIEW["limits"]["g2"] == "open" and REVIEW["limits"]["mapping_candidate"] == "A_narrower_pending_inclusion_evidence"
            and not REVIEW["limits"]["historical_mapping_changed"] and not REVIEW["limits"]["formal_asset_admission"]
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
