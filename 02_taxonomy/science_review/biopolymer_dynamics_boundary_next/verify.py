"""Verify scope evidence for mapping 29 without importing scientific files."""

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
HISTORICAL = "02_taxonomy/phase_03/review/crosswalk.json"
MAPPING = "02_taxonomy/science_review/mapping_proposals.jsonl"
PRIOR_QUEUE = "02_taxonomy/science_review/phase03_issue_trace_next/ledger.json"
CODES = "01_research/classification_standards/normalized/nodes.jsonl.gz"
ROLES = {
    "biopolymer_simulation_output": "conditional_common_scope_for_simulation",
    "biopolymer_static_structure": "refer_to_static_biomolecular_structure",
    "condition_ensemble_without_time_order": "hold_time_interpretation",
    "conformational_output_with_method_evaluation": "review_primary_scientific_and_methodological_roles",
    "nonbiological_physical_measurement": "external_physical_reference",
}


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def normalized(body):
    decoded = body.decode(errors="replace")
    cleared = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", decoded, flags=re.I | re.S)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", cleared)).split())


def extract_text(row, response):
    if row["format"] == "html":
        return normalized(response)
    document = json.loads(response)
    if row["format"] == "crossref":
        return normalized(json.dumps(document["message"], ensure_ascii=False).encode())
    if row["format"] == "europe_pmc":
        entries = document["resultList"]["result"]
        selected = [record for record in entries if record.get("doi", "").casefold() == row["doi"].casefold()]
        assert len(selected) == 1
        return normalized(json.dumps(selected[0], ensure_ascii=False).encode())
    if row["format"] == "datacite":
        return normalized(json.dumps(document["data"]["attributes"], ensure_ascii=False).encode())
    raise ValueError(f"Unknown response format: {row['format']}")


def verify_receipts(cache):
    entries = json.loads((HERE / "source_receipts.json").read_text())["sources"]
    sources = {row["id"]: row for row in entries}
    assert len(entries) == len(sources)
    for key, row in sources.items():
        assert row["url"] and row["locator"]
        assert datetime.fromisoformat(row["retrieved_at_utc"]).utcoffset() is not None
        if row["evidence_status"] == "transport_failure":
            assert row.get("diagnostic") and row["status_code"] in (None, 403, 404, 429)
            continue
        assert row["status_code"] == 200 and row["response_bytes"] > 0
        assert re.fullmatch(r"[0-9a-f]{64}", row["response_sha256"]) and row["excerpts"]
        if cache is not None:
            raw = (cache / key).read_bytes()
            assert len(raw) == row["response_bytes"] and sha256(raw).hexdigest() == row["response_sha256"]
            assert all(excerpt.casefold() in extract_text(row, raw).casefold() for excerpt in row["excerpts"]), key
    if cache is not None:
        paper = json.loads((cache / "AMYLOSE-JOURNAL-REGISTRY").read_bytes())["message"]
        component = json.loads((cache / "AMYLOSE-PART-FIRST").read_bytes())["message"]
        assert paper["DOI"] == "10.1021/acs.jpcb.5c08146" and paper["type"] == "journal-article"
        assert component["DOI"].endswith(".s001") and component["type"] == "component"
        parent_pointer = component["relation"]["is-component-of"]
        assert any(edge["id"] == paper["DOI"] for edge in parent_pointer)
        assert any(edge["id"].endswith(component["DOI"]) for edge in paper["relation"]["has-part"])
        assert len(paper["relation"]["has-part"]) == 10
    return sources


