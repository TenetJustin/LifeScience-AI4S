#!/usr/bin/env python3
"""Replay the Phase 07.04 common asset contract against both schema versions."""

import json
import sys
from copy import deepcopy
from hashlib import sha256
from pathlib import Path


BASELINE = "8022d4da6bb323c375c28c67998388efd4069b7b"
ROOT = Path(__file__).resolve().parents[3]
PHASE = ROOT / "01_research/phase_07a"
ORIGINAL = PHASE / "phase07a_v0.1.0"
M1 = PHASE / "m1"
REQUIRED = {"id", "schema_version", "title", "asset_kind", "identifiers", "source"}
ASSET_KINDS = {"dataset", "collection", "database", "benchmark", "data_product"}
CLASSIFICATION_FIELDS = {
    "classification", "classification_candidates", "classification_history", "classification_references",
}


def bundle(asset, profile, record_types):
    records = {kind: [] for kind in record_types}
    records["dataset"].append(asset)
    return {"profile": profile, "records": records}


def minimal_asset(version, kind):
    return {
        "id": f"example-{kind.replace('_', '-')}",
        "schema_version": version,
        "title": f"Synthetic {kind} fixture",
        "asset_kind": kind,
        "identifiers": [{
            "scheme": "repository_key", "value": kind, "scope": "record", "authority": "synthetic-test",
        }],
        "source": {"name": "Synthetic registry", "record_url": f"https://example.invalid/records/{kind}"},
    }


def validate_cases(validator, version, record_types):
    cases = [
        (f"minimal_{kind}", minimal_asset(version, kind), "internal", [])
        for kind in sorted(ASSET_KINDS)
    ]
    asset = minimal_asset(version, "dataset")
    for field in sorted(REQUIRED):
        sample = {key: value for key, value in asset.items() if key != field}
        cases.append((f"missing_{field}", sample, "internal", ["schema"]))

    cases.extend([
        ("asset_kind_is_controlled", {**asset, "asset_kind": "spreadsheet"}, "internal", ["schema"]),
        ("identifiers_cannot_be_empty", {**asset, "identifiers": []}, "internal", ["schema"]),
        ("source_needs_record_url", {**asset, "source": {"name": "Synthetic registry"}}, "internal", ["schema"]),
        ("version_label_is_edition_specific", {**asset, "schema_version": "1.0.1-public"}, "internal", ["schema"]),
        ("release_requires_non_admin_field_evidence", asset, "release", ["missing_evidence"]),
    ])
    results = []
    for name, record, profile, expected in cases:
        issues = validator.validate(bundle(deepcopy(record), profile, record_types))
        observed = sorted({issue["code"] for issue in issues})
        results.append({"case": name, "expected": expected, "observed": observed, "passed": observed == expected})
    return results


def main():
    sys.path.insert(0, str(M1))
    from validate import M1Validator, original

    dictionary_path = ORIGINAL / "common_metadata_dictionary.json"
    archive = original.load_json(PHASE / "history/archive_provenance.json")
    versions = original.load_json(M1 / "metadata-version.json")
    dictionary = original.load_json(dictionary_path)
    base_path = ORIGINAL / "dataset.schema.json"
    m1_path = M1 / "dataset.schema.json"
    base_schema = original.load_json(base_path)
    m1_schema = original.load_json(m1_path)
    root_fields = {
        item["pointer_pattern"][1:]: item for item in dictionary["fields"]
        if item["record_type"] == "dataset" and item["pointer_pattern"].count("/") == 1
    }
    base_props, m1_props = base_schema["properties"], m1_schema["properties"]
    common = set(base_props) - CLASSIFICATION_FIELDS
    checks = {
        "archive_labels_match_metadata_version_record": (
            archive["original_research_version"], archive["historical_archive_version"],
            archive["public_repository_edition"],
        ) == (versions["original_study"], versions["historical_archive"], versions["public_repository_edition"]),
        "schema_research_labels_are_distinct_from_archive_editions": (
            base_props["schema_version"]["const"] == versions["original_study"]
            and m1_props["schema_version"]["const"] == versions["candidate_dataset_schema"]
            and versions["release_status"] == "research_candidate"
        ),
        "common_fields_in_both_schemas_have_same_declarations": (
            set(m1_props) - CLASSIFICATION_FIELDS == common
            and all(base_props[key] == m1_props[key] for key in common - {"schema_version"})
            and base_schema["$defs"] == m1_schema["$defs"]
        ),
        "common_root_attributes_have_dictionary_definitions": (
            common <= root_fields.keys() and all(root_fields[key]["definition"] for key in common)
        ),
        "same_required_root_fields_in_both_versions_and_dictionary": (
            set(base_schema["required"]) == set(m1_schema["required"]) == REQUIRED
            and {key for key, item in root_fields.items() if item["required_in_parent"]} == REQUIRED
            and set(dictionary["root_rules"]["dataset"]["required"]) == REQUIRED
        ),
        "asset_kinds_are_consistent": (
            set(root_fields["asset_kind"]["enum"]) == set(base_props["asset_kind"]["enum"]) == ASSET_KINDS
        ),
    }
    validators = {
        versions["original_study"]: original.BundleValidator(ORIGINAL),
        versions["candidate_dataset_schema"]: M1Validator(),
    }
    cases = {
        version: validate_cases(validator, version, original.SCHEMA_TYPES)
        for version, validator in validators.items()
    }
    totals = {"passed": sum(row["passed"] for values in cases.values() for row in values),
              "total": sum(len(values) for values in cases.values())}
    changed_fields = {
        "classification": {"v0.1.0_dictionary": root_fields["classification"]["type"],
                           "m1_schema": m1_props["classification"]["type"]},
        "m1_classification_fields_absent_in_v0.1.0_dictionary": sorted((CLASSIFICATION_FIELDS & m1_props.keys()) - root_fields.keys()),
    }
    result = {
        "baseline": BASELINE,
        "scope": "design_audit_and_synthetic_metadata_fixtures",
        "versions": versions,
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
                         for path in (base_path, m1_path, dictionary_path)},
        "required_root_fields": sorted(REQUIRED),
        "shared_root_fields": sorted(common),
        "checks": checks,
        "cases": cases,
        "summary": totals,
        "separate_07_14_gap": changed_fields,
        "g2": "open",
        "g3": "open",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if all(checks.values()) and totals["passed"] == totals["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
