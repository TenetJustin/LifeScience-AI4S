"""Validate the bibliographic join and reject promotion to a dataset release."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import CEUR, LIMIT, PAPER_TITLE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "26f466fca40191530dc3278aa56ec75e5f17c841"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT))


def observed(key):
    return RECEIPTS[key]["observed"]


def receipts_check():
    return (
        set(RECEIPTS) == set(SOURCES)
        and Counter(row["status"] for row in RECEIPTS.values()) == {200: 6, 403: 1, 404: 1}
        and all(
            (row["method"], row["url"]) == SOURCES[key]
            and row["redirect_followed"] is False
            and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
            and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
            and ("metadata_sha256" not in row or (
                re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"])
                and 0 < row["metadata_bytes"] <= LIMIT
            ))
            and "projection_error" not in row
            for key, row in RECEIPTS.items()
        )
    )


def publication_scope(publication):
    proceedings = observed("G50-CEUR")
    hal = observed("G50-HAL")
    record = hal["records"][0]
    pdf = RECEIPTS["G50-PAPER-HEAD"]
    return (
        publication["edition"] == "GeoLifeCLEF 2024"
        and publication["role"] == "organizer_conference_overview"
        and publication["ceur_volume"] == "3740"
        and proceedings["overview_links"] == [{"href": publication["ceur_component"], "title": PAPER_TITLE}]
        and (pdf["url"], pdf["method"], pdf["status"]) == (CEUR + publication["ceur_component"], "HEAD", 200)
        and pdf["content_type"] == "application/pdf" and pdf["listed_content_length"] == "16954853"
        and hal["hits"] == 1 and len(hal["records"]) == 1
        and record["title_s"] == [PAPER_TITLE] and record["docType_s"] == "COMM"
        and publication["hal_versioned_id"] == f"{record['halId_s']}v{record['version_i']}" == "hal-04720817v1"
        and record["uri_s"].endswith("/" + publication["hal_versioned_id"])
        and publication["published_date"] == record["publicationDate_s"] == "2024-09-09"
        and publication["hal_released_date"] == record["releasedDate_s"][:10] == "2024-10-04"
        and all(proceedings[key] for key in (
            "cc_by_4_link", "author_paper_copyright", "editors_collection_copyright",
        ))
        and record["licence_s"] == "https://creativecommons.org/licenses/by/4.0/"
        and publication["rights"] == "CC BY 4.0" and publication["rights_scope"] == "conference_paper"
        and not publication["mirror_file_equivalence_verified"] and not publication["licenses_competition_or_source_records"]
    )


def source_roles(case):
    source = observed("G50-ORGANIZER")
    return (
        all(source[key] for key in (
            "mentions_presence_only", "names_presence_only_source", "mentions_presence_absence", "names_environmental_inputs",
        ))
        and not source["contains_gbif_download_doi"]
        and case["competition"] == "prediction_model_evaluation_release"
        and case["presence_only_training"] == "derived_competition_training_from_multiple_gbif_sources"
        and case["presence_absence_surveys"] == "distinct_competition_training_and_evaluation_role"
        and case["environmental_components"] == "predictor_inputs"
        and case["download_citation_for_exact_constituent_records"] is None
        and case["standalone_occurrence_release"] is None
        and not any(case[key] for key in (
            "competition_dataset_terms_verified", "source_record_licences_verified", "prior_toolkit_mit_covers_data",
        ))
    )


def rejects(rule, originals, **mutations):
    for key, value in mutations.items():
        candidate = deepcopy(originals)
        candidate[key] = value
        if rule(candidate):
            return False
    return True


def verify():
    prior = at_baseline(REVIEW["prior_review"])["cases"][REVIEW["case_id"]]
    ledger = at_baseline("02_taxonomy/science_review/g2_batch1/adjudications.json")
    decision = next(item for item in ledger["cases"] if item["id"] == REVIEW["adjudication_id"])
    candidate = REVIEW["candidate_classification"]
    lookup = REVIEW["registry_check"]
    dc = observed("G50-DATACITE")
    gbif = observed("G50-GBIF-CATALOGUE")
    publication = REVIEW["organizer_publication"]
    roles = REVIEW["roles"]
    return {
        "exact_bounded_public_metadata_receipts": receipts_check(),
        "prior_candidate_and_open_independent_release_preserved": (
            REVIEW["baseline"] == BASELINE and decision["asset"] == REVIEW["case_id"]
            and decision["nodes"] == [candidate[key] for key in (
                "competition_a", "competition_e", "standalone_occurrence_a", "standalone_occurrence_e",
            )]
            and not candidate["historical_mapping_changed"]
            and prior["standalone_occurrence_release"] is None and prior["dataset_license"] is None
            and prior["competition_platform"].endswith("401")
        ),
        "publishing_scope_and_rights_resolved_for_exact_hal_v1": publication_scope(publication),
        "bibliographic_result_does_not_resolve_actual_gbif_release_or_rights": (
            source_roles(roles)
            and lookup["datacite_title_search_hits"] == dc["hits"] == len(dc["records"]) == 1
            and dc["records"][0]["doi"] == lookup["datacite_hit"]
            and dc["records"][0]["types"]["resourceTypeGeneral"] == "Preprint"
            and lookup["datacite_hit_role"] == "competition_participant_preprint"
            and gbif["hits"] == lookup["gbif_title_catalogue_hits"] == 0 and not gbif["records"]
            and lookup["gbif_terms_status"] == RECEIPTS["G50-GBIF-TERMS"]["status"] == 403
            and lookup["competition_api_head_status"] == RECEIPTS["G50-COMPETITION-API"]["status"] == 404
            and lookup["prior_competition_api_get_status"] == 401
            and not lookup["absence_from_other_catalogues_inferred"]
        ),
        "negative_examples_wrong_version_rights_and_asset_role": (
            rejects(publication_scope, publication, hal_versioned_id="hal-04720817v2",
                    rights_scope="competition_data", licenses_competition_or_source_records=True)
            and rejects(source_roles, roles, standalone_occurrence_release=lookup["datacite_hit"],
                        prior_toolkit_mit_covers_data=True, source_record_licences_verified=True)
        ),
        "no_payload_location_data_admission_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["open_requirements"]) == 3
            and re.search(r'"(?:longitude|latitude|coordinates|person_id)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
