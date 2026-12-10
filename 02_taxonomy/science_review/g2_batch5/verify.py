"""Recheck the offline S16 cases and retained candidate mapping states."""
from collections import Counter
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def adjudicate(case):
    if case["unit"] != "cell":
        return "outside_cell_scope"
    time = case["time_evidence"]
    if not case["independent_scope"]:
        check(time == "same_unit_observation", "unsupported scoped component in fixture")
        return "same_cell_observed_component"
    axes = case["planned_comparison_axes"]
    if axes is None:
        return "hold_unverified_design"
    if axes > 1:
        return "joint_intervention_candidate" if case["separability_supported"] else "hold_factor_attribution"
    if axes == 1:
        check(case["axis_family"] == "non_genetic", "unreviewed factor family")
        return "single_non_genetic_candidate"
    if time == "same_unit_observation":
        return "natural_observed_candidate"
    if time == "inferred_trajectory":
        return "natural_inferred_candidate" if case["inference_evidence_declared"] else "hold_inference_evidence"
    return "hold_dynamic_evidence"


def run():
    review = read(BATCH / "review.json")
    nodes = read(TAXONOMY / "m1" / "candidate_nodes.json")
    check(review["candidate_version"] == nodes["version"] and review["g2"] == nodes["g2"] == "open", "candidate state")
    check(review["formal_acceptance"] is False and review["automatic_conversion"] is False, "formal acceptance state")
    conflicts = read(TAXONOMY / "m1" / "conflict_review.json")["items"]
    conflict = next(row for row in conflicts if row["issue_id"] == review["reviewed_issue"])
    check(conflict["state"] == "proposed_pending_science_review", "S16 state")

    proposals = TAXONOMY / "science_review" / "mapping_proposals.jsonl"
    by_row = {row["row"]: row for row in map(json.loads, proposals.read_text(encoding="utf-8").splitlines())}
    native_crosswalk = read(TAXONOMY / "m1" / "crosswalk.json")["mappings"]
    by_pair = {(row["a_node_id"], row["e_node_id"]): row for row in native_crosswalk}
    node_ids = {node["node_id"] for node in nodes["nodes"]}
    for row in review["candidate_mappings"]:
        original = by_row[row["row"]]
        check(row["pair"] == [original["a"], original["e"]] and set(row["pair"]) <= node_ids, row["row"])
        check(original["proposed_relation"] == row["status"], row["row"])
        check(original["usable_for_automatic_conversion"] is False, row["row"])
        native = by_pair[tuple(row["pair"])]
        expected = ("broader_than", "narrower_than") if row["status"] == "broader_than_candidate" else ("equivalent", "equivalent")
        check((native["a_to_e"], native["e_to_a"]) == expected, row["row"])
    check(by_pair[("A03.02.04", "E01.05.03")]["m1_disposition"] == "new_conditional_proposal", "joint scope proposal")

    sources = read(BATCH / "source_receipts.json")["sources"]
    source_by_id = {row["id"]: row for row in sources if row["used_for_adjudication"]}
    check(len({row["id"] for row in sources}) == len(sources), "unique sources")
    for r in source_by_id.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["scope"] and r["version_or_snapshot"], r["id"])
    check("尚未发布" in source_by_id["WHEAT_CNCB"]["scope"], "preserve release blocker")
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    outcomes = {}
    for case in cases:
        fixture = case["kind"] == "synthetic_boundary_fixture"
        check(bool(case["source_ids"]) != fixture, case["id"])
        check(set(case["source_ids"]) <= source_by_id.keys(), case["id"])
        outcome = adjudicate(case)
        check(outcome == case["expected_outcome"], case["id"])
        outcomes[case["id"]] = outcome
    return {
        "result": "passed_historical_mapping_directions_and_case_replay",
        "baseline": review["baseline"],
        "g2": review["g2"],
        "checked_issue": review["reviewed_issue"],
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "case_outcomes": outcomes,
        "recorded_source_attempts": len(sources),
        "used_source_receipts": len(source_by_id),
        "asset_payloads_fetched": 0,
        "formal_acceptance": review["formal_acceptance"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
