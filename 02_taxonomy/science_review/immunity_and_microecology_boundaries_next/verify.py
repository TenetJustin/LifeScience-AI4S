"""Replay the published metadata and narrow review fields for A11 and A12."""

import argparse
from datetime import datetime
import gzip
from hashlib import sha256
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
    "immune_observation": "A11",
    "patient_outcome": "A07",
    "population_health": "A07",
    "direct_community_observation": "A12",
    "ecosystem_process": "A06",
    "authority_context_only": None,
}


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def source_claims(key, payload):
    if key.startswith("NLM-"):
        return {k: payload[k] for k in ("identifier", "label", "lastUpdated")}
    if key == "HUMAN-LONGITUDINAL-ARTICLE":
        return {k: payload["message"][k] for k in ("DOI", "title", "published", "type")}
    value = payload["data"]["attributes"]
    claims = {k: value[k] for k in ("doi", "titles", "publicationYear", "version", "relatedIdentifiers")}
    claims["resourceTypeGeneral"] = value["types"]["resourceTypeGeneral"]
    return claims


def verify_sources(cache):
    sources = json.loads((HERE / "source_receipts.json").read_text())["sources"]
    records = {row["id"]: row for row in sources}
    assert len(records) == len(sources) == 4
    for key, row in records.items():
        assert row["status_code"] == 200 and row["response_bytes"] > 0 and row["effective_url"] == row["url"]
        assert datetime.fromisoformat(row["retrieved_at_utc"]).utcoffset() is not None
        assert re.fullmatch(r"[0-9a-f]{64}", row["response_sha256"]) and row["locator"]
        if cache is not None:
            raw = (cache / key).read_bytes()
            assert len(raw) == row["response_bytes"] and sha256(raw).hexdigest() == row["response_sha256"]
            assert row["captured_claims"] == source_claims(key, json.loads(raw))
    assert records["NLM-IMMUNE-DESCRIPTOR"]["captured_claims"]["identifier"] == "D007107"
    assert records["NLM-MICROBIOTA-DESCRIPTOR"]["captured_claims"]["identifier"] == "D064307"
    assert records["HUMAN-LONGITUDINAL-ARTICLE"]["captured_claims"]["type"] == "journal-article"
    archive = records["SEAFLOW-EXACT-RECORD"]["captured_claims"]
    assert (archive["doi"], archive["version"], archive["resourceTypeGeneral"]) == (
        "10.5281/zenodo.2678022", "1.0", "Dataset")
    assert archive["relatedIdentifiers"] == [
        {"relationType": "IsVersionOf", "relatedIdentifier": "10.5281/zenodo.2678021", "relatedIdentifierType": "DOI"}
    ]
    return records


def verify_fields(proposals, nodes, old):
    if set(proposals) != {"A11", "A12"}:
        raise ValueError("Unexpected review node")
    result = {}
    for key, values in proposals.items():
        before = nodes[key]
        if set(values) != FIELDS or any(not isinstance(text, str) or not text.strip() for text in values.values()):
            raise ValueError("Both bounded fields must be supplied")
        if len({*values.values(), before["candidate_definition"]}) != 3:
            raise ValueError("Exclusion and inclusion must delineate distinct scope")
        assert before["candidate_definition"] == before["candidate_exclusion"]
        assert before["parent_id"] == "A-ROOT"
        assert all(before[field] == old[key]["previous"][field] for field in FIELDS)
        result[key] = {field: {"before": before[field], "earlier_unadopted": old[key]["proposed"][field],
                               "candidate": values[field]} for field in sorted(FIELDS)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(pinned(commit, TREE))
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    old = {row["node_id"]: row for row in json.loads(pinned(commit, PRIOR))["nodes"]}
    assert tree["version"] == review["candidate_version"] and tree["g2"] == review["limits"]["g2"] == "open"
    changes = verify_fields(review["nodes"], nodes, old)
    original_sources = verify_sources(options.source_cache)

    inherited = {}
    for case in review["pinned_cases"]:
        data = pinned(commit, case["path"])
        matched = [row.split("|") for row in data.decode().splitlines() if row.split("|")[0] == case["id"]]
        assert len(matched) == 1 and matched[0][2] == "focused_scope_candidate"
        assert case["source"] in original_sources and case["finding"]
        inherited[case["id"]] = {"path": case["path"], "sha256": sha256(data).hexdigest()}

    authority = {}
    for line in gzip.decompress(pinned(commit, CODES)).splitlines():
        row = json.loads(line)
        if row["id"] in review["authority_context"]:
            assert row["label"] == review["authority_context"][row["id"]]
            authority[row["id"]] = {field: row[field] for field in ("label", "version", "evidence_id", "locator")}
            if len(authority) == len(review["authority_context"]):
                break
    assert set(authority) == set(review["authority_context"])

    synthetic = {}
    for row in review["hypothetical_cases"]:
        outcome = SCOPES[row["role"]]
        assert row["id"] not in synthetic and outcome == row["expected_a"]
        assert outcome is None or nodes[outcome]["parent_id"] == "A-ROOT"
        synthetic[row["id"]] = outcome
    assert len(synthetic) == 6

    rejects = {
        "missing_scope": {**review["nodes"], "A11": {"candidate_inclusion": "definition"}},
        "duplicated_definition": {**review["nodes"], "A12": {**review["nodes"]["A12"],
            "candidate_exclusion": nodes["A12"]["candidate_definition"]}},
        "unrelated_node": {**review["nodes"], "A06": review["nodes"]["A12"]},
    }
    for label, scenario in rejects.items():
        try:
            verify_fields(scenario, nodes, old)
        except ValueError:
            continue
        raise AssertionError(f"Invalid scope accepted: {label}")

    preview = {"baseline": commit, "status": review["status"], "candidate_fields": changes,
               "authority_context": authority, "inherited_replays": inherited,
               "synthetic_scope_cases": synthetic, "limits": review["limits"]}
    result = {"baseline": commit, "review_candidate_nodes": sorted(changes),
              "proposed_fields": sum(map(len, changes.values())), "official_records_checked": len(original_sources),
              "fixed_historical_cases": len(inherited), "authority_context_codes": len(authority),
              "hypothetical_cases": len(synthetic), "rejected_scope_fixtures": list(rejects),
              "limits": review["limits"]}
    print(json.dumps(preview if options.preview else result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
