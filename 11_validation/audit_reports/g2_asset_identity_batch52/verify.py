"""Replay the registered publication and reject false data or licence promotion."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from collect import ARTICLE, DOI, LIMIT, QUERIES, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RETRY = json.loads((HERE / "europe_pmc_retry.json").read_text())


def observed(key):
    return RECEIPTS[key]["observed"]


def paper_scope(paper):
    registry = observed("W52-CROSSREF")
    license_date = [int(piece) for piece in paper["article_rights_start"].split("-")]
    return (
        paper["doi"] == registry["DOI"] == DOI
        and paper["publisher"] == registry["publisher"] == "Frontiers Media SA"
        and [paper["journal"]] == registry["container-title"]
        and paper["publication_date"] == "2026-04-17"
        and registry["published-online"]["date-parts"] == [[2026, 4, 17]]
        and (paper["volume"], paper["article_number"]) == (registry["volume"], registry["article-number"]) == ("7", "1807554")
        and paper["registry_type"] == registry["type"] == "journal-article"
        and paper["publication_version"] == "vor"
        and paper["article_rights"] == "CC BY 4.0" and paper["article_rights_scope"] == "version_of_record"
        and any(entry["content-version"] == paper["publication_version"]
                and entry["start"]["date-parts"] == [license_date] == [[2026, 4, 17]]
                and entry["URL"] == "https://creativecommons.org/licenses/by/4.0/" for entry in registry["license"])
        and RECEIPTS["W52-RESOLVER"]["status"] == 302
        and RECEIPTS["W52-RESOLVER"]["location"] == registry["resource"]["primary"]["URL"]
        and RECEIPTS["W52-ABSTRACT"]["status"] == 301
        and RECEIPTS["W52-ABSTRACT"]["location"] == urlsplit(ARTICLE + "/full").path
        and RECEIPTS["W52-FULL"]["status"] == paper["publication_head_status"] == 200
        and RECEIPTS["W52-FULL"]["url"] == ARTICLE + "/full"
        and not paper["network_redirects_followed"] and not paper["article_license_transferred_to_source_data"]
    )


def unresolved_outputs(outputs):
    registry = observed("W52-CROSSREF")
    policy = observed("W52-PUBLISHER-POLICY")
    return (
        outputs["crossref_relations"] == registry["relation"] == {}
        and registry["update-to"] is registry["updated-by"] is None
        and not outputs["crossref_lists_version_updates"]
        and all(observed(key)["query"] == query and not observed(key)["items"] for key, query in QUERIES.items())
        and all(observed(source)["hits"] == outputs[key] == 0 for source, key in (
            ("W52-DATACITE-BARE", "datacite_bare_article_doi_hits"),
            ("W52-DATACITE-URL", "datacite_article_doi_url_hits"),
            ("W52-DATACITE-TITLE", "datacite_exact_title_phrase_hits"),
        ))
        and all(policy.values())
        and all(outputs[key] is None for key in ("preprint_doi", "data_release_id", "data_release_version", "data_rights"))
        and not outputs["availability_statement_for_this_article_verified"]
        and not outputs["global_nonexistence_inferred"]
    )


def receipt_valid(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key]
        and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, source, **mutations):
    for key, value in mutations.items():
        candidate = deepcopy(source)
        candidate[key] = value
        if rule(candidate):
            return False
    return True


def verify():
    previous = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['prior_review']}"], cwd=ROOT))
    case = next(case for case in previous["public_cases"] if case["id"] == REVIEW["case_id"])
    paper = REVIEW["publication"]
    relations = REVIEW["related_outputs"]
    scope = REVIEW["welfare_scope"]
    return {
        "precise_requests_and_repeated_public_index_timeout": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 6, 301: 1, 302: 1, None: 1}
            and all(receipt_valid(key, row) for key, row in RECEIPTS.items())
            and receipt_valid("W52-EUROPE-PMC", RETRY)
            and all(row["status"] is None and "timed out" in row["error"] for row in (
                RECEIPTS["W52-EUROPE-PMC"], RETRY,
            ))
            and relations["europe_pmc_fixed_status"] == relations["europe_pmc_retry_status"] == "timeout"
        ),
        "version_of_record_and_article_licence_confirmed": paper_scope(paper),
        "preprint_and_data_release_identity_and_rights_still_missing": unresolved_outputs(relations),
        "prior_candidates_and_group_observation_boundary_preserved": (
            REVIEW["baseline"] == BASELINE and REVIEW["authority_code"] == previous["authority"]["code"]
            and DOI in case["identity"] and case["role_confirmed"]
            and scope["role"] == case["role"] and scope["level"] == case["level"]
            and scope["candidate_nodes"] == [item["node"] for item in previous["candidate_paths"]]
            and scope["mapping_row"] == previous["retained_historical_mapping"]["row"] == 168
            and not any(scope[key] for key in (
                "mapping_changed", "evidence_justifies_underlying_dataset_admission", "evidence_justifies_individual_or_causal_claims",
            ))
        ),
        "rejects_preprint_swap_licence_transfer_and_unsupported_absence": (
            rejects(paper_scope, paper, publication_version="preprint", article_rights_scope="source_data",
                    article_license_transferred_to_source_data=True)
            and rejects(unresolved_outputs, relations, data_release_id=DOI, data_rights="CC BY 4.0",
                        global_nonexistence_inferred=True)
        ),
        "no_scientific_bodies_private_content_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:sites|latitude|longitude|coordinates|abstract|methods|authors)"\s*:',
                          json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
