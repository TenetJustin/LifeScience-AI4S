"""Replay pairwise evidence and scope checks without rewriting the baseline type registry."""

import csv
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KINDS = {"conditional_component_of", "partially_overlapping", "distinct", "related", "unresolved", "equivalent"}


def check_pair(pair, registry, amended, receipts):
    left, right = pair["left"], pair["right"]
    if left == right or not {left,right} <= registry.keys() or not {left,right} <= amended:
        raise ValueError("pair endpoints are not distinct reviewed DREQs")
    refs = pair.get("sources", [])
    if not refs or not set(refs) <= receipts.keys() or not pair["observation_boundary"]:
        raise ValueError("pair has no resolvable scope evidence")
    relation = pair["relation"]
    if relation not in KINDS:
        raise ValueError("unknown relationship")
    if relation == "equivalent" and not all(pair.get(k) is True for k in (
        "same_primary_goal", "same_observation_unit", "same_inclusion_and_exclusion", "same_output_role",
    )):
        raise ValueError("equivalence needs all scientific scope checks")
    if pair.get("automatic_merge") is not False:
        raise ValueError("the candidate matrix does not grant conversion")
    return relation


def run_checks():
    phase = ROOT / "01_research/phase_05"
    source = phase / "specialist/registry.jsonl"
    rows = (json.loads(line) for line in source.read_text(encoding="utf-8").splitlines())
    registry = {row["demand_id"]:row for row in rows}
    amended = set()
    for batch in (18,19,20,21):
        with (phase/f"specialist_batch{batch}/adjudications.psv").open(encoding="utf-8", newline="") as db:
            amended.update(
                row["demand_id"] for row in csv.DictReader(db, delimiter="|")
                if row["evidence_state"] == "focused_scope_candidate"
            )
    receipts = {row["id"]:row for row in json.loads((HERE/"source_receipts.json").read_text(encoding="utf-8"))
                if row["http_status"] == 200}
    packet = json.loads((HERE/"overlap_review.json").read_text(encoding="utf-8"))
    if packet["g2"] != "open" or packet["formal_types_merged"] != 0:
        raise ValueError("candidate review contains a formal decision")
    outcomes = {}
    for pair in packet["pairs"]:
        key = tuple(sorted((pair["left"],pair["right"])))
        if key in outcomes:
            raise ValueError("duplicate pair review")
        outcomes[key] = check_pair(pair,registry,amended,receipts)
    first = packet["pairs"][0]
    negatives = [
        ({**first,"relation":"equivalent"}, "equivalence needs all scientific scope checks"),
        ({**first,"right":first["left"]}, "pair endpoints are not distinct reviewed DREQs"),
        ({**first,"sources":[]}, "pair has no resolvable scope evidence"),
        ({**first,"automatic_merge":True}, "the candidate matrix does not grant conversion"),
    ]
    for invalid,expected in negatives:
        try:
            check_pair(invalid,registry,amended,receipts)
        except ValueError as error:
            if str(error) != expected:
                raise
        else:
            raise ValueError("invalid review accepted")
    return {"candidate_pairs_reviewed":len(outcomes),
            "relations": {"/".join(key):outcome for key,outcome in outcomes.items()},
            "rejected_synthetic_cases":[reason for _,reason in negatives],
            "formal_type_merges":0,"g2":"open"}


if __name__ == "__main__":
    print(json.dumps(run_checks(),ensure_ascii=False,indent=2))
