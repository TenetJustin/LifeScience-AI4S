"""Reconcile NIST and DataCite version evidence without any network access."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from collect import ANCHORS, BASELINE, GUID, METHOD_DOI, POLICY, PROJECT, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {row["id"]: row for row in RECEIPTS["sources"]}


def observed(source):
    return ROWS[source]["observed"]


def publisher_scope(older, newer):
    before = observed("NIST_V100")
    after = observed("NIST_V101")
    history = before["release_history"]
    registered = [observed(key) for key in ("DATACITE_PROJECT_DOI", "DATACITE_ARCHIVE_DOI")]
    for declared, metadata, entry, registration in zip((older, newer), (before, after), history, registered):
        if not (
            declared["ark"] == metadata["@id"] == entry["@id"]
            and declared["doi"] == metadata["doi"].split(":", 1)[1].casefold() == registration["doi"]
            and declared["version"] == metadata["version"] == entry["version"] == registration["version"]
            and declared["history_issued_as_recorded"] == entry["issued"]
            and declared["history_reason"] == entry["description"]
            and entry["location"] == ROWS[declared["source"]]["url"]
            and metadata["accessLevel"] == "public" and registration["contentUrl"] is None
            and not declared["listed_component_has_fixed_file"]
            and len(metadata["component_metadata"]) == 1 and metadata["component_metadata"][0]["downloadURL"] is None
        ):
            return False
    first = before["component_metadata"][0]
    last = after["component_metadata"][0]
    return (
        len(history) == 2 and history == after["release_history"]
        and [(older["version"], older["history_reason"]), (newer["version"], newer["history_reason"])]
        == [("1.0.0", "initial release"), ("1.0.1", "metadata update")]
        and older["component_role"] == "doi_backlink"
        and first["@type"] == ["nrd:Hidden", "dcat:Distribution"]
        and first["accessURL"] == "https://dx.doi.org/10.18434/T4M88Q"
        and newer["component_role"] == "project_access_page"
        and last["@type"] == ["nrdp:AccessPage", "dcat:Distribution"]
        and last["accessURL"] == PROJECT and last["format"] == {"description": "HTML"}
    )


def identifier_scope(case):
    current = observed("NIST_CANONICAL_ARK")
    guid = observed("NIST_GUID")
    aliases = [ROWS[key] for key in ("RESOLVE_PROJECT_HEAD", "RESOLVE_ARCHIVE_HEAD")]
    return (
        case["canonical_current_version"] == current["version"] == guid["version"] == "1.0.1"
        and guid["doi"] == current["doi"] == observed("NIST_V101")["doi"]
        and guid["@id"] == current["@id"] == "ark:/88434/mds002gn2f"
        and guid["release_history"] == current["release_history"] == observed("NIST_V101")["release_history"]
        and all(row["status"] == 302 and row["headers"]["Location"] == GUID for row in aliases)
        and all(observed(key)["url"] == GUID and observed(key)["relatedIdentifiers"] == []
                for key in ("DATACITE_PROJECT_DOI", "DATACITE_ARCHIVE_DOI"))
        and case["common_publisher_release_history_established"] and case["both_dois_resolve_to_shared_current_catalogue"]
        and not case["datacite_cross_doi_relation_recorded"] and not case["doi_or_scientific_content_equivalence_verified"]
        and case["website_content_update_as_displayed"] == "September 2024"
        and observed("NIST_PROJECT")["projects_own_doi_link"]
        and not case["website_update_is_new_ark_release"] and not case["scientific_component_file_version_verified"]
    )


def rights_scope(case):
    return (
        case["both_nist_records_point_to_general_license_policy"]
        and all(observed(key)["license"] == POLICY for key in ("NIST_V100", "NIST_V101"))
        and observed("DATACITE_PROJECT_DOI")["rightsList"] == [
            {"rights": "License Information for NIST data", "rightsUri": "http://nist.gov/open/license.cfm"}]
        and observed("DATACITE_ARCHIVE_DOI")["rightsList"] == []
        and case["datacite_project_rights_present"] and not case["datacite_archive_rights_present"]
        and case["nist_srd_and_non_srd_treated_separately"]
        and not case["explicit_srd173_component_licence_verified"]
        and not case["public_portal_confirms_redistribution_or_training_rights"]
    )


def paper_scope(case):
    paper = observed("METHOD_CROSSREF")
    return (
        case["doi"] == paper["DOI"] == METHOD_DOI and paper["type"] == "journal-article"
        and case["published"] == "2003-06-08" and paper["published"]["date-parts"] == [[2003, 6, 8]]
        and case["role"] == "separately_published_method_reference_cited_by_fluid_index"
        and observed("NIST_FLUID_INDEX")["bibliographically_links_method_article"]
        and paper["relation"] == {} and not case["article_is_data_release"]
        and not case["exact_paper_generated_archive_component_verified"]
    )


def rejects(rule, base, key, value):
    alternative = deepcopy(base)
    alternative[key] = value
    return not rule(alternative)


def verify():
    older, newer = REVIEW["publisher_branch"]
    identifiers, rights, paper, limits = (REVIEW[key] for key in ("identifier_scope", "rights", "paper", "limits"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_receipt_path']}"], cwd=ROOT, text=True)
    wrong_newer = deepcopy(newer)
    wrong_newer["listed_component_has_fixed_file"] = True
    return {
        "fixed_sources_no_redirects_no_payload": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and set(ROWS) == set(SOURCES) and not RECEIPTS["redirects_followed"] and not limits["redirects_followed"]
            and limits["scientific_file_requests"] == RECEIPTS["scientific_file_requests"] == 0
            and all((ROWS[key]["method"], ROWS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(row["url"] == row["effective_url"] for row in ROWS.values())
            and Counter(row["status"] for row in ROWS.values()) == {200: 10, 302: 2}
            and all(("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "official_public_page_anchors": all(
            set(observed(key)["anchors"]) == set(expected) and all(observed(key)["anchors"].values())
            for key, expected in ANCHORS.items()
        ),
        "fixed_history_both_dois_and_roles": publisher_scope(older, newer),
        "shared_catalogue_does_not_equate_scientific_content": identifier_scope(identifiers),
        "srd_rights_scope": rights_scope(rights),
        "separate_article_evidence": paper_scope(paper),
        "negative_examples_reject_flattened_version_file_rights_or_article": (
            not publisher_scope(older, wrong_newer)
            and rejects(identifier_scope, identifiers, "doi_or_scientific_content_equivalence_verified", True)
            and rejects(identifier_scope, identifiers, "website_update_is_new_ark_release", True)
            and rejects(rights_scope, rights, "public_portal_confirms_redistribution_or_training_rights", True)
            and rejects(paper_scope, paper, "article_is_data_release", True)
        ),
        "previous_scope_preserved_and_gates_open": (
            REVIEW["dreq"] == "DREQ-0530" and "metadata update" in prior and "doi_equivalence_proven" in prior
            and not any(limits[key] for key in ("formal_admission", "historical_mapping_changed",
                                                "methods_parameters_or_scientific_values_retained"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
