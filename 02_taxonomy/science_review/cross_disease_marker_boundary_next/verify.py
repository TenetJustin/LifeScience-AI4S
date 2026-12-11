"""Replay the bounded review of cross-disease marker mapping row 104."""

import argparse
from collections import Counter
from datetime import datetime
import gzip
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TREE = "02_taxonomy/m1/candidate_nodes.json"
MAPPINGS = "02_taxonomy/science_review/mapping_proposals.jsonl"
AUTHORITY = "01_research/classification_standards/normalized/nodes.jsonl.gz"
ROLES = {
    "explicit_marker_across_disease_domains": "eligible_for_shared_scope_review",
    "cross_disease_functional_measurement": "hold_marker_interpretation",
    "single_disease_domain_with_multiple_endpoints": "refer_to_disease_specific_scope",
    "aggregate_prevalence_without_shared_marker": "refer_to_population_scope",
    "reporting_guideline_and_correction": "refer_to_methodology_scope",
}
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def plain(html):
    scrubbed = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", html, flags=re.I | re.S)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", scrubbed)).split())


def published_text(row, raw):
    if row["format"] == "html":
        return plain(raw.decode(errors="replace"))
    data = json.loads(raw)
    if row["format"] == "crossref":
        article = data["message"]
        return plain(json.dumps(article, ensure_ascii=False))
    if row["format"] == "europe_pmc":
        records = data["resultList"]["result"]
        article = [entry for entry in records if entry.get("pmid") == "20031199"]
        assert len(article) == 1
        return plain(json.dumps(article[0], ensure_ascii=False))
    raise ValueError(f"Unknown publisher response format: {row['format']}")


def verify_receipts(cache):
    sources = json.loads((HERE / "source_receipts.json").read_text())
    records = {row["id"]: row for row in sources["sources"]}
    assert len(records) == len(sources["sources"])
    assert {row["evidence_status"] for row in records.values()} == {
        "verified_publication", "verified_authority_statement", "rejected_wrong_work", "blocked_browser_challenge"
    }
    for key, row in records.items():
        assert (row["status_code"] == 200 or (row["status_code"] == 203 and row["evidence_status"] == "blocked_browser_challenge")) and row["response_bytes"] > 0
        assert re.fullmatch(r"[0-9a-f]{64}", row["response_sha256"])
        assert datetime.fromisoformat(row["retrieved_at_utc"]).utcoffset() is not None
        assert row["locator"] and row["excerpts"]
        if cache is not None:
            raw = (cache / key).read_bytes()
            assert len(raw) == row["response_bytes"] and sha256(raw).hexdigest() == row["response_sha256"], key
            contents = published_text(row, raw)
            assert all(excerpt.casefold() in contents.casefold() for excerpt in row["excerpts"]), key
    identity_edges = sources["identity_edges"]
    assert identity_edges == [
        {"from": "10.1136/bmj-2023-078378", "relation": "has_publisher_correction", "to": "10.1136/bmj.q902"}
    ]
    if cache is not None:
        original = json.loads((cache / "TRIPOD-CROSSREF").read_bytes())["message"]
        correction = json.loads((cache / "TRIPOD-CORRECTION-CROSSREF").read_bytes())["message"]
        edge = identity_edges[0]
        assert any(row["DOI"] == edge["to"] and row["type"] == "correction" for row in original["updated-by"])
        assert any(row["DOI"] == edge["from"] and row["type"] == "correction" for row in correction["update-to"])
    return records, identity_edges


def validate_case(case, sources):
    try:
        inferred = ROLES[case["role"]]
    except KeyError as exc:
        raise ValueError("Unrecognized scientific role") from exc
    if inferred != case["expected"] or not case["meaning"].strip():
        raise ValueError("Role does not support the claimed scope decision")
    evidence = [sources[key] for key in case["sources"]]
    if not evidence or any(not row["evidence_status"].startswith("verified_") for row in evidence):
        raise ValueError("Claim requires at least one checked source and must exclude rejected routes")
    return inferred


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(pinned(commit, TREE))
    assert tree["version"] == review["candidate_version"] and tree["g2"] == review["limits"]["g2"] == "open"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    proposals = list(map(json.loads, pinned(commit, MAPPINGS).splitlines()))
    hits = [row for row in proposals if row["row"] == review["mapping_row"]]
    assert len(hits) == 1
    proposal = hits.pop()
    assert (proposal["a"], proposal["e"]) == (review["a_node"], review["e_node"])
    assert proposal["base_relation"] == "equivalent" and proposal["proposed_relation"] == "conditional_same_scope"
    assert proposal["exact_match_authorized"] is False and proposal["usable_for_automatic_conversion"] is False
    limits = review["limits"]
    assert all(limits[key] is False for key in ("full_mapping_accepted", "automatic_conversion", "exact_match_authorized"))
    assert limits["formal_asset_assignments"] == 0

    scopes = {}
    for track in ("a", "e"):
        node_id = proposal[track]
        child = nodes[node_id]
        chain = []
        current = child
        while current["parent_id"] is not None:
            current = nodes[current["parent_id"]]
            chain.append(current["node_id"])
        assert chain == proposal[f"{track}_scope"]["ancestors"]
        assert node_id in nodes[child["parent_id"]]["child_ids"]
        assert {field: child[field] for field in SCOPE_FIELDS} == proposal[f"{track}_scope"]["baseline"]
        scopes[node_id] = {"ancestors": chain, "parent": {field: nodes[child["parent_id"]][field]
                                                            for field in SCOPE_FIELDS}}

    receipts, edges = verify_receipts(args.source_cache)
    outcomes = {case["id"]: validate_case(case, receipts) for case in review["observed_cases"]}
    assert len(outcomes) == len(review["observed_cases"]) == 5
    assert set(outcomes.values()) == set(ROLES.values())
    authority = {}
    for line in gzip.decompress(pinned(commit, AUTHORITY)).splitlines():
        row = json.loads(line)
        if row["id"] in review["authority_context"]:
            assert row["label"] == review["authority_context"][row["id"]]
            authority[row["id"]] = {key: row[key] for key in ("label", "locator", "version", "evidence_id")}
            if len(authority) == len(review["authority_context"]):
                break
    assert set(authority) == set(review["authority_context"])
    witness = review["observed_cases"][0]
    reject = {
        "clinical_outcomes_do_not_prove_shared_pathology": {**witness, "expected": "shared_pathology_proven"},
        "http_success_does_not_prove_requested_entity": {**witness, "sources": ["CDC-MMWR-ARTICLE"]},
        "challenge_response_is_ineligible": {**witness, "sources": ["FDA-NIH-BEST"]},
    }
    for label, invalid in reject.items():
        try:
            validate_case(invalid, receipts)
        except ValueError:
            continue
        raise AssertionError(f"Invalid claim admitted: {label}")
    print(json.dumps({"baseline": commit, "mapping_row": review["mapping_row"], "original_relation": proposal["base_relation"],
                      "historical_candidate_relation": proposal["proposed_relation"],
                      "new_scoped_judgment": review["status"], "scope_ancestry": scopes, "case_outcomes": outcomes,
                      "authority_context": authority, "evidence_response_counts":
                      dict(sorted(Counter(row["evidence_status"] for row in receipts.values()).items())),
                      "verified_identity_edges": edges, "negative_tests": list(reject),
                      "limits": limits}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
