"""Verify fixed fossil/archive metadata and bounded PANGAEA attachment evidence offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, PANGAEA_HEAD_PREFIX, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return RECORDS[key]["observed"]


def relationship(record, predicate, doi):
    return any(link["relationType"] == predicate and link["relatedIdentifier"] == doi
               for link in record["doi_relationships"])


def source_scope(receipt):
    key = receipt["id"]
    if receipt["method"] == "HEAD":
        return not any(name.endswith("sha256") for name in receipt)
    if key.endswith("_LINKS"):
        return (receipt["metadata_prefix_bytes"] == PANGAEA_HEAD_PREFIX
                and re.fullmatch(r"[0-9a-f]{64}", receipt["metadata_prefix_sha256"]) is not None
                and "metadata_response_sha256" not in receipt)
    return re.fullmatch(r"[0-9a-f]{64}", receipt["metadata_response_sha256"]) is not None


def archive_members_match(case):
    archive = observed("NEO_ARCHIVE")
    files = {entry["name"]: entry for entry in archive["filename_manifest"]}
    members = case["component_files"]
    return (
        len(members) == len({item["name"] for item in members}) == len(files) == 4
        and all(item["size_bytes"] == files[item["name"]]["size_bytes"]
                and item["repository_md5"] == files[item["name"]]["repository_md5"]
                and re.fullmatch(r"md5:[0-9a-f]{32}", item["repository_md5"]) for item in members)
        and all(RECORDS[item["head"]]["url"] == files[item["name"]]["url"]
                and RECORDS[item["head"]]["status"] == 200 and RECORDS[item["head"]]["method"] == "HEAD"
                and int(RECORDS[item["head"]]["headers"]["Content-Length"]) == item["size_bytes"]
                for item in members if item["head"])
        and "README, Occurrences, and Age references sheets" in archive["author_anchors"]
        and not case["workbook_to_csv_value_equivalence_verified"] and not case["file_level_doi_verified"]
    )


def pangaea_member_matches(member, case):
    key = member["key"]
    registry = observed(key + "_DOI")
    links = observed(key + "_LINKS")
    head = RECORDS[key + "_HEAD"]
    date = next(item["date"] for item in registry["dates"] if item["dateType"] == "Collected")
    hints = {"COUNTS": "pollen counts", "PERCENTAGES": "pollen percentages", "DATING": "dating data"}
    return (
        registry["doi"] == member["doi"]
        and case["title_geological_coverage"] in registry["titles"][0]["title"]
        and registry["titles"][0]["title"].endswith(hints[key])
        and date == case["calendar_sample_collection_range"]
        and registry["publicationYear"] == case["registered_dataset_publication_year"]
        and registry["version"] is case["dataset_registry_numeric_version"] is None
        and registry["rightsList"][0]["rightsIdentifier"] == case["registry_license"] == "cc-by-4.0"
        and links["license_uri"] == "https://creativecommons.org/licenses/by/4.0/"
        and relationship(registry, "IsPartOf", case["collection_doi"])
        and relationship(registry, "References", case["article_doi"])
        and head["url"] == links["official_attachment_link"] and head["method"] == "HEAD" and head["status"] == 200
        and head["headers"]["Content-Type"].startswith(links["media_type"])
        and head["headers"]["Content-Disposition"] == f"attachment; filename={member['filename']}"
        and int(head["headers"]["Content-Length"]) == member["size_bytes"]
    )


def scientific_roles_distinct(case):
    return not any(case[flag] for flag in ("membership_proves_matching_sample_records",
                                          "relative_composition_recoverable_as_counts",
                                          "numeric_age_support_is_second_fossil_occurrence_data"))


def verify():
    neo, pangaea = REVIEW["neogene"], REVIEW["pangaea"]
    archive = observed("NEO_ARCHIVE")
    neo_doi = observed("NEO_RELEASE")
    collection = observed("PANGAEA_COLLECTION")
    article = observed("PANGAEA_ARTICLE")
    article_date = [int(number) for number in pangaea["article_published_online"].split("-")]
    falsely_equivalent = deepcopy(neo)
    falsely_equivalent["workbook_to_csv_value_equivalence_verified"] = True
    swapped_tab = deepcopy(pangaea["dataset_members"][0])
    swapped_tab["filename"] = pangaea["dataset_members"][1]["filename"]
    fake_age = deepcopy(pangaea)
    fake_age["numeric_age_support_is_second_fossil_occurrence_data"] = True
    fake_pair = deepcopy(pangaea)
    fake_pair["membership_proves_matching_sample_records"] = True
    checks = {
        "fixed_requests_headers_and_bounded_public_metadata": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and set(RECORDS) == set(SOURCES) and Counter(item["status"] for item in RECORDS.values()) == {200: 19}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint[:2] for key, endpoint in SOURCES.items())
            and all(source_scope(item) for item in RECORDS.values())
        ),
        "neogene_fixed_doi_and_release_version_licence": (
            neo["release_doi"] == archive["version_doi"] == neo_doi["doi"]
            and neo["version"] == archive["version"] == neo_doi["version"] == observed("NEO_NATIVE")["version_label"]
            and neo["issued"] == archive["issued"] == neo_doi["dates"][0]["date"]
            and neo["concept_doi"] == archive["concept_doi"]
            and relationship(neo_doi, "IsVersionOf", neo["concept_doi"])
            and relationship(observed("NEO_CONCEPT"), "HasVersion", neo["release_doi"])
            and [item["version_doi"] for item in observed("NEO_HISTORY")["releases"]] == [neo["release_doi"]]
            and neo["archive_license"] == archive["archive_license"] == neo_doi["rightsList"][0]["rightsIdentifier"]
            and not neo["downstream_or_underlying_source_rights_verified"]
        ),
        "neogene_occurrence_and_age_reference_filenames_are_distinct": (
            archive_members_match(neo) and "minimum and maximum age estimates (Ma)" in archive["author_anchors"]
            and neo["geological_age_is_published_as_estimate_interval"] and not neo["point_age_or_event_time_verified"]
            and not neo["archived_occurrence_is_current_paleobiology_database_version"]
        ),
        "pangaea_separate_licenses_date_scopes_and_official_attachment_headers": (
            len({member["doi"] for member in pangaea["dataset_members"]}) == len(pangaea["dataset_members"]) == 3
            and all(pangaea_member_matches(member, pangaea) for member in pangaea["dataset_members"])
            and not pangaea["physical_file_checksums_verified"] and not pangaea["licensed_underlying_sources_individually_verified"]
        ),
        "pangaea_collection_and_related_paper_doi_have_separate_roles": (
            pangaea["collection_doi"] == collection["doi"]
            and pangaea["collection_type_in_registry"] == collection["types"]["resourceTypeGeneral"] == "Collection"
            and relationship(collection, pangaea["collection_article_registered_relation"], pangaea["article_doi"])
            and pangaea["collection_article_registered_relation"] == "IsSupplementTo"
            and pangaea["article_doi"] == article["DOI"] and article["type"] == "journal-article"
            and article["published-online"]["date-parts"][0] == article_date and scientific_roles_distinct(pangaea)
        ),
        "negative_cases_reject_content_equivalence_tab_substitution_age_and_pairing_claims": (
            not archive_members_match(falsely_equivalent) and not pangaea_member_matches(swapped_tab, pangaea)
            and not scientific_roles_distinct(fake_age) and not scientific_roles_distinct(fake_pair)
        ),
        "no_payload_no_retained_site_rows_no_gate_approval": (
            REVIEW["mapping_index"] == 85 and REVIEW["selected_scientific_cases"] == 2
            and REVIEW["limits"]["g2"] == "open" and not REVIEW["limits"]["formal_admission"]
            and REVIEW["scientific_boundary"]["candidate_relation"] == "same_local_conditions_candidate"
            and not REVIEW["scientific_boundary"]["life_origin_inferred"] and not REVIEW["limits"]["mapping_state_changed"]
            and RECEIPTS["research_payload_requests"] == REVIEW["limits"]["research_payload_requests"] == 0
            and RECEIPTS["site_detail_rows_retained"] == REVIEW["limits"]["site_detail_rows_retained"] == 0
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
