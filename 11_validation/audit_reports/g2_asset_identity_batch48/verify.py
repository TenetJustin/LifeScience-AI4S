"""Replay publication identity, survey catalogue aliases and rights boundaries."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, DOC, DOI, SOURCES, STACK


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(key):
    return ROWS[key]["observed"]


def report_scope(case):
    crossref = observed("CROSSREF_REPORT")
    release = observed("CDC_STACKS_REPORT")
    stacks = ROWS["CDC_STACKS_REPORT_PDF"]
    nchs = ROWS["NCHS_REPORT_PDF"]
    return (
        case["doi"] == crossref["DOI"] == DOI and case["stacks_id"] == "147886"
        and case["number"] == 202 and release["report_number"]
        and case["published"] == "2024-04-24" and crossref["published"]["date-parts"] == [[2024, 4, 24]]
        and case["coverage_as_in_title"] == [2015, 2019] and "2015-2019" in release["bibliographic_title"]
        and case["registry_type"] == crossref["type"] == "report"
        and case["evidence_scope"] == "national population estimates from National Survey of Family Growth"
        and release["national_estimate_for_women_and_men"] and release["publisher_names_survey"]
        and ROWS["DOI_HEAD"]["status"] == 302 and ROWS["DOI_HEAD"]["headers"]["Location"] == crossref["resource"]["primary"]["URL"] == STACK
        and release["publisher_pdf_url"] == stacks["url"]
        and all(row["status"] == 200 and row["method"] == "HEAD" and row["headers"]["Content-Type"] == "application/pdf"
                for row in (stacks, nchs))
        and int(stacks["headers"]["Content-Length"]) == case["stacks_pdf_head_bytes"] == 465921
        and int(nchs["headers"]["Content-Length"]) == case["nchs_series_pdf_head_bytes"] == 465921
        and not case["the_two_pdf_contents_proved_equal"]
        and case["public_domain_badge_applies_at_report_scope"] and release["report_public_domain_badge"]
        and not case["report_badge_proves_underlying_data_usage_rights"]
        and not case["moves_to_life_stage_clinical_specialty_as_primary"]
    )


def survey_scope(case):
    index = observed("NSFG_INDEX")
    docs = {"2015_17": "2015-2017", "2017_19": "2017-2019"}
    return (
        case["publisher_names_nsfg"] and observed("CDC_STACKS_REPORT")["publisher_names_survey"]
        and case["survey_documentation_cycles"] == ["2015–2017", "2017–2019"]
        and case["cdc_provides_separate_combining_guide"] and observed("NSFG_COMBINING_GUIDE")["names_combining_guide"]
        and index["links_both_public_use_cycle_catalogues"] and index["links_specialized_combining_guide"]
        and not index["links_literal_combined_year_product"] and case["old_html_entry_pages_only_forward_to_public_documentation"]
        and all(all(observed(f"NSFG_{key}_DOC").values())
                and observed(f"NSFG_{key}_ALIAS")["html_refresh_targets_without_tracking"]
                == [ROWS[f"NSFG_{key}_DOC"]["url"]] == [DOC + slug + ".html"]
                for key, slug in docs.items())
        and case["exact_combined_year_diagnostic_status"] == ROWS["COMBINED_URL_DIAGNOSTIC"]["status"] == 404
        and case["exact_combined_file_version_cited_in_report_catalogue"] is None
        and not case["report_estimation_population_supports_a_care_encounter_or_treatment_outcome"]
    )


def rejects(rule, base, key, value):
    candidate = deepcopy(base)
    candidate[key] = value
    return not rule(candidate)


def verify():
    report, survey, registry, limits = (
        REVIEW[key] for key in ("report", "survey_provenance", "other_registration_results", "limits"))
    prior = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_a07_06_review']}"], cwd=ROOT, text=True))
    prior_case = next(row for row in prior["cases"] if row["id"] == "NCHS_INFERTILITY_2015_19")
    return {
        "unfollowed_precise_sources_success_and_failures": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 11, 302: 1, 404: 2}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == wanted[:2] for key, wanted in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
                    for row in ROWS.values())
        ),
        "report_identity_public_domain_and_no_pdf_equivalence_inference": report_scope(report),
        "cycles_html_refreshes_and_metadata_only_provenance": survey_scope(survey),
        "bibliographic_registry_mismatches_and_source_scope": (
            registry["datacite_exact_status"] == ROWS["DATACITE_DOI_PROBE"]["status"] == 404
            and registry["pubmed_exact_lookup_hits"] == observed("PUBMED_EXACT_QUERY")["hits"] == 0
            and not registry["absence_from_all_registries_inferred"]
            and "A07.06" in prior["baseline_node_fields"]
            and prior_case["source_link"] == STACK and prior_case["purpose"] == "population_prevalence"
            and prior_case["candidate_primary_paths"] == ["A07.09.01", "E03.05.01.01"]
            and prior_case["cross_references"] == ["A07.06.01", "E03.02.03.01"]
            and report["prior_primary_mapping"] == 151 and report["prior_related_mapping"] == 121
        ),
        "negative_examples_reject_pdf_equivalence_license_transfer_wrong_scope_and_combined_file": (
            rejects(report_scope, report, "the_two_pdf_contents_proved_equal", True)
            and rejects(report_scope, report, "report_badge_proves_underlying_data_usage_rights", True)
            and rejects(report_scope, report, "moves_to_life_stage_clinical_specialty_as_primary", True)
            and rejects(survey_scope, survey, "exact_combined_file_version_cited_in_report_catalogue", "2015-2019")
        ),
        "no_individuals_scientific_files_or_gate_changes": (
            limits["scientific_file_or_pdf_body_requests"] == RECEIPTS["scientific_file_or_pdf_body_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[key] for key in ("individual_records_or_experimental_details_retained", "formal_admission", "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:coordinates|latitude|longitude)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    outcome = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(outcome, indent=2))
    raise SystemExit(0 if outcome["passed"] else 1)
