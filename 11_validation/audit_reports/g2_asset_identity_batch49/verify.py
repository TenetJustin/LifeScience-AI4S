"""Replay the case and reject false version and rights inferences without networking."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import ARTICLE_DOI, LIMIT, QUERIES, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "fc99630987634cde8421dadf2c292d9a768bb81d"
REVIEW = json.loads((HERE / "review.json").read_text())
ROWS = json.loads((HERE / "source_receipts.json").read_text())


def observed(key):
    return ROWS[key]["metadata"]


def article_scope(article):
    publication = observed("T49-CROSSREF")
    return (
        article["doi"] == ARTICLE_DOI == publication["DOI"]
        and observed(article["maintainer_link_evidence"])["article_doi_link"].endswith(ARTICLE_DOI)
        and article["registration_evidence"] == "T49-CROSSREF"
        and article["doi_role"] == publication["type"] == "journal-article"
        and publication["published-online"]["date-parts"] == [[2019, 12, 31]]
        and article["online_date"] == "2019-12-31"
        and publication["journal-issue"]["published-print"]["date-parts"] == [[2020, 1]]
        and article["issue_month"] == "2020-01"
        and (publication["volume"], publication["issue"], publication["page"]) == ("26", "1", "119-188")
        and article["rights"] == "CC BY 4.0"
        and article["rights_scope"] == "article_version_of_record"
        and any(entry["content-version"] == "vor"
                and entry["URL"].endswith("creativecommons.org/licenses/by/4.0/")
                for entry in publication["license"])
        and not article["transfer_article_rights_to_dataset"]
    )


def release_scope(release):
    return (
        release["announced_version"] == "7"
        and release["announcement_date"] == observed(release["maintainer_evidence"])["announcement_heading_date"]
        and release["dataset_doi"] is None
        and release["export_release_id"] is None
        and release["export_file_manifest"] is None
        and not release["export_record_scope_verified"]
    )


def rights_scope(rights):
    return (
        rights["request_role"] == "exploration_and_request_workflow"
        and rights["file_archive_role"] == "complementary_catalogue_not_identified_as_export"
        and observed("T49-REQUEST")["mentions_request"]
        and observed("T49-ARCHIVE")["mentions_file_archive"]
        and ROWS[rights["policy_evidence"]]["status"] == 200
        and ROWS[rights["policy_evidence"]]["method"] == "HEAD"
        and rights["policy_terms_carried_from_batch10"]
        and rights["public_record_default"] == "CC BY 4.0"
        and rights["restricted_or_embargoed_record_rule"] == "custodian_conditions_apply"
        and not rights["applies_open_default_to_all_records"]
        and all(rights[key] is None for key in (
            "selected_record_level_rights", "export_training_permission", "export_redistribution_permission",
        ))
    )


def receipt_valid(key, row):
    method, url = SOURCES[key]
    return (
        (row["method"], row["url"]) == (method, url)
        and not row["followed_redirect"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (method == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            bool(re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]))
            and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, record, **mutations):
    for key, value in mutations.items():
        candidate = deepcopy(record)
        candidate[key] = value
        if rule(candidate):
            return False
    return True


def at_baseline(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT))


def verify():
    prior = at_baseline(REVIEW["prior_review"])["cases"][REVIEW["case_id"]]
    case = next(
        entry for entry in at_baseline("02_taxonomy/m1/stress_review.json")["cases"]
        if entry["case_id"] == REVIEW["case_id"]
    )
    registry = REVIEW["registry_checks"]
    exact_title = observed("T49-TITLE")
    article = REVIEW["article"]
    release = REVIEW["release"]
    rights = REVIEW["asset_and_rights"]
    return {
        "bounded_exact_public_receipts_and_explicit_unsuccessful_lookups": (
            set(ROWS) == set(SOURCES) and Counter(row["status"] for row in ROWS.values()) == {200: 8, 404: 3}
            and all(receipt_valid(key, row) for key, row in ROWS.items())
            and all(ROWS[key]["status"] == 404 for key in registry["unverified_identifier_probes"])
        ),
        "prior_case_and_candidates_preserved": (
            REVIEW["baseline"] == BASELINE
            and REVIEW["asset"] == prior["asset"] == case["phase03"]["asset"]
            and release["announcement_date"] == prior["release_date"]
            and prior["specific_v7_dataset_doi"] is None
            and prior["specific_v7_download_record"] is None
            and (REVIEW["candidate_classification"]["a"], REVIEW["candidate_classification"]["e"])
            == (case["m1"]["primary_a"], case["m1"]["primary_e"])
            and not REVIEW["candidate_classification"]["historical_mapping_changed"]
        ),
        "separate_version_and_formal_article_license": release_scope(release) and article_scope(article),
        "scoped_datacite_filters_and_registry_types": (
            all(observed(key)["query"] == clause for key, clause in QUERIES.items())
            and len(exact_title["rows"]) == exact_title["meta"]["total"] == registry["title_match_count"] == 5
            and {row["types"]["resourceTypeGeneral"] for row in exact_title["rows"]}
            == {"JournalArticle", "Text", "Other"}
            and observed("T49-DATASET")["meta"]["total"] == registry["dataset_type_match_count"] == 0
            and observed("T49-V7")["meta"]["total"] == registry["version_7_title_match_count"] == 0
            and not registry["absence_from_all_registries_inferred"]
        ),
        "export_and_rights_remain_pending": rights_scope(rights),
        "rejects_article_doi_as_export_and_license_as_universal": (
            rejects(release_scope, release, dataset_doi=ARTICLE_DOI, export_record_scope_verified=True)
            and rejects(article_scope, article, rights_scope="all_v7_records", transfer_article_rights_to_dataset=True)
            and rejects(rights_scope, rights, applies_open_default_to_all_records=True, export_training_permission=True)
        ),
        "no_scientific_payload_sensitive_fields_admission_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["open_requirements"]) == 2
            and re.search(r'"(?:coordinate|latitude|longitude|trait_value)s?"\s*:', json.dumps(ROWS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
