#!/usr/bin/env python3
"""Reproducible evidence states for AI task and resource matching research."""
from pathlib import Path
import json


DIMENSIONS = (
    "release", "semantic", "independent_reference",
    "purpose_split", "rights_for_stage", "payload_validation",
)
SCIENTIFIC_DIMENSIONS = {"semantic", "independent_reference", "purpose_split"}
STATES = {"matched", "mismatched", "unknown", "not_applicable"}
REQUIRED_DIMENSIONS = {"release", "semantic", "rights_for_stage"}
STAGE_DIMENSIONS = {
    "catalogue": set(),
    "training": {"purpose_split", "payload_validation"},
    "evaluation": {"independent_reference", "purpose_split", "payload_validation"},
}


def review_match(case):
    facts = {dimension: case[dimension] for dimension in DIMENSIONS}
    if not set(facts.values()) <= STATES:
        raise ValueError("Unsupported evidence state")
    stage = case.get("stage")
    if stage not in STAGE_DIMENSIONS:
        raise ValueError("The scientific use needs a supported stage")
    required = REQUIRED_DIMENSIONS | STAGE_DIMENSIONS[stage]
    if any(facts[dimension] == "not_applicable" for dimension in required):
        raise ValueError("Required evidence cannot be declared inapplicable for this stage")

    failed = [dimension for dimension, value in facts.items() if value == "mismatched"]
    unknown = [dimension for dimension, value in facts.items() if value == "unknown"]
    if SCIENTIFIC_DIMENSIONS.intersection(failed):
        candidate = "scientific_mismatch"
    elif facts["release"] != "matched" or facts["semantic"] != "matched":
        candidate = "identity_or_semantics_pending"
    else:
        candidate = "documented_candidate"

    if failed:
        review = "blocked_by_recorded_conflict"
    elif unknown:
        review = "pending_evidence"
    else:
        review = "ready_for_separate_admission_review"
    return {
        "case_id": case["id"], "candidate": candidate, "admission_review": review,
        "failed_dimensions": failed, "unverified_dimensions": unknown,
        "issues_actual_admission": False,
    }


def main():
    casefile = Path(__file__).with_name("matching_cases.json")
    package = json.loads(casefile.read_text())
    results = [review_match(case) for case in package["cases"]]
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
