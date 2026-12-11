"""Verify fixed v1 archive, component identity limits and separate article terms."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import ARTICLE, COMPONENT, DATA, DATA_PATH, DRYAD, FILE_PATH, LIMIT, SOURCES, VERSION_PATH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(field):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW[field]}"], cwd=ROOT))


def observed(key):
    return RECEIPTS[key]["observed"]


def parent_scope(record):
    registry = observed("D63-PARENT-REGISTRY")
    dataset = observed("D63-PARENT-DDS")
    version = observed("D63-FROZEN-VERSION")
    return (
        record["doi"] == registry["doi"] == DATA and dataset["identifier"] == "doi:" + DATA
        and record["release_version"] == version["versionNumber"] == dataset["versionNumber"] == int(registry["version"]) == 1
        and VERSION_PATH.endswith("/" + str(record["version_catalogue_id"]))
        and dataset["record_links"]["stash:version"] == version["record_links"]["self"] == VERSION_PATH
        and version["record_links"]["stash:files"] == VERSION_PATH + "/files"
        and record["issued"] == version["publicationDate"] == dataset["publicationDate"] == "2016-09-27"
        and record["last_catalogue_modification"] == version["lastModificationDate"] == "2020-06-24"
        and record["formal_licence"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and dataset["license"] == "https://spdx.org/licenses/CC0-1.0.html"
        and registry["sizes"] == [f"{record['registrar_listed_size_bytes']} bytes"] == ["78829 bytes"]
        and record["dryad_current_listed_size_bytes"] == dataset["storageSize"] == 56584
        and not record["difference_in_size_explained"]
    )


def component_scope(record):
    registry = observed("D63-COMPONENT-REGISTRY")
    resolver = RECEIPTS["D63-COMPONENT-DOI"]
    redirect = RECEIPTS["D63-LEGACY-HTTPS"]
    return (
        record["doi"] == registry["doi"] == COMPONENT and record["parent_doi"] == DATA
        and record["resource_type"] == registry["types"]["resourceType"] == "DataFile"
        and record["resource_type_general"] == registry["types"]["resourceTypeGeneral"] == "Other"
        and record["independent_version"] is registry["version"] is None
        and registry["relatedIdentifiers"] == [{"relatedIdentifier": DATA, "relatedIdentifierType": "DOI", "relationType": "IsPartOf"}]
        and record["relation_type"] == "IsPartOf"
        and record["formal_licence"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and registry["sizes"] == [f"{record['registry_listed_bytes']} bytes"] == ["56584 bytes"]
        and record["legacy_doi_head_status"] == resolver["status"] == 302
        and resolver["location"] == registry["url"] == "http://datadryad.org/resource/doi:" + COMPONENT
        and record["legacy_https_head_status"] == redirect["status"] == 301
        and redirect["location"] == RECEIPTS["D63-PARENT-DOI"]["location"] == DRYAD + "/dataset/doi:" + DATA
        and record["native_dataset_lookup_status"] == RECEIPTS["D63-COMPONENT-AS-DATASET"]["status"] == 404
        and record["precise_component_doi_to_file_id_binding"] is None
    )


def file_scope(record):
    inventory = observed("D63-VERSION-FILE-INDEX")
    single = observed("D63-FILE-META")
    return (
        inventory["records"] == [single] and record["listed_members_in_parent_version"] == inventory["total"] == 1
        and FILE_PATH.endswith("/" + str(record["dryad_file_id"]))
        and single["record_links"] == {"self": FILE_PATH, "stash:dataset": DATA_PATH, "stash:version": VERSION_PATH}
        and single["mimeType"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        and record["listed_bytes"] == single["size"] == 56584
        and record["declared_digest_type"] == single["digestType"] == "md5"
        and record["declared_digest"] == single["digest"] and re.fullmatch(r"[0-9a-f]{32}", single["digest"])
        and not any(record[key] for key in ("current_bytes_downloaded", "digest_recomputed", "file_specific_rights_verified"))
    )


def article_scope(record):
    registry = observed("D63-ARTICLE-CROSSREF")
    return (
        record["doi"] == registry["DOI"] == ARTICLE and registry["type"] == "journal-article"
        and record["relationship_from_dryad"] == "primary_article"
        and observed("D63-FROZEN-VERSION")["relatedWorks"] == [{
            "relationship": "primary_article", "identifierType": "DOI", "identifier": "https://doi.org/" + ARTICLE,
        }]
        and registry["published-online"]["date-parts"] == [[2017, 2, 23]] and record["published_online"] == "2017-02-23"
        and record["crossref_version_scope"] == registry["license"][0]["content-version"] == "vor"
        and record["crossref_terms_pointer"] == registry["license"][0]["URL"]
        and record["direct_publisher_head_status"] == RECEIPTS["D63-WILEY"]["status"] == 403
        and registry["resource"]["primary"]["URL"] == RECEIPTS["D63-WILEY"]["url"]
        and not record["uses_dataset_cc0_for_article"] and all(observed("D63-CC0-DEED").values())
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key][:2] and not row["redirect_followed"]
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
    prior = at_baseline("prior_review")
    prior_manifest = at_baseline("prior_receipts")["publisher_manifest_claim"]
    parent, component, file, article = (REVIEW[key] for key in ("parent", "component", "file_metadata", "article"))
    return {
        "fixed_public_catalogue_requests_and_redirect_boundaries": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 8, 302: 2, 301: 1, 404: 1, 403: 1}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "component_parent_roles_and_undeclared_direct_file_binding": parent_scope(parent) and component_scope(component),
        "one_catalogued_file_and_publisher_reported_digest_only": (
            file_scope(file) and prior_manifest["declared_bytes"] == file["listed_bytes"]
            and prior_manifest["declared_digest"] == file["declared_digest"]
        ),
        "separate_article_terms_and_metadata_licence": article_scope(article),
        "rejects_file_component_equivalence_and_licence_transfer": (
            rejects(parent_scope, parent, release_version=2, difference_in_size_explained=True)
            and rejects(component_scope, component, precise_component_doi_to_file_id_binding=51074, independent_version=1)
            and rejects(file_scope, file, digest_recomputed=True, file_specific_rights_verified=True)
            and rejects(article_scope, article, uses_dataset_cc0_for_article=True)
        ),
        "previous_dreq_preserved_no_data_locations_or_gate_change": (
            REVIEW["baseline"] == BASELINE and REVIEW["demand_id"] == prior["dreq_id"] == "DREQ-0234"
            and prior["release"]["dataset_doi"] == DATA and prior["release"]["file_component_doi"] == COMPONENT
            and all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and re.search(r'"(?:path|description|abstract|latitude|longitude|coordinates|methods)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
