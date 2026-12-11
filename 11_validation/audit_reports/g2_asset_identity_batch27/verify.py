"""Verify official archive identities and selected attachment HEADs offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {entry["id"]: entry for entry in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def registry_relationship(record, predicate, doi):
    return any(item["relationType"] == predicate and item["relatedIdentifier"] == doi
               for item in record["relatedIdentifiers"])


def file_manifest(record):
    return {item["name"]: item for item in record["files"]}


def head_matches_component(component):
    original = file_manifest(observed("V5_ARCHIVE"))[component["name"]]
    link = RECORDS[component["head_receipt"]]
    return (
        component["size_bytes"] == original["size_bytes"] == int(link["headers"]["Content-Length"])
        and component["archive_md5"] == original["archive_md5"]
        and re.fullmatch(r"md5:[0-9a-f]{32}", component["archive_md5"]) is not None
        and link["url"] == original["url"] and link["method"] == "HEAD" and link["status"] == 200
        and link["headers"]["Content-Disposition"] == f"attachment; filename={component['name']}"
        and not component["scientific_file_payload_inspected"] and component["archive_roles_basis_only"]
    )


def same_component_hashes_without_release_identity(archive):
    previous = archive["previous_release"]
    history = {record["doi"]: record for record in observed("HISTORY")["version_records"]}
    prior_manifest = file_manifest(history[previous["doi"]])
    current_manifest = file_manifest(history[archive["release_doi"]])
    changed = sorted(name for name in prior_manifest.keys() | current_manifest.keys()
                     if prior_manifest.get(name, {}).get("archive_md5") != current_manifest.get(name, {}).get("archive_md5"))
    return (
        set(archive["version_family_exact_dois"]) == set(history) and len(history) == 5
        and all(registry_relationship(observed("CONCEPT_DOI"), "HasVersion", doi) for doi in history)
        and not previous["matching_component_hashes_identify_v5_uniquely"]
        and previous["native_label"] == observed("V4_NATIVE")["version_label"] == "v4"
        and previous["issued"] == history[previous["doi"]]["issued"]
        and changed == previous["manifest_hash_changed_names"]
        and all(component["all_five_archive_records_same_metadata_hash_and_size"]
                and all(file_manifest(record)[component["name"]]["archive_md5"] == component["archive_md5"]
                        and file_manifest(record)[component["name"]]["size_bytes"] == component["size_bytes"]
                        for record in history.values()) for component in REVIEW["verified_component_locations"])
    )


def paper_scope_matches(archive):
    bindings = archive["publication_roles"]
    paper = observed("PAPER")
    preprint = observed("PREPRINT")["preprint_records"][0]
    online = [int(value) for value in bindings["article_published_online"].split("-")]
    return (
        paper["DOI"] == bindings["article_doi"] == preprint["published"]
        and paper["published-online"]["date-parts"][0] == online
        and paper["title"][0] == archive["title"] == preprint["title"]
        and paper["type"] == "journal-article"
        and preprint["doi"] == bindings["preprint_doi"] != archive["release_doi"]
        and preprint["version"] == bindings["preprint_version"] and preprint["date"] == bindings["preprint_posted"]
        and bindings["article_and_preprint_registered_relation"] == "has-preprint"
        and any(item["id"] == preprint["doi"] for item in paper["relation"]["has-preprint"])
        and not paper["archive_release_doi_stated_in_crossref_references"]
        and not bindings["exact_article_to_v5_relation_verified"]
        and bindings["article_headers_no_redirect_http"] == RECORDS["PAPER_NATIVE_HEAD"]["status"] == 303
    )


def morphology_roles_bounded(boundary):
    return (
        boundary["individually_addressable_components_verified"]
        and "the global support for alternative hypotheses" in observed("V5_ARCHIVE")["author_description_anchors"]
        and not any(boundary[field] for field in ("independent_component_dois_verified",
             "archive_input_matrix_alone_demonstrates_topology", "comparison_zip_members_and_topology_verified",
             "unique_tree_supported_by_repository_author_abstract", "third_party_matrix_rights_verified_separately",
             "asset_source_md5_computed_locally"))
    )


def verify():
    archive = REVIEW["archive"]
    publisher = observed("V5_ARCHIVE")
    doi = observed("V5_DOI")
    components = REVIEW["verified_component_locations"]
    wrong_header = deepcopy(components[0])
    wrong_header["head_receipt"] = components[1]["head_receipt"]
    wrong_version_inference = deepcopy(archive)
    wrong_version_inference["previous_release"]["matching_component_hashes_identify_v5_uniquely"] = True
    wrong_paper = deepcopy(archive)
    wrong_paper["publication_roles"]["exact_article_to_v5_relation_verified"] = True
    wrong_tree = deepcopy(REVIEW["scientific_boundary"])
    wrong_tree["archive_input_matrix_alone_demonstrates_topology"] = True
    checks = {
        "fixed_source_scope_and_actual_network_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(item["status"] for item in RECORDS.values()) == {200: 10, 303: 1}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint[:2] for key, endpoint in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"])
                    for item in RECORDS.values() if item["method"] == "GET")
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "fixed_v5_concept_doi_public_version_and_license": (
            archive["release_doi"] == publisher["doi"] == doi["doi"]
            and archive["concept_doi"] == publisher["concept_doi"]
            and archive["native_release_label"] == observed("V5_NATIVE")["version_label"] == "v5"
            and archive["issued"] == publisher["issued"] == doi["dates"][0]["date"]
            and archive["structured_version"] is publisher["version_field"] is doi["version"] is None
            and archive["archive_license"] == publisher["license"] == doi["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
            and registry_relationship(doi, "IsVersionOf", archive["concept_doi"])
            and archive["archived_files_count"] == len(publisher["files"]) == 26
        ),
        "two_separate_component_addresses_and_headers": (
            len({item["name"] for item in components}) == len({item["archive_md5"] for item in components}) == len(components) == 2
            and all(head_matches_component(item) for item in components)
        ),
        "component_hashes_do_not_select_a_unique_version": same_component_hashes_without_release_identity(archive),
        "paper_preprint_and_archive_relation_scope": paper_scope_matches(archive),
        "author_report_does_not_imply_unique_topology_or_component_content": morphology_roles_bounded(REVIEW["scientific_boundary"]),
        "negative_cases_reject_swapped_file_version_inference_unverified_article_pair_or_topology": (
            not head_matches_component(wrong_header) and not same_component_hashes_without_release_identity(wrong_version_inference)
            and not paper_scope_matches(wrong_paper) and not morphology_roles_bounded(wrong_tree)
        ),
        "no_scientific_payload_no_location_details_and_no_gate_approval": (
            REVIEW["mapping_index"] == 83 and REVIEW["audited_archive_count"] == 1
            and REVIEW["limits"]["g2"] == "open" and REVIEW["limits"]["mapping_status"] == "same_local_conditions_candidate"
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and RECEIPTS["site_coordinates_retained"] == REVIEW["limits"]["site_coordinates_retained"] == 0
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
            and not REVIEW["limits"]["formal_asset_admission"] and not REVIEW["limits"]["classification_rules_changed"]
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
