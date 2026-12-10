#!/usr/bin/env python3
"""Replay the M1 profile regressions and probe candidate metadata with synthetic evidence."""

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_classification import run
from validate import M1Validator, original


def candidate_bundle(profile):
    asset = {
        "id": "synthetic-candidate-record",
        "schema_version": "0.2.0-m1",
        "title": "Synthetic candidate record",
        "asset_kind": "dataset",
        "identifiers": [{
            "scheme": "repository_key", "value": "fictional-1", "scope": "record", "authority": "Fixture",
        }],
        "source": {"name": "Fixture", "record_url": "https://example.invalid/records/fictional-1"},
        "classification_candidates": [{
            "scheme": "E", "taxonomy_version": "m1-draft.1", "node_id": "E99.01", "reason": "Fixture",
        }],
    }
    records = {kind: [] for kind in original.SCHEMA_TYPES}
    records["dataset"] = [asset]
    for index, (parts, value) in enumerate(original.leaves(asset)):
        if parts in (("id",), ("schema_version",)):
            continue
        pointer = original.encode_pointer(parts)
        records["evidence"].append({
            "id": f"synthetic-claim-{index}",
            "schema_version": "0.1.0",
            "target": {"record_type": "dataset", "record_id": asset["id"], "pointer": pointer},
            "state": "verified",
            "basis": "source_statement",
            "raw": value,
            "normalized": value,
            "reviewed_at": "2026-12-10T00:00:00Z",
            "reviewer": "Synthetic fixture",
            "sources": [{
                "url": "https://example.invalid/records/fictional-1",
                "version": "synthetic",
                "source_kind": "repository_metadata",
                "retrieved_at": "2026-12-10T00:00:00Z",
                "locator": {"kind": "json_pointer", "value": pointer},
                "excerpt": str(value),
            }],
        })
    return {"profile": profile, "records": records}


def main():
    previous = run()
    validator = M1Validator(research_nodes={"m1-draft.1": {"E99.01": "E"}})
    observed = {}
    for profile in ("internal", "release"):
        bundle = candidate_bundle(profile)
        observed[profile] = sorted({error["code"] for error in validator.validate(bundle)})
    summary = {
        "baseline": "8022d4da6bb323c375c28c67998388efd4069b7b",
        "inherited_original": previous["original_cases"],
        "inherited_m1": previous["migrated_cases"],
        "existing_classification_cases": {
            "passed": sum(item["passed"] for item in previous["classification_cases"]),
            "total": len(previous["classification_cases"]),
        },
        "synthetic_candidate_with_evidence": {
            "scope": "fixture_no_network_no_asset_no_publish_authority",
            "formal_classification_present": False,
            "validator_error_codes_by_profile": observed,
            "candidate_blocked_by_release_profile": bool(observed["release"]),
            "explicit_policy_guard_needed": not observed["release"],
        },
    }
    print(original.json_text(summary), end="")
    return 0 if previous["passed"] and not observed["internal"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
