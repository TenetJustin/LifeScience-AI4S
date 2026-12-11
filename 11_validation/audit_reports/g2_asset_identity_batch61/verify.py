"""Replay edition identity and the separate permissions without retrieving files."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import CONCEPT, DOI, ID, ISSN, KYOTO_HANDLE, KYOTO_ITEM, LIMIT, NOTICE, PAPER, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "99b40298684e2d1bf35ca74f30259591c37f5e72"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def dataset_scope(record):
    zenodo = observed("Z61-ZENODO-RECORD")
    registry = observed("Z61-DATACITE-RECORD")
    parent = observed("Z61-DATACITE-CONCEPT")
    oai = observed("Z61-OAI")
    dates = {row["type"]: row["value"] for row in oai["dates"]}
    return (
        record["record_doi"] == registry["doi"] == zenodo["doi"] == DOI and zenodo["id"] == ID
        and record["concept_doi"] == parent["doi"] == zenodo["conceptdoi"] == CONCEPT
        and {row["relationType"]: row["relatedIdentifier"] for row in registry["relatedIdentifiers"]}
        == {"IsVersionOf": CONCEPT, "IsPartOf": ISSN}
        and {row["relationType"]: row["relatedIdentifier"] for row in parent["relatedIdentifiers"]}["HasVersion"] == DOI
        and zenodo["status"] == "published" and record["publisher_access_status"] == zenodo["access_right"] == "open"
        and record["issued_year"] == registry["publicationYear"] == int(zenodo["publication_date"]) == int(dates["Issued"]) == 2025
        and record["exact_issue_date"] is None and dates["Issued"] == "2025"
        and record["accepted_date"] == dates["Accepted"] == "2025-01-17"
        and record["oai_metadata_date"] == oai["datestamp"] == "2025-02-18T11:39:25Z"
        and record["doi_registered_at"] == registry["registered"] == "2025-02-18T11:39:26.000Z"
        and record["record_version"] is registry["version"] is zenodo["version"] is None
        and record["record_revision"] == zenodo["revision"] == 4
        and record["catalogue_index"] == zenodo["versions_relation"][0]["index"] == 0
        and observed("Z61-ZENODO-VERSIONS")["records"] == [zenodo] and record["number_of_records_in_version_catalogue"] == 1
        and record["formal_licence"].lower() == zenodo["license"]["id"] == "cc-by-sa-4.0"
        and all(row["rightsList"][0]["rightsIdentifier"] == "cc-by-sa-4.0" for row in (registry, parent))
        and oai["rights"][0]["identifier"] == "cc-by-sa-4.0"
        and all(row["rights_notice"] == NOTICE for row in (zenodo, registry, parent, oai))
        and record["publisher_abstract_notice"] == NOTICE and not record["notice_explicitly_says_exclusively_noncommercial"]
        and record["publisher_clarification_for_commercial_reuse"] is None
        and not record["commercial_training_or_unconditional_redistribution_confirmed"]
        and record["project_usage"] == "public_metadata_provenance_only"
        and all(observed("Z61-CC-DEED").values()) and all(observed("Z61-CC-CODE").values())
        and all(observed("Z61-ZENODO-TERMS").values())
    )


def paper_scope(record):
    item = observed("Z61-KYOTO-ITEM")
    search = observed("Z61-KYOTO-API")
    meta = item["selected_fields"]
    registry = observed("Z61-PAPER-CROSSREF")
    licences = {row["content-version"]: row["URL"] for row in registry["license"]}
    return (
        search["hits"] == 1 and search["matched_exact_item"] == [item]
        and item["uuid"] == KYOTO_ITEM and record["institutional_handle"] == item["handle"] == KYOTO_HANDLE
        and meta["dc.type"] == [record["institutional_resource_type"]] == ["data paper"]
        and meta["dc.relation.doi"] == [record["doi"]] == [registry["DOI"]] == [PAPER]
        and meta["dc.relation.url"] == [record["institutional_dataset_relation"]] == ["https://doi.org/" + DOI]
        and record["online_publication_date"] == "2025-03-10" and registry["published-online"]["date-parts"] == [[2025, 3, 10]]
        and meta["dc.date.issued"] == [record["printed_issue_month"]] == ["2025-03"]
        and meta["dc.date.available"] == [record["institutional_availability"]] == ["2025-04-02T04:31:37Z"]
        and meta["dc.rights.uri"] == [licences["vor"]] == ["http://creativecommons.org/licenses/by-nc/4.0/"]
        and record["vor_licence"] == "CC-BY-NC-4.0" and record["tdm_licence_pointer"] == licences["tdm"]
        and RECEIPTS["Z61-PAPER-DOI"]["location"] == registry["resource"]["primary"]["URL"] == RECEIPTS["Z61-PAPER-WILEY"]["url"]
        and record["wiley_head_status"] == RECEIPTS["Z61-PAPER-WILEY"]["status"] == 403
        and not record["article_licence_transferred_to_dataset"]
    )


def receipt_valid(key, row):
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
    prior = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    data, paper = REVIEW["dataset"], REVIEW["paper"]
    return {
        "bounded_public_sources_and_actual_response_statuses": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 14, 302: 2, 301: 1, 403: 1}
            and all(receipt_valid(key, row) for key, row in RECEIPTS.items())
        ),
        "exact_dataset_edition_and_unresolved_effect_of_noncommercial_wording": dataset_scope(data),
        "institutional_paper_dataset_relation_and_distinct_paper_licence": paper_scope(paper),
        "prior_dreq_scope_and_journal_collection_identity_preserved": (
            REVIEW["baseline"] == BASELINE and REVIEW["demand_id"] == prior["dreq_id"] == "DREQ-0190"
            and prior["independent_reproductive_case"]["fixed_doi"] == DOI
            and prior["independent_reproductive_case"]["version_label"] is None
            and observed("Z61-ZENODO-RECORD")["journal_title"] == observed("Z61-JOURNAL")["title"] == "Ecology"
            and {"type": "electronic", "value": ISSN} in observed("Z61-JOURNAL")["issn-type"]
        ),
        "rejects_revision_as_version_dates_as_release_and_licence_transfer": (
            rejects(dataset_scope, data, exact_issue_date="2025-02-18", record_version="4",
                    notice_explicitly_says_exclusively_noncommercial=True,
                    commercial_training_or_unconditional_redistribution_confirmed=True)
            and rejects(paper_scope, paper, article_licence_transferred_to_dataset=True, vor_licence="CC-BY-SA-4.0")
        ),
        "no_payload_locations_remote_modification_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates|descriptions|methods|files)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
