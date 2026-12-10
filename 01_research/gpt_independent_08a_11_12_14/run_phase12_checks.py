#!/usr/bin/env python3
"""Exercise Phase 12 checks on the accompanying synthetic fixture manifest."""

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import sys


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("Timestamp must include its offset")
    return parsed


def split_errors(rows, group_fields, connected_pairs):
    errors = set()
    for field in [*group_fields, "sha256"]:
        groups = {}
        for row in rows.values():
            value = row.get(field)
            if not value:
                errors.add("missing_group_key")
                continue
            splits = groups.setdefault(value, set())
            splits.add(row["split"])
        if any(len(splits) > 1 for splits in groups.values()):
            errors.add("exact_duplicate_cross_split" if field == "sha256" else "group_cross_split")

    for left, right in connected_pairs:
        if left not in rows or right not in rows:
            errors.add("unknown_lineage_endpoint")
        elif rows[left]["split"] != rows[right]["split"]:
            errors.add("lineage_cross_split")
    return errors


def alignment_errors(pairs, rows, time_tolerance_s):
    errors = set()
    left_counts = Counter(pair["left"] for pair in pairs)
    right_counts = Counter(pair["right"] for pair in pairs)
    if max((*left_counts.values(), *right_counts.values()), default=0) > 1:
        errors.add("one_to_one_violation")

    for pair in pairs:
        left, right = rows.get(pair["left"]), rows.get(pair["right"])
        if left is None or right is None:
            errors.add("unknown_alignment_endpoint")
            continue
        if left["split"] != right["split"]:
            errors.add("alignment_cross_split")
        if not pair.get("key_evidence") or not left.get("specimen") or not right.get("specimen"):
            errors.add("missing_alignment_key")
        elif (left["specimen"], left["scope"]) != (right["specimen"], right["scope"]):
            errors.add("specimen_scope_mismatch")
        elapsed = abs(timestamp(left["acquired_at"]) - timestamp(right["acquired_at"]))
        if elapsed.total_seconds() > time_tolerance_s:
            errors.add("alignment_time_exceeded")
        if left["frame"] != right["frame"] and not pair.get("transform_version"):
            errors.add("missing_transform_version")
    return errors


def evaluate(manifest):
    errors = set()
    rights = manifest["rights"]
    if rights["decision"] != "allow" or rights["conditions_verified"] is not True:
        errors.add("use_not_authorized")
    if not rights.get("decision_evidence"):
        errors.add("missing_rights_evidence")

    rows = {row["id"]: row for row in manifest["records"]}
    if len(rows) != len(manifest["records"]):
        errors.add("duplicate_record_id")
    if any(row["split"] not in {"train", "validation", "test"} for row in rows.values()):
        errors.add("unknown_split")
    errors.update(split_errors(rows, manifest["group_fields"], manifest["connected_pairs"]))
    errors.update(alignment_errors(manifest["alignments"], rows, manifest["time_tolerance_s"]))

    train = {record_id for record_id, row in rows.items() if row["split"] == "train"}
    if any(set(activity["fit_ids"]) - train for activity in manifest["fitted_steps"]):
        errors.add("fit_outside_train")
    for query in manifest["queries"]:
        cutoff = timestamp(query["as_of"])
        if any(timestamp(rows[record_id]["available_at"]) > cutoff for record_id in query["feature_ids"]):
            errors.add("future_feature")
    return sorted(errors)


def test_case(base, case):
    manifest = deepcopy(base)
    for replacement in case["replacements"]:
        *containers, key = replacement["path"]
        target = manifest
        for container in containers:
            target = target[container]
        target[key] = replacement["value"]

    expected = sorted(case["expected_errors"])
    observed = evaluate(manifest)
    return {"id": case["id"], "expected": expected, "observed": observed, "passed": expected == observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=Path(__file__).with_name("phase12-fixtures.json"))
    args = parser.parse_args()
    fixture_bytes = args.fixtures.read_bytes()
    fixtures = json.loads(fixture_bytes)
    results = [test_case(fixtures["base"], case) for case in fixtures["cases"]]
    receipt = {
        "evidence_scope": "synthetic_fixture_only",
        "executed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "fixtures_sha256": sha256(fixture_bytes).hexdigest(),
        "runner_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "passed": sum(case["passed"] for case in results),
        "total": len(results),
        "cases": results,
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if results and all(case["passed"] for case in results) else 1


if __name__ == "__main__":
    sys.exit(main())
