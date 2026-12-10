#!/usr/bin/env python3
"""Replay synthetic Phase 11 Q07 file lineage checks."""

import json
import re
import sys
from copy import deepcopy
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256


BASELINE = "aae7ddccefa09fd6509d5b6799dbdd9d2fda89bb"


def file_key(file):
    return file["asset_id"], file["release_id"], file["file_id"]


def check_lineage(files, activities):
    registry = {}
    dependencies = {}
    errors = set()
    for file in files:
        key = file_key(file)
        if key in registry:
            errors.add("duplicate_file_identity")
        registry[key] = file
        checksum = file.get("sha256")
        if not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum):
            errors.add("invalid_registered_hash")

    for activity in activities:
        output = file_key(activity["output"])
        if output not in registry:
            errors.add("unregistered_output")
            continue
        if registry[output]["kind"] == "raw":
            errors.add("raw_file_has_producer")
        if output in dependencies:
            errors.add("multiple_output_producers")
        inputs = dependencies.setdefault(output, set())
        if not activity["inputs"]:
            errors.add("no_activity_inputs")
        for reference in activity["inputs"]:
            key = file_key(reference)
            expected = reference.get("sha256")
            if not expected:
                errors.add("missing_input_hash")
            if key not in registry:
                errors.add("unregistered_input_release_file")
                continue
            if expected and expected != registry[key].get("sha256"):
                errors.add("input_hash_mismatch")
            inputs.add(key)

    for key, file in registry.items():
        if file["kind"] == "derived" and key not in dependencies:
            errors.add("derived_file_without_producer")
    try:
        tuple(TopologicalSorter(dependencies).static_order())
    except CycleError:
        errors.add("lineage_cycle")
    return sorted(errors)


def fixture_hash(text):
    return sha256(text.encode("utf-8")).hexdigest()


def fixture():
    raw_v1 = {
        "asset_id": "synthetic-land-observations",
        "release_id": "r1",
        "file_id": "observations.csv",
        "kind": "raw",
        "sha256": fixture_hash("site,count\nA,5\n"),
    }
    raw_v2 = {**raw_v1, "release_id": "r2", "sha256": fixture_hash("site,count\nA,7\n")}
    table = {
        "asset_id": "synthetic-analysis",
        "release_id": "r2",
        "file_id": "normalized.csv",
        "kind": "derived",
        "sha256": fixture_hash("site,count\nA,7.0\n"),
    }
    features = {
        **table,
        "file_id": "features.csv",
        "sha256": fixture_hash("site,any_observations\nA,1\n"),
    }
    return {
        "files": [raw_v1, raw_v2, table, features],
        "activities": [
            {"output": table, "inputs": [dict(raw_v2)]},
            {"output": features, "inputs": [dict(table)]},
        ],
    }


def run_cases(base):
    cases = [
        ("exact_version_hash_in_two_step_dag", (), []),
        ("existing_release_with_other_release_hash", ("input", "release_id", "r1"), ["input_hash_mismatch"]),
        ("release_not_in_registry", ("input", "release_id", "r3"), ["unregistered_input_release_file"]),
        ("input_has_no_frozen_hash", ("input", "sha256", ""), ["missing_input_hash"]),
        ("declared_hash_cannot_stand_in_for_registry", ("input", "sha256", "0" * 64), ["input_hash_mismatch"]),
        ("missing_raw_input_dependency", ("inputs", []), ["no_activity_inputs"]),
        ("mutual_dependency_between_outputs", ("inputs", [base["files"][3]]), ["lineage_cycle"]),
        ("input_is_unproduced_derived_file", ("drop_producer",), ["derived_file_without_producer"]),
        ("ambiguous_producer", ("duplicate_producer",), ["multiple_output_producers"]),
    ]
    results = []
    for case_id, change, expected in cases:
        manifest = deepcopy(base)
        activities = manifest["activities"]
        match change:
            case ("input", field, value):
                activities[0]["inputs"][0][field] = value
            case ("inputs", references):
                activities[0]["inputs"] = references
            case ("drop_producer",):
                activities.pop(0)
            case ("duplicate_producer",):
                activities.append(activities[0])
        observed = check_lineage(**manifest)
        results.append({"id": case_id, "expected": expected, "observed": observed, "passed": expected == observed})
    return results


def main():
    results = run_cases(fixture())
    passed = sum(row["passed"] for row in results)
    print(json.dumps({
        "baseline": BASELINE,
        "rule": "P11-Q07",
        "evidence_scope": "synthetic_fixture_only",
        "passed": passed,
        "total": len(results),
        "cases": results,
    }, indent=2))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
