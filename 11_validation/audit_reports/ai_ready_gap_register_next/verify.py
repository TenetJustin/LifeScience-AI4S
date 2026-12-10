"""Verify that local evidence gaps remain scoped and do not imply market absence."""

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def review(packet, pending_ids, root):
    if packet["scope"] != "registered_cases_only" or packet["broader_supply_inference"] != "not_assessed":
        raise ValueError("the registered sample cannot establish general supply")
    outcomes = {}
    for case in packet["cases"]:
        ids = case["dreqs"]
        if case["id"] in outcomes or len(set(ids)) != len(ids) or not set(ids) <= pending_ids:
            raise ValueError("unresolved scope did not match the fixed review")
        if not case["actual_missing_evidence"] or not case["science_use"] or not case["required_future_check"]:
            raise ValueError("scope has no inspectable requirement")
        links = [(root / path).resolve() for path in case["evidence"]]
        if not links or not all(link.is_relative_to(root) and link.is_file() for link in links):
            raise ValueError("unresolved evidence reference")
        outcomes[case["id"]] = case["actual_missing_evidence"]
    return outcomes


def run_checks():
    packet = json.loads((HERE / "registered_gaps.json").read_text(encoding="utf-8"))
    fixed = json.loads((ROOT / packet["pending_snapshot"]).read_text(encoding="utf-8"))
    pending = set(fixed["reviewed_but_pending_demands"])
    outcomes = review(packet, pending, ROOT)
    invalid_examples = [
        ("global_supply_assertion", {**packet, "broader_supply_inference": "globally_absent"}),
        ("unbound_candidate", {**packet, "cases": [{**packet["cases"][0], "dreqs": ["fixture-unregistered"]}]}),
        ("missing_evidence", {**packet, "cases": [{**packet["cases"][0], "evidence": []}]}),
    ]
    rejections = []
    for name, value in invalid_examples:
        try:
            review(value, pending, ROOT)
        except ValueError:
            rejections.append(name)
        else:
            raise ValueError(f"{name}: invalid inference accepted")
    return {"registered_missing_evidence": outcomes, "rejected_examples": rejections,
            "broad_supply_study_executed": False, "real_asset_admissions": 0, "g2": "open", "g3": "open"}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