def scoped_outcome(case, sources):
    outcome = ROLES.get(case["role"])
    evidence = [sources[key] for key in case["source_ids"]]
    if outcome != case["outcome"] or not case["reason"].strip() or not evidence:
        raise ValueError("Unsupported evidence role")
    if not all(row["evidence_status"].startswith("verified_") for row in evidence):
        raise ValueError("A restricted or different work cannot support classification")
    return outcome


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(pinned(commit, TREE))
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    assert tree["version"] == "m1-draft.1" and tree["g2"] == review["limits"]["g2"] == "open"
    row_no = review["mapping_row"]
    proposals = [row for row in map(json.loads, pinned(commit, MAPPING).splitlines()) if row["row"] == row_no]
    assert len(proposals) == 1
    item = proposals[0]
    assert [item["a"], item["e"]] == review["candidate_pair"]
    assert item["scope_condition"] == review["scope_condition_before"]
    assert not item["exact_match_authorized"] and not item["usable_for_automatic_conversion"]
    assert item["base_relation"] == "equivalent" and item["proposed_relation"] == "conditional_same_scope"
    history = [row for row in json.loads(pinned(commit, HISTORICAL))["mappings"]
               if [row["a_node_id"], row["e_node_id"]] == review["candidate_pair"]]
    assert len(history) == 1 and history[0]["status"] == "shared_scope_evidence_needed" and history[0]["proposed_a_to_e"] is None
    assert history[0]["gpt_a_to_e"] == "equivalent"
    open_queue = [row for row in json.loads(pinned(commit, PRIOR_QUEUE))["mappings"]
                  if row["science_proposal"]["selector"] == f"row:{row_no}"]
    assert len(open_queue) == 1 and open_queue[0]["evidence_trace_state"] == "m1_only_in_this_trace"

    ancestry = {}
    for axis in ("a", "e"):
        node = nodes[item[axis]]
        chain = []
        while node["parent_id"] is not None:
            parent = nodes[node["parent_id"]]
            assert node["node_id"] in parent["child_ids"]
            chain.append(parent["node_id"])
            node = parent
        assert chain == item[f"{axis}_scope"]["ancestors"]
        ancestry[item[axis]] = chain

    sources = verify_receipts(options.source_cache)
    source_cases = {case["id"]: scoped_outcome(case, sources) for case in review["observed"]}
    assert len(source_cases) == len(review["observed"]) and len(set(source_cases.values())) == len(source_cases)
    for case in review["synthetic"]:
        assert ROLES[case["role"]] == case["outcome"]
    authority = {}
    for line in gzip.decompress(pinned(commit, CODES)).splitlines():
        row = json.loads(line)
        if row["id"] in review["authority_context"]:
            assert row["label"] == review["authority_context"][row["id"]]
            authority[row["id"]] = {key: row[key] for key in ("label", "version", "locator", "evidence_id")}
            if len(authority) == len(review["authority_context"]):
                break
    assert set(authority) == set(review["authority_context"])
    observed = review["observed"][0]
    controls = {
        "restricted_site_cannot_establish_result": {**observed, "source_ids": ["AMYLOSE-PREPRINT-PUBLISHER"]},
        "simulation_cannot_claim_measured_trajectory": {**observed, "outcome": "observed_physical_time"},
        "unordered_ensemble_cannot_claim_dynamic_role": {
            **observed, "role": "condition_ensemble_without_time_order"},
        "unrelated_or_unregistered_asset": {**observed, "source_ids": []},
    }
    for label, fixture in controls.items():
        try:
            scoped_outcome(fixture, sources)
        except ValueError:
            continue
        raise AssertionError(f"Invalid case passed: {label}")
    assert review["limits"]["formal_classification_assignments"] == review["limits"]["registered_archive_payloads_fetched"] == 0
    assert not review["limits"]["biological_time_directly_verified"]
    assert not review["limits"]["formal_acceptance"] and not review["limits"]["automatic_conversion"]
    result = {"baseline": commit, "mapping_row": row_no, "phase03_relation": history[0]["proposed_a_to_e"],
              "m1_relation": item["base_relation"], "phase03_gpt_relation": history[0]["gpt_a_to_e"], "current_proposal": item["proposed_relation"],
              "proposed_scope_change": {field: review[f"scope_condition_{field}"] for field in ("before", "after")},
              "ancestry": ancestry, "observed_roles": source_cases, "synthetic_roles": len(review["synthetic"]),
              "source_states": dict(sorted(Counter(row["evidence_status"] for row in sources.values()).items())),
              "authority_context": authority, "rejected_controls": list(controls), "limits": review["limits"]}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
