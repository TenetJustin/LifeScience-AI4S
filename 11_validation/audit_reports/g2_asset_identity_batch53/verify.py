"""Verify the fixed BBS release and preserve the raw-input and rights boundary."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import ARTIFACT, DOI, LIMIT, SOURCES, SOURCE_DOI


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "6860dccbf508e705a2187e552bc996d23d164296"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT))


def observed(key):
    return RECEIPTS[key]["observed"]


def release_scope(record):
    publisher = observed("B53-USGS")
    registry = observed("B53-DATACITE")
    return (
        record["doi"] == DOI == registry["doi"] and publisher["links_analysis_doi"]
        and record["publisher"] == registry["publisher"] and registry["types"]["resourceTypeGeneral"] == "Dataset"
        and record["asset"] == registry["titles"][0]["title"]
        and record["coverage_years"] == publisher["analysis_year_span"] == [1966, 2024]
        and record["publisher_release_date"] == publisher["edition_date"] == "2025-12-08"
        and record["registry_publication_year"] == publisher["citation_year"] == registry["publicationYear"] == 2025
        and record["registry_registered_utc"] == registry["registered"] == "2026-02-03T15:00:11.000Z"
        and not registry["dates"] and record["registry_exact_publication_date"] is None
        and record["numeric_release_version"] is registry["version"] is None
        and record["registry_rights"].lower() == registry["rightsList"][0]["rightsIdentifier"] == "cc0-1.0"
        and record["rights_scope"] == "registered_analysis_product"
        and record["registry_reported_formats"] == registry["formats"] == ["xml", "csv"]
        and record["verified_file_inventory"] is None and not record["file_digest_verified"]
        and registry["url"] == RECEIPTS["B53-DOI"]["location"] == ARTIFACT
        and record["distribution_head_status"] == RECEIPTS["B53-SCIENCEBASE"]["status"] == 403
        and record["distribution_metadata_status"] == RECEIPTS["B53-SCIENCEBASE-JSON"]["status"] == 403
    )


def lineage_scope(record):
    publisher = observed("B53-USGS")
    return (
        record["observational_input_doi"] == SOURCE_DOI != DOI
        and record["input_role"] == "survey_observation_input" and record["publisher_explicitly_names_source_observations"]
        and publisher["links_survey_input_doi"] and publisher["states_estimated_from_bbs_data"]
        and observed("B53-DATACITE")["relatedIdentifiers"] == [{
            "relationType": "IsCitedBy", "relatedIdentifierType": "DOI",
            "relatedIdentifier": "https://doi.org/" + SOURCE_DOI.upper(),
        }]
        and record["registrar_literal_relation_from_analysis"] == "IsCitedBy"
        and not record["registrar_relation_inferred_as_equivalence"]
        and not record["analysis_rights_applied_to_source"]
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key]
        and not row["followed_redirect"]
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
    prior = at_baseline(REVIEW["prior_review"])
    case = next(item for item in prior["scientific_scope_assessments"] if item["id"] == REVIEW["case_id"])
    inputs = at_baseline(REVIEW["prior_input_receipt"])
    source = next(item["observed"] for item in inputs["sources"] if item["id"] == "USGS_BBS_DATA_2025")
    candidate = REVIEW["classification"]
    release = REVIEW["release"]
    lineage = REVIEW["input_lineage"]
    return {
        "fixed_public_requests_and_explicit_distribution_blocks": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 2, 302: 1, 403: 2}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
        ),
        "baseline_open_exact_date_resolved_from_publisher": (
            REVIEW["baseline"] == BASELINE and case["canonical_doi"] == DOI and case["publication_date"] is None
            and case["record_publication_year"] == release["registry_publication_year"]
            and release_scope(release)
        ),
        "input_and_analysis_distinct_and_exact_relation_preserved": source["doi"] == SOURCE_DOI and lineage_scope(lineage),
        "existing_population_trend_paths_and_scientific_scope_preserved": (
            observed("B53-USGS")["states_population_change_and_abundance_estimates"]
            and candidate["a"] == case["possible_a_route"] == "A06.03.01"
            and candidate["e"] == case["supported_candidate"] == "E02.02.01.01"
            and candidate["scientific_role"] == case["scope_role"]
            and not any(candidate[key] for key in (
                "treat_as_raw_observations", "infers_community_cooccurrence_or_distribution", "historical_mapping_changed",
            ))
        ),
        "rejects_coverage_or_registration_as_publication_date_and_wrong_usage": (
            rejects(release_scope, release, publisher_release_date="2024-12-31", registry_exact_publication_date="2026-02-03",
                    numeric_release_version="2024", verified_file_inventory=["csv"])
            and rejects(lineage_scope, lineage, observational_input_doi=DOI, analysis_rights_applied_to_source=True,
                        registrar_relation_inferred_as_equivalence=True)
        ),
        "no_observation_data_locations_methods_admission_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["remaining"]) == 2
            and re.search(r'"(?:coordinates|latitude|longitude|geoLocations|descriptions|files)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
