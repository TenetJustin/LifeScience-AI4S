#!/usr/bin/env python3
"""Verify model mappings against project candidates, evidence and pilot IDs."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path


FOLDER = Path(__file__).resolve().parent
AUDIT = FOLDER.parent
REPO = AUDIT.parent.parent


def read_json(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_matrix(matrix):
    registry = REPO / "01_research/phase_05/specialist/registry.jsonl"
    dreqs = {r["demand_id"]: r for r in map(json.loads, registry.read_text().splitlines())}
    pilot = REPO / "01_research/gpt_independent_08a_11_12_14/pilot-cases.json"
    cases = {r.get("case_id", r.get("id")) for r in read_json(pilot)["cases"]}
    indexes = {
        name: read_json(AUDIT / value["path"])[value["sources_key"]]
        for name, value in matrix["evidence_packages"].items()
    }
    mappings = matrix["mappings"]
    candidate_ids, pilot_ids, source_anchors = set(), set(), set()
    require(len(mappings) == len({row["mapping_id"] for row in mappings}), "duplicate mapping IDs")
    require(matrix["mapping_state"] == "candidate_only", "candidate status required")
    require(all(receipt["http_status"] == 200 for receipt in matrix["new_public_metadata_receipts"]),
            "unsuccessful metadata receipt")
    for mapping in mappings:
        required = ("observation_unit", "minimum_data_needs", "independence_requirement", "ineligible_claim")
        require(all(mapping[k] for k in required), "incomplete scientific scope")
        for ref in mapping["dreq_references"]:
            id_ = ref["demand_id"]
            require(dreqs[id_]["admission"] == "candidate_only", "candidate DREQ required")
            require(ref["role"] in {"component", "temporal_extension", "analogy", "counterexample"},
                    "unsupported type relationship")
            require(ref["scope"], "missing reference scope")
            candidate_ids.add(id_)
        for ref in mapping["pilot_references"]:
            require(ref["case_id"] in cases and ref["role"] in {"metadata", "analogy"},
                    "unsupported pilot relationship")
            require(ref["scope"], "missing reference scope")
            pilot_ids.add(ref["case_id"])
        for ref in mapping["evidence"]:
            package, key, locator = ref.split("/", maxsplit=2)
            item = indexes[package][key]
            require(locator in item["locators"], "unknown evidence anchor")
            require(any(item.get(field) == 200 for field in ("http_status", "http")),
                    "candidate relies on an unsuccessful source")
            source_anchors.add(ref)

    summary = {
        "dreq_registry_sha256": hashlib.sha256(registry.read_bytes()).hexdigest(),
        "pilot_registry_sha256": hashlib.sha256(pilot.read_bytes()).hexdigest(),
        "verified_candidate_mappings": len(mappings),
        "unchanged_dreq_candidates_referenced": len(candidate_ids),
        "pilot_cases_referenced_for_preparation": len(pilot_ids),
        "prior_primary_source_anchors_resolved": len(source_anchors),
        "current_public_metadata_requests": len(matrix["new_public_metadata_receipts"]),
        "admissions": 0,
    }
    return summary


def verify_negative_cases(matrix):
    scenarios = [
        ("formal_type_equivalence", "dreq_references", "role", "equivalent_formal_type",
         "unsupported type relationship"),
        ("pilot_preapproval", "pilot_references", "role", "formal_admission",
         "unsupported pilot relationship"),
        ("unknown_evidence_anchor", "evidence", None, None, "unknown evidence anchor"),
    ]
    outcomes = []
    for name, field, key, value, reason in scenarios:
        fixture = deepcopy(matrix)
        records = next(row[field] for row in fixture["mappings"] if row[field])
        if key is None:
            package, source, _ = records[0].split("/", maxsplit=2)
            records[0] = f"{package}/{source}/unregistered-fixture-anchor"
        else:
            records[0][key] = value
        try:
            verify_matrix(fixture)
        except ValueError as error:
            if str(error) != reason:
                raise
        else:
            raise ValueError(f"{name}: invalid mapping accepted")
        outcomes.append({"case": name, "status": "rejected"})
    return {"cases": outcomes, "failed": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, default=FOLDER / "mapping_matrix.json")
    parser.add_argument("--negative", action="store_true", help="Replay the three invalid mapping cases")
    args = parser.parse_args()
    matrix = read_json(args.matrix)
    outcome = verify_negative_cases(matrix) if args.negative else verify_matrix(matrix)
    print(json.dumps(outcome, indent=2))
