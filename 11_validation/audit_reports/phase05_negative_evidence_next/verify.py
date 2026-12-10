"""Replay scientific evidence distinctions using previously verified sources and synthetic records."""

import json
import math
import re
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
POLICY = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((DIRECTORY / "fixtures.json").read_text(encoding="utf-8"))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


@cache
def baseline_json(path):
    relative = Path(path)
    require(not relative.is_absolute() and ".." not in relative.parts, path)
    return json.loads(subprocess.check_output(
        ["git", "show", f"{POLICY['baseline']}:{path}"], cwd=ROOT,
    ))


def at(document, pointer):
    for part in pointer:
        document = document[part]
    return document


def verify_sources():
    source_ids = set()
    anchors = 0
    for row in POLICY["sources"]:
        document = baseline_json(POLICY["artifacts"][row["artifact"]])
        receipt = at(document, row["receipt_path"])
        public_url = (receipt.get("effective_url") or receipt.get("response_url") or receipt.get("url"))
        require(receipt[row["status_field"]] == 200 and public_url == row["url"], row["id"])
        require(re.fullmatch(r"[0-9a-f]{64}", receipt[row["sha256_field"]]), f"{row['id']}: source hash")
        require(row["claim_scope"] and row["id"] not in source_ids, row["id"])
        source_ids.add(row["id"])
        for pointer, value in row["anchor_checks"]:
            require(at(document, pointer) == value, f"{row['id']}: documented locator")
            anchors += 1
    return {"prior_source_receipts": len(source_ids), "source_locators_replayed": anchors}


def finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def classify_direct(activity, observation):
    state = observation["state"]
    if activity != "complete":
        if state not in ("absent_record", "undetermined"):
            return "conflicting_record"
        if activity == "unknown":
            return "observation_pending"
        return activity

    if state in ("explicit_non_detection", "inferred_non_detection"):
        marker = "status_ref" if state == "explicit_non_detection" else "inference_ref"
        if (observation.get("unit_id") and observation.get("scope") and
                observation.get("effort_ref") and observation.get(marker) and
                observation.get("fully_reported") is True and observation.get("target_confirmed") is True):
            return "scoped_non_detection"
        return "non_detection_pending"

    if state == "below_limit":
        limit = observation.get("threshold") or {}
        if (limit.get("kind") in ("LOD", "LOQ") and finite_number(limit.get("exact_bound")) and
                limit.get("relation") == "<" and observation.get("unit") and
                limit.get("unit") == observation["unit"] and limit.get("source_ref")):
            return "left_censored"
        return "threshold_pending"

    if state == "quantified":
        value = observation.get("raw_value")
        if not finite_number(value) or not observation.get("unit") or not observation.get("numeric_role_ref"):
            return "quantity_pending"
        return "quantified_zero" if value == 0 else "quantified"

    return "not_recorded" if state == "absent_record" else "observation_pending"


def classify_derived(derived):
    if derived is None:
        return "none"
    roles = {
        "model_uncertainty": ("source_ref", "unit_scope", "identity", "definition"),
        "published_proxy": ("source_ref", "unit_scope", "identity", "definition", "target_outcome"),
        "weighted_aggregate": ("source_ref", "unit_scope", "identity", "definition", "weight_ref"),
    }
    kind = derived["kind"]
    required = roles.get(kind)
    return kind if required and all(derived.get(field) for field in required) else "pending"


def evaluate(case):
    observation = case["observation"]
    derived = case.get("derived")
    direct_status = classify_direct(case["activity"], observation)
    derived_status = classify_derived(derived)
    threshold = observation.get("threshold") if direct_status == "left_censored" else None
    value = observation.get("raw_value")
    quantified = direct_status in ("quantified", "quantified_zero")
    return {
        "id": case["id"],
        "reported_observation_role": observation["state"],
        "direct_status": direct_status,
        "derived_status": derived_status,
        "original_value": value,
        "reported_unit": observation.get("unit"),
        "normalized_value": value if quantified else None,
        "censor_bound": threshold["exact_bound"] if threshold else None,
        "censor_kind": threshold["kind"] if threshold else None,
        "censor_relation": threshold["relation"] if threshold else None,
        "scope_eligible_non_detection": direct_status == "scoped_non_detection",
        "reported_individual_denominator": derived.get("person_denominator") if derived else None,
    }


def verify_fixtures():
    results = []
    for case in FIXTURES["cases"]:
        require(case["activity"] in POLICY["record_layers"]["activity"] and
                case["observation"]["state"] in POLICY["record_layers"]["observation"], case["id"])
        result = evaluate(case)
        require([result["direct_status"], result["derived_status"]] == case["expected"], case["id"])
        for expectation, output in (("expected_normalized_value", "normalized_value"),
                                    ("expected_bound", "censor_bound")):
            if expectation in case:
                require(result[output] == case[expectation], f"{case['id']}: {output}")
        if result["direct_status"] not in ("quantified", "quantified_zero"):
            require(result["normalized_value"] is None, f"{case['id']}: do not impute")
        results.append(result)
    require(len({row["id"] for row in results}) == len(results), "distinct synthetic fixture IDs")
    return {
        "synthetic_cases_passed": len(results),
        "direct_status_counts": Counter(row["direct_status"] for row in results),
        "derived_status_counts": Counter(row["derived_status"] for row in results),
        "synthetic_scoped_non_detections": sum(row["scope_eligible_non_detection"] for row in results),
        "cases": results,
    }


def main():
    tracker = baseline_json("TASK_TRACKER.json")
    task = next(row for row in tracker["tasks"] if row["id"] == POLICY["task"])
    require(task["status"] == "planned" and tracker["gates"]["G2"] == "open",
            "fixed task and gate baseline")
    require(not POLICY["implicit_zero_for_missing_allowed"] and
            not POLICY["formal_data_type_or_classification_assigned"], "task scope")
    receipt = {
        "baseline": POLICY["baseline"], "task": POLICY["task"],
        "recommendation": POLICY["recommendation"],
        "source_checks": verify_sources(), "fixture_checks": verify_fixtures(),
        "scope_counts": POLICY["scoped_registry_counts"],
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
