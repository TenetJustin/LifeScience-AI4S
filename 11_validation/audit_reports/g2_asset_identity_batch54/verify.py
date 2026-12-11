"""Verify fixed v1 identity, file metadata and separate article rights."""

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
BASELINE = "db7de5532c463cc47d5a8c5e5722845a694636cd"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def version_scope(record):
    registry = observed("D54-REGISTRY-DATA")
    dataset = observed("D54-DRYAD-DATA")
    release = observed("D54-DRYAD-VERSION")
    return (
        record["doi"] == registry["doi"] == DATA and dataset["identifier"] == "doi:" + DATA
        and record["version_number"] == dataset["versionNumber"] == release["versionNumber"] == int(registry["version"]) == 1
        and VERSION_PATH.endswith("/" + str(record["version_catalogue_id"]))
        and dataset["record_links"]["stash:version"] == release["record_links"]["self"] == VERSION_PATH
        and release["record_links"]["stash:files"] == VERSION_PATH + "/files"
        and record["publication_date"] == dataset["publicationDate"] == release["publicationDate"] == "2016-04-26"
        and {row["dateType"] for row in registry["dates"] if row["date"].startswith(record["publication_date"])}
        == {"Submitted", "Issued", "Available"}
        and record["catalogue_last_modification_date"] == release["lastModificationDate"] == "2020-06-30"
        and record["version_status_literal"] == release["versionStatus"] == "submitted"
        and record["registry_rights"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and dataset["license"] == "https://spdx.org/licenses/CC0-1.0.html"
        and registry["sizes"] == [f"{record['registry_listed_size_bytes']} bytes"] == ["43905 bytes"]
        and record["dryad_listed_total_bytes"] == dataset["storageSize"] == 22856
        and not record["size_discrepancy_resolved"]
    )


def files_scope(record):
    inventory = observed("D54-DRYAD-LIST")
    file = observed("D54-DRYAD-FILE")
    return (
        record["public_inventory_total_files"] == inventory["total"] == len(inventory["records"]) == 1
        and inventory["records"][0] == file
        and FILE_PATH.endswith("/" + str(record["catalogue_id"]))
        and file["record_links"] == {"self": FILE_PATH, "stash:dataset": DATA_PATH, "stash:version": VERSION_PATH}
        and record["catalogue_filename"] == file["path"] == "data-files.zip"
        and record["catalogue_size_bytes"] == file["size"] == 22856 and file["mimeType"] == "application/zip"
        and record["catalogue_digest_scheme"] == file["digestType"] == "md5"
        and record["catalogue_digest"] == file["digest"] and re.fullmatch(r"[0-9a-f]{32}", file["digest"])
        and not record["digest_recomputed"] and not record["archive_contents_verified"]
    )


def component_scope(record):
    registry = observed("D54-REGISTRY-COMPONENT")
    old_resolver = RECEIPTS["D54-COMPONENT-DOI"]
    secure_probe = RECEIPTS["D54-COMPONENT-HTTPS"]
    return (
        record["doi"] == registry["doi"] == COMPONENT != DATA
        and registry["types"]["resourceType"] == record["registry_type"] == "DataFile"
        and registry["types"]["resourceTypeGeneral"] == record["registry_general_type"] == "Other"
        and record["registry_version"] is registry["version"] is None
        and registry["relatedIdentifiers"] == [{"relationType": "IsPartOf", "relatedIdentifier": DATA, "relatedIdentifierType": "DOI"}]
        and record["part_of"] == DATA
        and record["registry_rights"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and registry["sizes"] == [f"{record['registry_size_bytes']} bytes"] == ["22856 bytes"]
        and old_resolver["location"] == registry["url"] == "http://datadryad.org/resource/doi:" + COMPONENT
        and old_resolver["status"] == 302 and secure_probe["status"] == 301
        and secure_probe["location"] == DRYAD + "/dataset/doi:" + DATA
        and not record["direct_file_id_link_proven"]
    )


def article_scope(record):
    article = observed("D54-ARTICLE")
    release = observed("D54-DRYAD-VERSION")
    return (
        record["doi"] == article["DOI"] == ARTICLE and article["type"] == "journal-article"
        and release["relatedWorks"] == [{
            "relationship": record["role_in_dryad"], "identifierType": "DOI", "identifier": "https://doi.org/" + ARTICLE,
        }]
        and record["role_in_dryad"] == "primary_article"
        and article["published-online"]["date-parts"] == [[2016, 6, 3]]
        and article["published-print"]["date-parts"] == [[2017, 5]]
        and record["online_publication_date"] == "2016-06-03" and record["print_issue_month"] == "2017-05"
        and article["license"][0]["content-version"] == record["crossref_rights_scope"] == "vor"
        and article["license"][0]["URL"] == record["crossref_rights_pointer"]
        and article["resource"]["primary"]["URL"] == RECEIPTS["D54-WILEY"]["url"]
        and RECEIPTS["D54-WILEY"]["status"] == record["publisher_head_status"] == 403
        and not record["inherits_dataset_cc0"] and not record["article_reuse_terms_verified"]
    )


def rejects(rule, record, **mutations):
    for key, value in mutations.items():
        candidate = deepcopy(record)
        candidate[key] = value
        if rule(candidate):
            return False
    return True


def exact_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key] and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def verify():
    previous = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    case = next(item for item in previous["scientific_scope_assessments"] if item["id"] == REVIEW["case_id"])
    candidate = REVIEW["classification"]
    version, file, component, article = (REVIEW[key] for key in ("dataset", "version_file", "component", "article"))
    return {
        "precise_bounded_metadata_and_unfollowed_headers": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 7, 302: 1, 301: 1, 403: 1}
            and all(exact_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "dataset_version_catalogue_sizes_and_declared_file_digest": version_scope(version) and files_scope(file),
        "component_registration_no_direct_file_equivalence": component_scope(component),
        "article_identity_separate_terms_and_dates": article_scope(article),
        "no_promotion_of_file_digest_component_and_article_rights": (
            rejects(version_scope, version, version_number=2, size_discrepancy_resolved=True)
            and rejects(files_scope, file, digest_recomputed=True, archive_contents_verified=True)
            and rejects(component_scope, component, direct_file_id_link_proven=True, registry_version=1)
            and rejects(article_scope, article, inherits_dataset_cc0=True, article_reuse_terms_verified=True)
        ),
        "unchanged_classification_no_payload_locations_or_gate_change": (
            REVIEW["baseline"] == BASELINE and case["canonical_doi"] == DATA
            and case["related_component_doi"] == COMPONENT and case["article_doi"] == ARTICLE
            and candidate["a"] == case["possible_a_route"] and candidate["e"] == case["supported_candidate"]
            and candidate["role"] == case["scope_role"]
            and not candidate["historical_mapping_changed"] and not candidate["infers_direct_interactions_or_causation"]
            and all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and re.search(r'"(?:description|abstract|latitude|longitude|coordinates|scientificMethods)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
