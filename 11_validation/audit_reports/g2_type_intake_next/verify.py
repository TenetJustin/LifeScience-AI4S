"""Check three candidate type dispositions without mutating the DREQ registry."""

import csv
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def route(scope):
    if scope["subject"] == "traceable_evidence_relation":
        return "review_as_evidence_relation"
    if not scope["fixed_release_documented"]:
        return "hold_release_unbound"
    if scope["subject"] == "paired_physical_observation":
        if scope["same_sample_pair_confirmed"] is not True:
            return "hold_pair_unverified"
        if scope["both_roles_directly_observed"] is not True:
            return "hold_derived_or_unverified_role"
    elif scope["subject"] != "direct_composition_observation":
        return "hold_unknown_scientific_unit"
    if scope["observation_schema_documented"] is not True:
        return "hold_observation_missing"
    return "ready_for_independent_type_review"


def run_checks():
    with (REPO / "01_research/phase_05/specialist_batch21/adjudications.psv").open(encoding="utf-8", newline="") as file:
        existing = {row["demand_id"]: row for row in csv.DictReader(file, delimiter="|")}
    review = json.loads((HERE / "review.json").read_text(encoding="utf-8"))
    receipts = json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
    indexed = {item["id"]: item for item in receipts if item["http_status"] == 200}
    head = indexed["FDC-HEAD"]
    distribution = indexed["FDC-DISTRIBUTION"]["observed"]
    if (not head["url"].endswith("/" + distribution["file"]) or head["method"] != "HEAD"
            or not head["observed"]["declared_content_length"] or head["observed"]["body_read"]
            or head["observed"]["observed_sha256_of_file"] is not None):
        raise ValueError("the HEAD receipt does not match the documented distribution scope")
    states = {}
    for case in review["candidates"]:
        demand = case["demand_id"]
        if (demand in states or existing[demand]["type_disposition"] != case["inherited_disposition"]
                or not set(case["source_ids"]) <= indexed.keys() or not case["source_ids"]):
            raise ValueError(f"{demand}: candidate scope or receipt cannot be reconciled")
        outcome = route(case["scientific_scope"])
        if outcome != case["status"]:
            raise ValueError(f"{demand}: {outcome}")
        states[demand] = outcome
    if len(states) != 3 or review["formal_admissions"] != 0 or review["gate"] != "open":
        raise ValueError("candidate states only")
    complete = {"subject": "paired_physical_observation", "fixed_release_documented": True,
                "same_sample_pair_confirmed": True, "both_roles_directly_observed": True,
                "observation_schema_documented": True}
    tests = {
        "catalogue_without_fixed_release": ({"fixed_release_documented": False}, "hold_release_unbound"),
        "same_food_name_without_pairing": ({"same_sample_pair_confirmed": False}, "hold_pair_unverified"),
        "estimated_post_state_not_measured": ({"both_roles_directly_observed": False},
                                             "hold_derived_or_unverified_role"),
        "paired_fixture_documented": ({}, "ready_for_independent_type_review"),
    }
    results = {}
    for name, (change, expected) in tests.items():
        result = route({**complete, **change})
        if result != expected:
            raise ValueError(f"{name}: {result}")
        results[name] = result
    return {"real_candidate_reviews": states, "checked_synthetic_cases": results,
            "formal_type_admissions": 0, "formal_asset_admissions": 0, "g2": "open"}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
