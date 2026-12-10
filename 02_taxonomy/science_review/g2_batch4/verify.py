"""Recheck G2 batch 4 against the versioned candidate and stored evidence receipts."""
from collections import Counter
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
ROOT = BATCH.parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def route(case):
    if not case["independent_scope"]:
        return ["hold_for_asset_boundary"]
    unit = case["observation_unit"]
    if unit == "patient_clinical_outcome":
        return ["clinical_scope_review"]
    if unit == "tissue_construct":
        return ["A09.04.02", "E05.03.01.02"]
    check(unit == "engineered_cell", case["id"])
    if case["production_or_metabolic_aim"]:
        return ["A09.03.02", "E05.02.02.02"]
    return ["A09.04.01", "E05.02.03"]


def run():
    review = read(BATCH / "review.json")
    sources = read(BATCH / "source_receipts.json")["sources"]
    local = ROOT / "02_taxonomy" / "m1"
    taxonomy = read(local / "candidate_nodes.json")
    by_id = {row["node_id"]: row for row in taxonomy["nodes"]}
    source_index = {row["id"]: row for row in sources if row["used_for_adjudication"]}
    check(review["candidate_version"] == taxonomy["version"], "candidate version")
    check(review["g2"] == taxonomy["g2"] == "open", "gate")

    containment, mapping = review["issues"]
    legacy, target = containment["legacy_path"], containment["candidate_path"]
    history = read(local / "node_history.json")
    move = [row for row in history["historical_paths"] if row["old_node_id"] == legacy]
    check(history["formal_migration"] is False, "formal migration")
    check(len(move) == 1 and move[0]["action"] == "reparented", "migration record")
    check([row["node_id"] for row in move[0]["targets"]] == [target], "migration target")
    check(legacy not in by_id and by_id[target]["parent_id"] == containment["new_parent"], "new parent")
    check(by_id["E05.03.01"]["child_ids"] == ["E05.03.01.02"], "remaining organization branch")
    check(by_id["E05.03.01"]["parent_id"] == containment["old_ancestor"], "old branch remains")
    m1_rows = read(local / "crosswalk.json")["mappings"]
    linked = [row for row in m1_rows if (row["a_node_id"], row["e_node_id"]) == (
        mapping["mapping_a"], mapping["mapping_e"]
    )]
    check(len(linked) == 1 and linked[0]["m1_disposition"] == "conditional_after_reparent", "candidate relation")
    check(mapping["decision"] == "conditional_same_scope" and mapping["automatic_conversion"] is False, "automation")
    clarification = review["candidate_clarification"]
    check(by_id[clarification["node_id"]]["parent_id"] == clarification["depends_on_parent"], "A parent stays")

    registry = read(ROOT / "07_evidence" / "evidence_registry.json")
    existing = next(row for row in registry["evidence"] if row["id"] == "NSFC-C-03")
    check(source_index["nsfc_c03"]["sha256"] == existing["source_sha256"], "NSFC original bytes")
    check(len({row["id"] for row in sources}) == len(sources), "duplicate source")
    for row in source_index.values():
        check(row["status"] == 200 and row["bytes"] > 0, row["id"])
        check(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) and row["locator"] and row["version"], row["id"])
    for issue in review["issues"]:
        check(set(issue["sources"]) <= source_index.keys(), issue["reference"])

    result = Counter()
    for case in review["cases"]:
        check(set(case["source_ids"]) <= source_index.keys(), case["id"])
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), case["id"])
        check(route(case) == case["expected_route"], case["id"])
        check(all(token in by_id for token in case["expected_route"] if re.match(r"^[AE]\d", token)), case["id"])
        result[case["kind"]] += 1
    return {
        "result": "passed_structure_receipts_and_case_logic",
        "baseline": review["baseline"],
        "issues": [row["reference"] for row in review["issues"]],
        "cases_by_kind": dict(result),
        "successful_used_receipts": len(source_index),
        "source_attempts_recorded": len(sources),
        "automatic_conversion": False,
        "formal_classification_accepted": 0,
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
