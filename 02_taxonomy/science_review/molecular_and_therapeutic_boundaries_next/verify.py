"""Replay a review-only scope for A02 and A13 using published metadata."""

import argparse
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
PRIOR = "02_taxonomy/science_review/proposal_scope.json"
CODES = "01_research/classification_standards/normalized/nodes.jsonl.gz"
FIELDS = {"candidate_inclusion", "candidate_exclusion"}
SCOPES = {
    "natural_molecular_observation": ("A02", "E01"),
    "therapeutic_product_output": ("A13", "E03"),
    "patient_outcome_output": ("A07", "E03"),
    "independent_method_comparison": ("A10", "E06"),
    "food_composition_output": ("A14", "E04"),
}


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def proposed_edits(nodes, prior, candidates):
    if set(candidates) != {"A02", "A13"}:
        raise ValueError("The review does not authorize that node set")
    result = {}
    for node_id, fields in candidates.items():
        base = nodes[node_id]
        if set(fields) != FIELDS or not all(isinstance(value, str) and value.strip() for value in fields.values()):
            raise ValueError("Both scoped text values are required")
        if base["candidate_definition"] != base["candidate_exclusion"]:
            raise ValueError("The historical field diagnosis is stale")
        if len({*fields.values(), base["candidate_definition"]}) != 3:
            raise ValueError("A candidate duplicates its definition or other scope field")
        result[node_id] = {}
        for name in sorted(fields):
            assert prior[node_id]["previous"][name] == base[name]
            result[node_id][name] = {"before": base[name], "earlier_unadopted": prior[node_id]["proposed"][name],
                                      "candidate": fields[name]}
    return result


def verify_sources(entries, cache):
    items = {entry["id"]: entry for entry in entries}
    assert len(items) == len(entries) == 4
    for key, item in items.items():
        assert item["http_status"] == 200 and item["response_bytes"] > 0
        assert datetime.fromisoformat(item["retrieved_at_utc"]).utcoffset() is not None
        assert re.fullmatch(r"[0-9a-f]{64}", item["response_sha256"])
        assert item["locator"] and item["excerpt"]
        if cache is not None:
            raw = (cache / key).read_bytes()
            assert len(raw) == item["response_bytes"] and sha256(raw).hexdigest() == item["response_sha256"]
            text = " ".join(unescape(re.sub(r"<[^>]+>", " ", raw.decode(errors="replace"))).split())
            assert item["excerpt"] in text
    report = items["FDA-ADVERSE-EVENT-OVERVIEW"]
    assert report["url"].endswith("-faers") and report["effective_url"].endswith("-aems")
    return items


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview", action="store_true")
    cli.add_argument("--source-cache", type=Path)
    opt = cli.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(pinned(commit, TREE))
    old = json.loads(pinned(commit, PRIOR))
    assert tree["version"] == review["candidate_version"] and tree["g2"] == review["limits"]["g2"] == "open"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    prior = {row["node_id"]: row for row in old["nodes"]}
    editions = proposed_edits(nodes, prior, review["nodes"])
    assert nodes["E03.04"]["parent_id"] == "E03" and nodes["A13"]["parent_id"] == "A-ROOT"
    sources = verify_sources(json.loads((HERE / "source_receipts.json").read_text())["sources"], opt.source_cache)
    assert set(sources) == {row["source"] for row in review["documents"]}

    references = {}
    for case in review["historical_cases"]:
        raw = pinned(commit, case["path"])
        observed = json.loads(raw)
        assert isinstance(observed, dict) and case["decision"]
        references[case["id"]] = {"path": case["path"], "sha256": sha256(raw).hexdigest()}
    expected_codes = {row["id"]: row["label"] for row in review["authority_context"]}
    authority = {}
    for line in gzip.decompress(pinned(commit, CODES)).splitlines():
        row = json.loads(line)
        if row["id"] in expected_codes:
            authority[row["id"]] = {"label": row["label"], "version": row["version"],
                                    "evidence_id": row["evidence_id"], "locator": row["locator"],
                                    "mapping_scope": "authority_context_only"}
            if len(authority) == len(expected_codes):
                break
    assert {key: row["label"] for key, row in authority.items()} == expected_codes

    synthetic = {}
    for item in review["hypothetical_cases"]:
        predicted = dict(zip(("A", "E"), SCOPES.get(item["role"], (None, None))))
        assert item["id"] not in synthetic and predicted == item["expected"]
        assert all(node_id is None or nodes[node_id]["parent_id"] == f"{scheme}-ROOT"
                   for scheme, node_id in predicted.items())
        synthetic[item["id"]] = predicted
    assert len(synthetic) == 9
    assert synthetic["drug_product_document_as_main_object"] != synthetic["clinical_recovery_with_drug_covariate"]
    assert synthetic["identity_ontology_only"] == {"A": None, "E": None}

    rejects = {
        "blank_exclusion": {**review["nodes"], "A02": {**review["nodes"]["A02"], "candidate_exclusion": " "}},
        "duplicate_definition": {**review["nodes"], "A13": {
            **review["nodes"]["A13"], "candidate_exclusion": nodes["A13"]["candidate_definition"]}},
        "different_top_level": {**review["nodes"], "A09": review["nodes"]["A13"]},
    }
    for label, case in rejects.items():
        try:
            proposed_edits(nodes, prior, case)
        except ValueError:
            continue
        raise AssertionError(f"Invalid molecular or pharmaceutical scope was accepted: {label}")

    preview = {"baseline": commit, "status": review["status"], "candidate_fields": editions,
               "authority_context": authority, "inherited_replays": references,
               "synthetic_scope_cases": synthetic, "limits": review["limits"]}
    findings = {"baseline": commit, "review_candidate_nodes": sorted(editions),
                "proposed_fields": sum(map(len, editions.values())), "official_pages_checked": len(sources),
                "fixed_historical_cases": len(references), "authority_context_codes": len(authority),
                "hypothetical_cases": len(synthetic), "rejected_scope_fixtures": list(rejects),
                "limits": review["limits"]}
    print(json.dumps(preview if opt.preview else findings, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
