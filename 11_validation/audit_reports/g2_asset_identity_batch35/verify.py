"""Replay fixed certificate citation, publication dates and endpoint evidence."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, HISTORIC_REFERENCE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["receipts"]}


def citations(case):
    siskos = case["siskos_article"]
    bowden = case["bowden_article"]
    first = RECORDS["SISKOS_PUBLISHER_REGISTRATION"]["observed"]
    second = RECORDS["BOWDEN_PUBLISHER_REGISTRATION"]["observed"]
    first_cite = RECORDS["SISKOS_BIBLIOGRAPHY"]["observed"]["selected_analytical_certificate_citations"]
    second_cite = RECORDS["BOWDEN_BIBLIOGRAPHY"]["observed"]["selected_analytical_certificate_citations"]
    first_reference = first["selected_certificate_or_report_references"][0]
    second_reference = second["selected_certificate_or_report_references"][0]
    return (
        siskos["doi"] == first["DOI"] and bowden["doi"].casefold() == second["DOI"].casefold()
        and first["type"] == second["type"] == "journal-article"
        and siskos["online_date"] == "2016-12-13" and first["published-online"]["date-parts"] == [[2016, 12, 13]]
        and siskos["print_date"] == "2017-01-03" and first["published-print"]["date-parts"] == [[2017, 1, 3]]
        and bowden["edition_month"] == "2017-12" and second["published-print"]["date-parts"] == [[2017, 12]]
        and len(first_cite) == len(second_cite) == 1
        and siskos["publisher_reference_key"] == first_reference["key"] == "ref25/cit25"
        and first_reference["year"] == "2012" and first_reference["volume-title"] in first_cite[0]
        and siskos["reported_certificate_issue_date"] == "2012-11-07"
        and "Certificate Issue Date: 07 November 2012." in first_cite[0]
        and siskos["issue_date_basis"] == "article_bibliography"
        and bowden["publisher_reference_key"] == second_reference["key"] == "10.1194/jlr.M079012_bib53"
        and bowden["certificate_year_as_cited"] == 2012 and bowden["certificate_access_date_as_cited"] == "2017-07-05"
        and "Accessed July 5, 2017" in second_cite[0]
        and HISTORIC_REFERENCE in second_cite[0] and second_cite[0] == second_reference["unstructured"]
        and bowden["certificate_specific_issue_day_as_cited"] is None
        and not any(case[key] for key in ("issuer_historical_pdf_verified", "measurement_time_certificate_link_verified",
                                          "contents_or_certification_of_2012_items_verified"))
    )


def current_certificate(case, prior):
    record = RECORDS["NIST_CURRENT_CERTIFICATE_HEAD"]
    return (
        record["method"] == "HEAD" and record["status"] == 200
        and record["url"] == prior["url"] and record["headers"]["Content-Type"] == "application/pdf"
        and case["issuer_declared_revision_from_prior_read"] == prior["publication_date"] == "2023-10-12"
        and case["observed_last_modified"] == record["headers"]["Last-Modified"] == "Thu, 12 Oct 2023 18:59:22 GMT"
        and case["observed_bytes_in_head"] == int(record["headers"]["Content-Length"]) == prior["bytes"]
        and case["observed_etag"] == record["headers"]["ETag"]
        and not case["identical_to_prior_bytes_proven"] and not case["retrospective_application_to_2017_articles_allowed"]
    )


def historical_lookup(case):
    old = RECORDS["NIST_OLD_CITATION_HEAD"]
    variant = RECORDS["NIST_OLD_SERVICE_VARIANT_HEAD"]
    diagnostic = RECORDS["NIST_ARCHIVE_DIAGNOSTIC"]
    return (
        old["method"] == "HEAD" and old["url"] == old["effective_url"] == HISTORIC_REFERENCE
        and case["cited_source_head_status"] == old["status"] == 301
        and old["headers"]["Location"].startswith("https://shop.nist.gov/")
        and not case["cited_redirect_followed"]
        and case["historic_service_variant_status"] == variant["status"] == 404
        and case["archive_diagnostic_status"] == diagnostic["status"] == 200
        and diagnostic["headers"]["Content-Type"].split(";")[0] == "text/html"
        and all(diagnostic["observed"].values()) and not case["archive_diagnostic_is_certificate"]
    )


def rejects(predicate, instance, key, value):
    changed = deepcopy(instance)
    changed[key] = value
    return not predicate(changed)


def verify():
    baseline = REVIEW["baseline_evidence"]
    prior_evidence = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{baseline['receipt_path']}"], cwd=ROOT, text=True))
    prior = next(row for row in prior_evidence["sources"] if row["source_id"] == baseline["prior_certificate_source_id"])
    cert_case, current_case, lookup_case, report_case, limits = (
        REVIEW[key] for key in ("cited_certificate", "current_certificate", "historical_lookup", "interlaboratory_report", "limits"))
    wrong_bowden = deepcopy(cert_case)
    wrong_bowden["bowden_article"]["certificate_specific_issue_day_as_cited"] = "2012-11-07"
    report = RECORDS["NIST_REPORT_REGISTRATION"]["observed"]
    bowden_refs = RECORDS["BOWDEN_PUBLISHER_REGISTRATION"]["observed"]["selected_certificate_or_report_references"]
    checks = {
        "fixed_endpoints_methods_and_no_redirect_following": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and not RECEIPTS["followed_redirects"]
            and set(RECORDS) == set(SOURCES)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(row["url"] == row["effective_url"] for row in RECORDS.values())
            and Counter(row["status"] for row in RECORDS.values()) == {200: 7, 301: 1, 404: 1}
            and all(("public_page_or_registry_sha256" in row) == (row["method"] == "GET") for row in RECORDS.values())
        ),
        "issuer_reporting_2023_revision_separate_from_head": current_certificate(current_case, prior),
        "article_reference_exact_issue_and_other_article_access_date": citations(cert_case),
        "historical_links_unresolved_and_soft_failure_identified": historical_lookup(lookup_case),
        "agency_report_kept_separate_from_certificate": (
            report_case["doi"] == report["DOI"] == "10.6028/nist.ir.8185"
            and report_case["registry_type"] == report["type"] == "report"
            and report["published"]["date-parts"] == [[2017, 8]] and report_case["registry_publication_month"] == "2017-08"
            and any(ref.get("DOI", "").lower() == report_case["doi"] for ref in bowden_refs)
            and not report_case["is_certificate_or_accession"] and not report_case["supplement_or_payload_verified"]
        ),
        "reject_equating_reference_with_run_binding_or_filling_exact_day_for_second_article": (
            not citations(wrong_bowden) and rejects(citations, cert_case, "measurement_time_certificate_link_verified", True)
            and rejects(citations, cert_case, "issuer_historical_pdf_verified", True)
        ),
        "reject_timestamp_as_byte_identity_and_html_as_historical_certificate": (
            rejects(lambda case: current_certificate(case, prior), current_case, "identical_to_prior_bytes_proven", True)
            and rejects(lambda case: current_certificate(case, prior), current_case, "retrospective_application_to_2017_articles_allowed", True)
            and rejects(historical_lookup, lookup_case, "archive_diagnostic_is_certificate", True)
        ),
        "no_certificate_pdf_payload_sensitive_details_or_gate_change": (
            all(limits[key] == RECEIPTS[key] == 0 for key in ("certificate_pdf_body_requests", "research_payload_requests"))
            and not any(limits[key] for key in ("individual_or_experimental_details_retained", "historical_mapping_changed", "formal_admission"))
            and limits["g2"] == limits["g3"] == "open" and REVIEW["retains_dreq"] == ["DREQ-0509", "DREQ-0511"]
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, indent=2))
    raise SystemExit(0 if outcome["passed"] else 1)
