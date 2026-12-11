"""Validate the health and medicine top-level review without assigning any live asset."""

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
CODES = "01_research/classification_standards/normalized/nodes.jsonl.gz"
FIELDS = {"candidate_inclusion", "candidate_exclusion"}

# These are schematic expectations for the documented examples, not a classifier.
SYNTHETIC = {
    "patient_health_outcome": ("A07", "E03"),
    "human_population_indicator": ("A07", "E03"),
    "human_service_output": ("A07", "E03"),
    "nonclinical_natural_function": ("A04", "E01"),
    "therapeutic_substance_output": ("A13", "E03"),
    "standalone_method_evaluation": ("A10", "E06"),
    "ecosystem_measurement": ("A06", "E02"),
}


def fixed(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def candidate_projection(nodes, use):
    updates = {}
    if set(use) != {"A07", "E03"}:
        raise ValueError("Unexpected node set for the health scope")
    for key, fields in use.items():
        original = nodes[key]
        if set(fields) != FIELDS or not all(isinstance(text, str) and text.strip() for text in fields.values()):
            raise ValueError("Candidate inclusion and exclusion both need a specific text")
        if original["candidate_definition"] != original["candidate_exclusion"]:
            raise ValueError("Stale original duplicate-field diagnosis")
        if fields["candidate_inclusion"] == fields["candidate_exclusion"] or any(
            text == original["candidate_definition"] for text in fields.values()
        ):
            raise ValueError("Candidate fields repeat the original definition")
        updates[key] = {field: {"before": original[field], "candidate": fields[field]} for field in sorted(fields)}
    return updates


def verify_online_receipts(items, cache):
    sources = {row["id"]: row for row in items}
    assert len(sources) == len(items) == 4
    for entry in items:
        assert entry["status"] == 200 and entry["response_bytes"] > 0 and entry["excerpt"]
        assert re.fullmatch(r"[0-9a-f]{64}", entry["response_sha256"])
        assert datetime.fromisoformat(entry["retrieved_at_utc"]).utcoffset() is not None
        if cache is not None:
            raw = (cache / entry["id"]).read_bytes()
            assert len(raw) == entry["response_bytes"] and sha256(raw).hexdigest() == entry["response_sha256"]
            plain = " ".join(unescape(re.sub(r"<[^>]+>", " ", raw.decode(errors="replace"))).split())
            assert entry["excerpt"] in plain
    assert sources["FANTASIA-1.0.0"]["effective_url"].endswith("/1.0.0/")
    assert sources["MEDMNIST-V2-ORIGINAL"]["effective_url"].endswith("/s41597-022-01721-8")
    return sources


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-cache", type=Path)
    cli.add_argument("--preview", action="store_true")
    args = cli.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(fixed(commit, TREE))
    assert tree["version"] == review["candidate_version"] and tree["g2"] == review["limits"]["g2"] == "open"
    original = {node["node_id"]: node for node in tree["nodes"]}
    edits = candidate_projection(original, review["nodes"])
    prior_file = "02_taxonomy/science_review/proposal_scope.json"
    prior = json.loads(fixed(commit, prior_file))
    prior_nodes = {node["node_id"]: node for node in prior["nodes"] if node["node_id"] in edits}
    assert set(prior_nodes) == set(edits)
    for key, fields in edits.items():
        for field in fields:
            older = prior_nodes[key]
            assert older["previous"][field] == fields[field]["before"]
            fields[field]["earlier_unadopted_candidate"] = older["proposed"][field]
            fields[field]["earlier_source"] = prior_file
    assert original["E03.04"]["parent_id"] == "E03"
    assert original["A13"]["parent_id"] == "A-ROOT"
    assert "A13" in review["nodes"]["A07"]["candidate_exclusion"] and "E03.04" in review["nodes"]["E03"]["candidate_inclusion"]

    receipts = json.loads((HERE / "source_receipts.json").read_text())["sources"]
    sources = verify_online_receipts(receipts, args.source_cache)
    evidence = {row["evidence"] for row in review["observed_documents"]}
    assert evidence == set(sources)
    historical = 0
    for source in review["inherited"]:
        data = json.loads(fixed(commit, source["path"]))
        if source["anchors"]:
            assert set(source["anchors"]) <= {entry["id"] for entry in data["sources"]}
            historical += len(source["anchors"])
        else:
            assert data["mapping_row"] == 95 and data["g2"] == "open"
            historical += 1

    wanted = {row["id"]: row["label"] for row in review["external_context_codes"]}
    authorities = {}
    for line in gzip.decompress(fixed(commit, CODES)).splitlines():
        row = json.loads(line)
        if row["id"] in wanted:
            authorities[row["id"]] = {"label": row["label"], "version": row["version"], "locator": row["locator"],
                                      "evidence_id": row["evidence_id"], "relationship": "context_for_scope"}
            if len(authorities) == len(wanted):
                break
    assert {tag: row["label"] for tag, row in authorities.items()} == wanted

    fixtures = {}
    for row in review["hypothetical_cases"]:
        pair = SYNTHETIC.get(row["role"], (None, None))
        outcome = dict(zip(("A", "E"), pair))
        assert outcome == row["expected"] and row["id"] not in fixtures
        for scheme, key in outcome.items():
            if key is not None:
                assert original[key]["parent_id"] == f"{scheme}-ROOT"
        fixtures[row["id"]] = outcome
    assert len(fixtures) == 10 and sum(all(value is None for value in result.values()) for result in fixtures.values()) == 2
    assert fixtures["treatment_substance_only"] == {"A": "A13", "E": "E03"}

    negative = {
        "unchanged_duplicate": {"A07": {**review["nodes"]["A07"],
                                       "candidate_exclusion": original["A07"]["candidate_definition"]},
                                "E03": review["nodes"]["E03"]},
        "blank_exclusion": {"A07": review["nodes"]["A07"],
                            "E03": {**review["nodes"]["E03"], "candidate_exclusion": " "}},
        "scope_leak": {**review["nodes"], "A04": review["nodes"]["A07"]},
    }
    for name, probe in negative.items():
        try:
            candidate_projection(original, probe)
        except ValueError:
            continue
        raise AssertionError(f"Invalid top-level scope passed: {name}")

    projection = {"baseline": commit, "candidate_fields": edits, "authority_context": authorities,
                  "synthetic_pending_or_scope_cases": fixtures, "limits": review["limits"]}
    result = {"baseline": commit, "review_candidate_nodes": sorted(edits), "proposed_fields": sum(map(len, edits.values())),
              "official_pages_checked": len(sources), "inherited_anchor_checks": historical,
              "authority_context_codes": len(authorities), "hypothetical_cases": len(fixtures),
              "hypothetical_unresolved_cases": 2, "rejected_scope_fixtures": list(negative),
              "limits": review["limits"]}
    print(json.dumps(projection if args.preview else result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
