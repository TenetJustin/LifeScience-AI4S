"""Check that known repair assignments remain traceable and distinctly open."""

from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATES = {"blocked_source", "candidate_review", "blocked_prerequisite"}
BASELINE = "5c1025d6987cca7ecfe257d4dd4e000fdf4f357b"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cited_path(root, reference):
    path = (root / reference).resolve()
    if Path(reference).is_absolute() or not path.is_relative_to(root) or not path.is_file():
        raise ValueError("untraceable_evidence")
    return path


def inspect(register, tracker, root):
    task_ids = {item["id"] for item in tracker["tasks"]}
    open_gates = {key for key, state in tracker["gates"].items() if state == "open"}
    repairs = {}
    for item in register["repairs"]:
        if item["id"] in repairs:
            raise ValueError("duplicate_repair")
        if item["status"] not in STATES:
            raise ValueError("unjustified_repair_closure")
        if not item["tasks"] or not set(item["tasks"]) <= task_ids:
            raise ValueError("unknown_linked_task")
        if not set(item["gates"]) <= open_gates:
            raise ValueError("gate_inappropriately_linked")
        if not item["evidence"] or not item["issue"] or not item["action"] or not item["acceptance"]:
            raise ValueError("insufficient_repair_trace")
        proofs = {}
        for reference in item["evidence"]:
            evidence = cited_path(root, reference)
            proofs[reference] = hashlib.sha256(evidence.read_bytes()).hexdigest()
        repairs[item["id"]] = {"state": item["status"], "evidence_sha256": proofs}
    worklists = {}
    for item in register["inherited_worklists"]:
        path = cited_path(root, item["path"])
        rows = load(path)[item["collection"]]
        keys = [row[item["identifier"]] for row in rows] if item["identifier"] else rows
        if len(keys) != len(set(keys)) or not set(item["required_ids"]) <= set(keys):
            raise ValueError("inherited_issue_unbound")
        if not set(item["stage_links"]) <= task_ids:
            raise ValueError("unknown_linked_worklist_task")
        worklists[item["path"]] = {"referenced_issues": len(keys), "anchors_checked": len(item["required_ids"])}
    return repairs, worklists


def run():
    register = load(HERE / "repair_register.json")
    if register["baseline"] != BASELINE:
        raise ValueError("repair_baseline_changed")
    tracker = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:TASK_TRACKER.json"], cwd=ROOT))
    repairs, worklists = inspect(register, tracker, ROOT)
    alternatives = [
        ("repair_without_evidence", {"evidence": []}, "insufficient_repair_trace"),
        ("claimed_closure_before_regression", {"status": "closed"}, "unjustified_repair_closure"),
        ("unknown_phase_task", {"tasks": ["99.99"]}, "unknown_linked_task"),
        ("uncitable_local_reference", {"evidence": ["fixture_missing.json"]}, "untraceable_evidence"),
        ("gate_unrelated_to_active_evidence", {"gates": ["G1"]}, "gate_inappropriately_linked"),
    ]
    rejected = []
    for label, update, expected in alternatives:
        fixture = deepcopy(register)
        fixture["repairs"][0].update(update)
        try:
            inspect(fixture, tracker, ROOT)
        except ValueError as error:
            if str(error) != expected:
                raise
            rejected.append(label)
        else:
            raise ValueError(f"fixture accepted: {label}")
    return {"baseline": register["baseline"], "scope": register["scope"], "registered_repairs": len(repairs),
            "repair_states": dict(sorted(Counter(row["state"] for row in repairs.values()).items())),
            "current_source_bindings": repairs, "inherited_worklists": worklists,
            "rejected_incomplete_fixtures": rejected, "repairs_closed": 0, "approved_gates": []}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
