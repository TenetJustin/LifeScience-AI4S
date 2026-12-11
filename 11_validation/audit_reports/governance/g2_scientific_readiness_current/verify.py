"""Recompute the current four G2 scientific workstreams from fixed records and recent evidence."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[4]
BASELINE = "26f466fca40191530dc3278aa56ec75e5f17c841"
SCIENCE = "02_taxonomy/science_review"
AUDIT = "11_validation/audit_reports"
PHASE = "01_research/phase_05"


def input_bytes(path, *, fixed=True):
    if fixed:
        return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)
    return (ROOT / path).read_bytes()


def register(inputs, label, path, *, fixed=True, json_lines=False):
    raw = input_bytes(path, fixed=fixed)
    inputs[label] = {"path": path, "sha256": sha256(raw).hexdigest(), "fixed_baseline": fixed}
    return [json.loads(line) for line in raw.splitlines()] if json_lines else json.loads(raw)


def main():
    inputs = {}
    tracker = register(inputs, "task_status", "TASK_TRACKER.json")
    tree = register(inputs, "taxonomy_candidate", "02_taxonomy/m1/candidate_nodes.json")
    trace = register(inputs, "last_level_two_trace", f"{SCIENCE}/level_two_exclusion_trace_next/verification.json")
    paired = register(inputs, "mapping_registry", f"{SCIENCE}/mapping_proposals.jsonl", json_lines=True)
    assets = register(inputs, "pressure_review", "02_taxonomy/m1/stress_review.json")
    formal = register(inputs, "formal_registry", "04_standards/m1/formal_classification_registry.json")
    demand = register(inputs, "dreq_baseline", f"{PHASE}/specialist/registry.jsonl", json_lines=True)
    receipts = register(inputs, "scope_receipt_audit", f"{AUDIT}/g2_scope_receipt_integrity_next/verification.json", fixed=False)
    field_case = register(inputs, "positive_wildlife_scope", f"{SCIENCE}/g2_batch54/verification.json", fixed=False)
    identity = register(inputs, "benchmark_release_audit", f"{AUDIT}/g2_asset_identity_batch50/verification.json", fixed=False)
    assert tracker["gates"]["G1"] == "passed_dual_track"
    assert all(tracker["gates"][f"G{i}"] == "open" for i in range(2, 6))
    assert tree["g2"] == trace["g2"] == receipts["g2"] == "open"
    open_level_two = sum(node["node_id"].count(".") == 1 and node.get("scientific_containment_status") == "open_boundary_conflict"
                         for node in tree["nodes"])
    assert open_level_two == trace["open_nodes"] == trace["direct_role_or_exclusion_review_count"] == 20
    assert not formal["publications"]
    assert {row["admission"] for row in demand} == {"candidate_only"}
    assert not any(row["exact_match_authorized"] or row["usable_for_automatic_conversion"] for row in paired)
    counts = Counter(row["proposed_relation"] or "unassigned" for row in paired)
    assert len(demand) == receipts["baseline_demands"] == 698
    assert len(assets["cases"]) == 29
    scope = receipts["scope_counts"]
    result = {
        "baseline": BASELINE,
        "closed_gate": None,
        "gate_states": tracker["gates"],
        "workstreams": {
            "M1-SCI-01": {"candidate_nodes": len(tree["nodes"]), "open_level_two": open_level_two,
                          "locally_referenced": trace["direct_role_or_exclusion_review_count"],
                          "new_positive_scope_receipt": field_case.get("result") or field_case.get("status"), "formal": "not_approved"},
            "M1-SCI-02": {"proposed_mappings": len(paired), "relations": dict(sorted(counts.items())),
                          "automatic_conversion_authorized": 0, "formal": "not_approved"},
            "M1-SCI-03": {"historical_pressure_cases": len(assets["cases"]), "latest_receipt_present": bool(identity),
                          "formal_publications": len(formal["publications"]), "formal": "not_approved"},
            "M1-SCI-04": {"baseline_demands": len(demand), "scope": scope,
                          "formal_types_admitted": 0, "formal": "not_approved"},
        },
        "project_task_count": len(tracker["tasks"]),
        "project_tasks_completed": sum(task["status"] == "completed" for task in tracker["tasks"]),
        "inputs": inputs,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
