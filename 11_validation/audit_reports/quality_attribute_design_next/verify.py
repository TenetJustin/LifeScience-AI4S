"""Replay the quality and credibility property design against both metadata editions."""

import json
import sys
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[2] / "01_research/phase_07a"
sys.path.insert(0, str(PHASE / "m1"))
from validate import M1Validator, original


MEASUREMENT = {
    "metric": "coverage proportion", "scope": "synthetic release and declared season",
    "method": "observed units divided by eligible units for the same season and scope",
    "value": {"value": 0.8, "unit": "1", "unit_system": "UCUM"},
    "interval": {"lower": 0.7, "upper": 0.9, "unit": "1", "kind": "confidence", "level": 0.95},
}
LIMITATION = {
    "metric": "coverage limitation", "scope": "synthetic release, earlier season",
    "method": "scope review", "description": "No eligible observations were documented for this season.",
}


def fixture(version):
    records = {kind: [] for kind in original.SCHEMA_TYPES}
    records["dataset"].append({
        "id": "synthetic-quality-example", "schema_version": version,
        "title": "Synthetic assessment fixture", "asset_kind": "dataset",
        "identifiers": [{"scheme": "repository_key", "value": "quality-fixture", "scope": "record", "authority": "Fixture"}],
        "source": {"name": "Fixture", "record_url": "https://example.invalid/quality-fixture"},
        "quality": [deepcopy(MEASUREMENT), dict(LIMITATION)],
    })
    return {"profile": "internal", "records": records}


def list_cases(validator, version):
    checks = {}
    base = fixture(version)
    cases = [
        ("quantitative_assessment_and_qualification", [], {}),
        ("quality_without_scope", ["schema"], {"scope": None}),
        ("quality_requires_a_method", ["schema"], {"method": None}),
        ("confidence_interval_reversed", ["interval_order"], {"interval": {**MEASUREMENT["interval"], "lower": 1}}),
        ("interval_kind_is_controlled", ["schema"], {"interval": {**MEASUREMENT["interval"], "kind": "some-certainty"}}),
        ("release_requires_evidence_for_quality_fields", ["missing_evidence"], {}),
    ]
    for name, expected, changes in cases:
        bundle = deepcopy(base)
        quality = bundle["records"]["dataset"][0]["quality"][0]
        for key, value in changes.items():
            if value is None:
                del quality[key]
            else:
                quality[key] = value
        if name == "release_requires_evidence_for_quality_fields":
            bundle["profile"] = "release"
        diagnostics = validator.validate(bundle)
        codes = sorted({row["code"] for row in diagnostics})
        if codes != expected:
            raise ValueError(f"{version}/{name}: expected {expected}, observed {codes}")
        if name == "release_requires_evidence_for_quality_fields":
            if not any("/quality/0/value/value" in row["location"] for row in diagnostics):
                raise ValueError(f"{version}: a released quality measurement needs field-level evidence")
        checks[name] = codes
    return checks


def verify():
    historical = original.BundleValidator(PHASE / "phase07a_v0.1.0")
    current = M1Validator()
    a, b = (validator.schemas["dataset"]["$defs"]["assessment"] for validator in (historical, current))
    if a != b or set(a["required"]) != {"metric", "scope", "method"}:
        raise ValueError("The two editions disagree on the quality assessment's common contract")
    results = {
        version: list_cases(validator, version)
        for version, validator in [("0.1.0", historical), ("0.2.0-m1", current)]
    }
    return {"quality_contracts_match": True, "synthetic_checks": sum(map(len, results.values())),
            "checks": results, "real_data_quality_assessments": 0, "gate_approval": None}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
