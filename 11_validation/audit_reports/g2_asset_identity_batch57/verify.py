"""Verify publication, dataset and software identities without accessing payloads."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import CONCEPT, LIMIT, PAPER, RECORD, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def publication_scope(paper):
    plos = observed("C57-PLOS")
    registry = observed("C57-CROSSREF")
    pubmed = observed("C57-PUBMED")
    return (
        PAPER == paper["doi"] == registry["DOI"] == plos["docs"][0]["id"]
        and plos["numFound"] == 1 and registry["title"] == [plos["docs"][0]["title"]]
        and plos["docs"][0]["article_type"] == paper["publisher_type"] == "Research Article"
        and paper["publisher_date"] == plos["docs"][0]["publication_date"][:10] == "2020-06-26"
        and registry["published"]["date-parts"] == [[2020, 6, 26]]
        and pubmed["count"] == "1" and pubmed["idlist"] == [paper["pmid"]] == ["32589679"]
        and registry["license"][0]["content-version"] == "vor" and paper["licence_scope"] == "article_version_of_record"
        and paper["licence"] == "CC-BY-4.0" and registry["license"][0]["URL"].endswith("creativecommons.org/licenses/by/4.0/")
        and registry["registry_relation_labels"] == ["has-part"]
        and paper["registered_internal_components_by_prefix"] == registry["article_internal_doi_prefix_counts"] == {"g": 8, "s": 9, "t": 4}
        and registry["update-to"] is registry["updated-by"] is None
        and not paper["component_equated_to_data_release"] and not paper["registered_update_or_replacement_confirmed"]
    )


def data_scope(dataset):
    release = observed("C57-ZENODO-ITEM")
    history = observed("C57-ZENODO-VERSIONS")
    registry = observed("C57-DATA-DOI")
    concept = observed("C57-CONCEPT-DOI")
    match = observed("C57-DATA-TITLE")
    return (
        dataset["record_doi"] == registry["doi"] == release["doi"] == RECORD
        and dataset["concept_doi"] == concept["doi"] == release["conceptdoi"] == CONCEPT
        and registry["relatedIdentifiers"] == [{"relationType": "IsVersionOf", "relatedIdentifier": CONCEPT, "relatedIdentifierType": "DOI"}]
        and concept["relatedIdentifiers"] == [{"relationType": "HasVersion", "relatedIdentifier": RECORD, "relatedIdentifierType": "DOI"}]
        and dataset["issued"] == release["publication_date"] == "2020-06-11"
        and registry["dates"] == [{"date": dataset["issued"], "dateType": "Issued"}]
        and dataset["type"] == release["resource_type"]["title"] == registry["types"]["resourceTypeGeneral"] == "Dataset"
        and dataset["licence"].lower() == release["license"]["id"] == "cc-by-4.0"
        and dataset["licence_scope"] == "zenodo_dataset_record"
        and dataset["catalogued_attachments"] == release["attachment_count"] == 24
        and history["versions"] == [release] and dataset["record_revision"] == release["revision"] == 2
        and dataset["registered_version"] is release["version"] is registry["version"] is None
        and match["hits"] == len(match["records"]) == 2 and {row["doi"] for row in match["records"]} == {RECORD, CONCEPT}
        and dataset["historical_label"] == "v2" and dataset["historical_v2_binding"] is None
        and not dataset["global_absence_of_v2_inferred"] and not dataset["archive_contents_verified"]
        and dataset["formal_primary_a"] is dataset["formal_primary_e"] is None
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key] and not row["redirect_followed"]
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
    prior = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_asset_review']}"], cwd=ROOT))
    paper = REVIEW["paper"]
    data = REVIEW["dataset"]
    tool = REVIEW["related_software"]
    return {
        "exact_public_catalogue_requests_and_kcl_access_limit": (
            set(RECEIPTS) == set(SOURCES) and Counter(row["status"] for row in RECEIPTS.values()) == {200: 11, 403: 1}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
            and RECEIPTS["C57-KCL-HEAD"]["status"] == 403
            and observed("C57-EXACT-PREPRINT") == {"returned_count": 5, "exact_title_matches": []}
        ),
        "paper_vor_date_licence_and_component_namespaces": publication_scope(paper),
        "data_record_confirmed_with_historical_v2_still_unbound": data_scope(data),
        "prior_independent_software_release_and_project_licence_preserved": (
            REVIEW["baseline"] == BASELINE and REVIEW["case_id"] == prior["case_id"] == "P03-24"
            and prior["original_scientific_asset"]["record_doi"] == data["record_doi"]
            and not prior["original_scientific_asset"]["historical_label_binding_confirmed"]
            and len(prior["derived_software"]["releases"]) == 2 == len({row["doi"] for row in prior["derived_software"]["releases"]})
            and tool["registered_derived_software_in_prior_evidence"]
            and tool["project"] == observed("C57-HEART-PROJECT")["repository"]
            and tool["project_metadata_licence"] == observed("C57-HEART-PROJECT")["licence"] == "MIT"
            and tool["queried_github_release_count"] == observed("C57-HEART-RELEASES")["returned_release_count"] == 0
            and not tool["software_versions_apply_to_scientific_dataset"] and not tool["software_project_licence_applies_to_cohort"]
        ),
        "rejects_article_components_and_repository_revision_as_dataset_version": (
            rejects(publication_scope, paper, component_equated_to_data_release=True, licence_scope="zenodo_dataset_record")
            and rejects(data_scope, data, registered_version="v2", historical_v2_binding=RECORD, archive_contents_verified=True)
        ),
        "no_payload_methods_positions_admission_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["remaining"]) == 2
            and re.search(r'"(?:latitude|longitude|coordinates|methods|description|abstract|files|assets)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
