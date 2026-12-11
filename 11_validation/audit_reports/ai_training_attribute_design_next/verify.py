"""Verify the common AI training suitability fields against both metadata editions."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[2] / "01_research/phase_07a"
sys.path.insert(0, str(PHASE / "m1"))
from validate import M1Validator, original


def fixture(version, profile, changes, with_evidence):
    records = {kind: [] for kind in original.SCHEMA_TYPES}
    asset = {
        "id": "synthetic-training-asset", "schema_version": version,
        "title": "Synthetic training-suitability fixture", "asset_kind": "dataset",
        "identifiers": [{"scheme": "repository_key", "value": "synthetic", "scope": "record", "authority": "Fixture"}],
        "source": {"name": "Fixture", "record_url": "https://example.invalid/training-fixture"},
        "ai_uses": [{
            "purpose": "training", "role": "feature",
            "qualification": "documented_validated",
            "context": "Synthetic group-split check; source groups and use restrictions are stored separately.",
            **changes,
        }],
    }
    records["dataset"] = [asset]
    if with_evidence:
        for index, (parts, value) in enumerate(original.leaves(asset)):
            if parts in (("id",), ("schema_version",)):
                continue
            pointer = original.encode_pointer(parts)
            records["evidence"].append({
                "id": f"synthetic-claim-{index}", "schema_version": "0.1.0",
                "target": {"record_type": "dataset", "record_id": asset["id"], "pointer": pointer},
                "state": "verified", "basis": "source_statement",
                "raw": value, "normalized": value,
                "reviewed_at": "2026-12-10T00:00:00Z", "reviewer": "Synthetic fixture",
                "sources": [{
                    "url": "https://example.invalid/training-fixture", "version": "synthetic",
                    "source_kind": "repository_metadata", "retrieved_at": "2026-12-10T00:00:00Z",
                    "locator": {"kind": "json_pointer", "value": pointer}, "excerpt": str(value),
                }],
            })
    return {"profile": profile, "records": records}


def verify_cases(validator, version):
    cases = [
        ("internal_training_proposal", "internal", {"qualification": "proposed"}, False, []),
        ("evidence_backed_training_metadata", "release", {}, True, []),
        ("release_rejects_proposals_even_if_quoted", "release", {"qualification": "proposed"}, True, ["proposed_ai_use"]),
        ("release_requires_evidence_at_use_fields", "release", {}, False, ["missing_evidence"]),
        ("invalid_training_role", "internal", {"role": "agreement"}, False, ["schema"]),
        ("empty_scientific_context", "internal", {"context": ""}, False, ["schema"]),
    ]
    observed = {}
    for case, profile, changes, evidence, expected in cases:
        diagnostics = validator.validate(fixture(version, profile, changes, evidence))
        codes = sorted({row["code"] for row in diagnostics})
        if codes != expected:
            raise ValueError(f"{version}/{case}: expected {expected}, observed {codes}")
        if case == "release_requires_evidence_at_use_fields":
            if not any("/ai_uses/0/qualification" in row["location"] for row in diagnostics):
                raise ValueError(f"{version}: the qualification must be tied to evidence")
        observed[case] = codes
    return observed


def verify():
    editions = {
        "0.1.0": original.BundleValidator(PHASE / "phase07a_v0.1.0"),
        "0.2.0-m1": M1Validator(),
    }
    original_use, m1_use = (v.schemas["dataset"]["properties"]["ai_uses"] for v in editions.values())
    if original_use != m1_use:
        raise ValueError("The common AI use contract differs between editions")
    checks = {version: verify_cases(validator, version) for version, validator in editions.items()}
    return {"common_property_contract": True, "synthetic_checks": sum(map(len, checks.values())),
            "checks": checks, "real_training_runs": 0, "task_or_asset_authorizations": 0}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
