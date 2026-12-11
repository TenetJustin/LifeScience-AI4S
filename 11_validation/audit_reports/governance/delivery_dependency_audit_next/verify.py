"""Reproduce the dependency graph checks and read the current delivery prerequisites."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[4]
BASELINE = "189c36aead0c1144cc37990d8d80852997cb765a"
CHECKER = Path("09_scripts/validators/verify.py")
TRACKER = Path("TASK_TRACKER.json")
ROADMAP = Path("08_governance/DELIVERY_ROADMAP.md")
PLAN = Path("MASTER_PLAN.md")


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def validate(checker, model, plan, local):
    namespace = checker["check_project"].__globals__
    namespace["ROOT"] = local
    # Test graph behavior only. The repository validator separately checks artifact paths and evidence.
    namespace["inside"] = lambda path: path
    local.joinpath(TRACKER).write_text(json.dumps(model), encoding="utf-8")
    local.joinpath(PLAN).write_bytes(plan)
    evidence = {item for task in model["tasks"] for item in task["evidence_ids"]} | {"P03-G1-CONFIRMATION"}
    try:
        count = checker["check_project"](evidence, set())
    except ValueError as error:
        return {"passed": False, "diagnostic": str(error)}
    return {"passed": True, "task_count": count}


def fixtures(tracker, plan, old_script, new_script):
    rows = []
    with TemporaryDirectory(prefix="ai4s-delivery-deps-") as relative:
        local = Path(relative)
        archive = local / "previous" / CHECKER
        archive.parent.mkdir(parents=True)
        archive.write_bytes(old_script)
        baseline = runpy.run_path(str(archive))
        candidate = local / "candidate" / CHECKER
        candidate.parent.mkdir(parents=True)
        candidate.write_bytes(new_script)
        latest = runpy.run_path(str(candidate))
        scenarios = (
            ("repository_baseline", (), True, None),
            ("two_task_cycle", (("tasks", "03.01", "depends_on", ["03.02"]), ("tasks", "03.02", "depends_on", ["03.01"])), True, "Circular task dependency"),
            ("phase_cycle", (("phases", "00", "depends_on_phases", ["16"]),), True, "Circular phase dependency"),
            ("unknown_phase_prerequisite", (("phases", "08", "depends_on_phases", ["99"]),), True, "Invalid phase dependency"),
            ("duplicate_task_prerequisite", (("tasks", "03.01", "depends_on", ["03.02", "03.02"]),), True, "Invalid task dependency"),
            ("duplicate_phase_record", (("phases", "01", "id", "00"),), True, "Duplicate phase ID"),
            ("wrong_task_phase", (("tasks", "03.01", "phase", "02"),), True, "Incorrect task phase"),
            ("existing_self_dependency_guard", (("tasks", "03.01", "depends_on", ["03.01"]),), False, "Invalid task dependency"),
            ("existing_missing_task_guard", (("tasks", "03.01", "depends_on", ["03.99"]),), False, "Invalid task dependency"),
            ("valid_later_task_prerequisite", (("tasks", "03.01", "depends_on", ["03.02"]),), True, None),
        )
        for name, edits, old_pass, expected in scenarios:
            model = deepcopy(tracker)
            for section, identifier, field, new in edits:
                target = next(record for record in model[section] if record["id"] == identifier)
                target[field] = new
            before = validate(baseline, model, plan, local)
            after = validate(latest, model, plan, local)
            assert before["passed"] == old_pass and after["passed"] == (expected is None), (name, before, after)
            if expected is not None:
                assert after["diagnostic"].startswith(expected), (name, after)
            rows.append({"fixture": name, "historical_passed": before["passed"], "current": after})
    return rows


def plan_dependencies(tracker, roadmap):
    authorities = (
        ("formal_codes_and_schema", ("G2",), (), ("G2 --> P06[", "G2 --> P07[")),
        ("real_asset_pilot", ("G2",), ("06", "07"), ("真实试点依赖 06、07",)),
        ("bulk_platform_and_dataset_research", ("G3",), ("08",), ("G3 后按地区或学科分批", "G3 后随 09 的成熟批次开展")),
        ("retrospective_and_formal_release_assembly", ("G4",), ("14",), ("复盘定稿依赖 G4", "G4 --> P16[")),
        ("owner_final_acceptance_and_external_submission", ("G5",), (), ("G5 --> Owner[",)),
    )
    tasks = Counter(item["phase"] for item in tracker["tasks"])
    done = Counter(item["phase"] for item in tracker["tasks"] if item["status"] == "completed")
    result = []
    for action, gates, phases, anchors in authorities:
        assert all(anchor in roadmap for anchor in anchors), anchors
        result.append({"action": action, "roadmap_anchors": list(anchors),
                       "gate_states": {gate: tracker["gates"][gate] for gate in gates},
                       "supporting_phases_task_counts": {phase: {"completed": done[phase], "tasks": tasks[phase]} for phase in phases},
                       "owner_reserved": action.startswith("owner_")})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checker-ref", help="Replay the candidate checker from this Git revision")
    options = parser.parse_args()
    raw_tracker = pinned(TRACKER)
    raw_roadmap = pinned(ROADMAP)
    tracker = json.loads(raw_tracker)
    old = pinned(CHECKER)
    new = (subprocess.check_output(["git", "show", f"{options.checker_ref}:{CHECKER}"], cwd=ROOT)
           if options.checker_ref else (ROOT / CHECKER).read_bytes())
    check = runpy.run_path(str(ROOT / CHECKER))["check_dependency_graph"]
    task_order = check(tracker["tasks"], "depends_on", "task")
    phase_order = check(tracker["phases"], "depends_on_phases", "phase")
    simulations = fixtures(tracker, pinned(PLAN), old, new)
    assert len(task_order) == 256 and len(phase_order) == 17
    prep = "现在可做对象、许可及方法预检。"
    roadmap = raw_roadmap.decode()
    assert prep in roadmap
    print(json.dumps({"baseline": BASELINE, "baseline_checker_sha256": sha256(old).hexdigest(),
                      "current_checker_sha256": sha256(new).hexdigest(), "tracker_sha256": sha256(raw_tracker).hexdigest(),
                      "roadmap_sha256": sha256(raw_roadmap).hexdigest(), "task_graph_vertices": len(task_order),
                      "phase_graph_vertices": len(phase_order), "phase_order": phase_order,
                      "task_dependency_edges": sum(len(row["depends_on"]) for row in tracker["tasks"]),
                      "phase_dependency_edges": sum(len(row["depends_on_phases"]) for row in tracker["phases"]),
                      "delivery_checks": plan_dependencies(tracker, roadmap), "pilot_precheck_roadmap_anchor": prep,
                      "fixture_count": len(simulations), "fixtures": simulations, "approved_gate": None,
                      "authorizes_external_submission": False}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
