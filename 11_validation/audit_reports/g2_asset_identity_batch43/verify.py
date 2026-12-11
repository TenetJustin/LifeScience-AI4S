"""Replay the standard succession, bibliographic evidence and access bounds."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from collect import ANCHORS, BASELINE, CURRENT, DOI, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {row["id"]: row for row in RECEIPTS["sources"]}


def version_scope(case):
    return (
        (case["predecessor_original_year"], case["predecessor_revision_year"], case["adoption_year"]) == (1985, 2003, 2008)
        and case["superseding_standard"] == "R12-08"
        and case["editorial_revision_year"] == 2012 and not case["editorial_revision_changed_technical_content"]
        and case["catalogue_date"] == "2018-05-29" and not case["historic_predecessor_pdf_verified"]
        and all(ROWS[key]["status"] == 301 and ROWS[key]["headers"]["Location"] == CURRENT
                for key in ("IAPWS_OLD_PDF_ALIAS", "IAPWS_OLD_RELEASE_ALIAS"))
    )


def article_scope(case):
    paper = ROWS["CROSSREF_ARTICLE"]["observed"]
    c27, c28 = paper["selected_iapws_references"]
    return (
        case["doi"] == paper["DOI"] == DOI and paper["type"] == "journal-article"
        and paper["published"]["date-parts"] == [[2009, 4, 21]] and case["publication_date"] == "2009-04-21"
        and [(row["year"], row["author"]) for row in (c27, c28)] == [("2003", "IAPWS"), ("2008", "IAPWS")]
        and c27["key"].endswith(case["predecessor_reference_key_suffix"]) and "Formulation 1985" in c27["volume-title"]
        and c28["key"].endswith(case["successor_reference_key_suffix"]) and "Formulation 2008" in c28["volume-title"]
        and case["document_is_distinct_from_standard_pdf"]
        and not case["verifies_exact_current_standard_pdf_bytes"]
    )


def distribution_scope(case):
    official = ROWS["IAPWS_CURRENT_PDF"]
    secondary = RECEIPTS["nist_cross_client_head"]
    return (
        ROWS["IAPWS_RELEASE"]["observed"]["official_links_document"]
        and ROWS["NIST_ARTICLE_RECORD"]["observed"]["official_links_document"]
        and ROWS["IAPWS_CURRENT_DOWNLOAD"]["status"] == 302
        and ROWS["IAPWS_CURRENT_DOWNLOAD"]["headers"]["Location"] == official["url"]
        and official["status"] == 200 and official["headers"]["Content-Type"] == "application/pdf"
        and int(official["headers"]["Content-Length"]) == case["current_standard_head_bytes"] == 204555
        and official["headers"]["Last-Modified"] == case["current_standard_head_last_modified"]
        and case["aip_original_article_head_status"] == ROWS["AIP_PUBLICATION"]["status"] == 403
        and case["nist_article_first_collector_head_status"] == ROWS["NIST_ARTICLE_PDF"]["status"] == 404
        and case["nist_article_second_client_head_status"] == secondary["status"] == 200
        and secondary["method"] == "HEAD" and secondary["url"] == ROWS["NIST_ARTICLE_PDF"]["url"]
        and secondary["headers"]["Content-Type"].split(";")[0] == "application/pdf"
        and int(secondary["headers"]["Content-Length"]) == case["nist_article_second_client_head_bytes"] == 1379366
        and not case["current_standard_header_is_reissue_date"] and not case["current_pdf_body_revision_or_byte_identity_verified"]
    )


def rights_scope(case):
    return (
        case["iapws_site_claims_copyright"] and not case["iapws_file_specific_reuse_rights_verified"]
        and ROWS["IAPWS_TERMS_PROBE"]["status"] == 404
        and case["nist_general_notice_preserves_possible_third_party_copyright"]
        and case["crossref_article_license_field"] is ROWS["CROSSREF_ARTICLE"]["observed"]["license"] is None
        and not case["substitute_host_or_response_entails_pdf_reuse_rights"]
    )


def rejects(rule, case, key, false_value):
    modified = deepcopy(case)
    modified[key] = false_value
    return not rule(modified)


def verify():
    history, article, distribution, rights, limits = (
        REVIEW[k] for k in ("history", "article", "distribution", "rights", "limits"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "fixed_allowlist_actual_errors_and_methods": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 5, 301: 2, 302: 1, 403: 1, 404: 2}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == spec[:2] for key, spec in SOURCES.items())
            and all(row["url"] == row["effective_url"] and ("metadata_sha256" in row) == (row["method"] == "GET")
                    for row in ROWS.values())
        ),
        "release_and_citation_predecessor_and_successor": (
            "IAPWS R12-08" in prior
            and all(set(ROWS[key]["observed"]["anchors"]) == set(expected) and all(ROWS[key]["observed"]["anchors"].values())
                    for key, expected in ANCHORS.items())
            and version_scope(history) and article_scope(article)
        ),
        "the_two_pdf_roles_and_actual_cross_client_discrepancy": distribution_scope(distribution),
        "rights_kept_distinct_and_unknown": rights_scope(rights),
        "reject_false_2003_file_claim_terms_transfer_and_reissue_from_header": (
            rejects(version_scope, history, "historic_predecessor_pdf_verified", True)
            and rejects(version_scope, history, "editorial_revision_changed_technical_content", True)
            and rejects(distribution_scope, distribution, "current_standard_header_is_reissue_date", True)
            and rejects(rights_scope, rights, "substitute_host_or_response_entails_pdf_reuse_rights", True)
        ),
        "no_payload_or_gate_changes": (
            limits["pdf_or_science_file_body_requests"] == RECEIPTS["pdf_or_science_file_body_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[key] for key in ("science_values_equations_or_operating_details_retained",
                                                "formal_admission", "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
