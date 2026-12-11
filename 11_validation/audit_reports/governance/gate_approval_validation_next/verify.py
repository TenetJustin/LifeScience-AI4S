"""Replay repository approval validation against fabricated, isolated decisions."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[4]
BASELINE = "6860dccbf508e705a2187e552bc996d23d164296"
CHECKER = Path("09_scripts/validators/verify.py")
CHECKPOINT = Path("11_validation/audit_reports/governance/gate_checkpoint.json")
FIXTURE_CATEGORIES = ("engineering", "science", "provenance_and_risk")


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def sign(tracker, checkpoint, decisions, local, selected):
    for number, gate in enumerate(selected, 901):
        tracker["gates"][gate] = "passed"
        row = next(row for row in checkpoint["gates"] if row["id"] == gate)
        row["status"], row["unmet"] = "passed", []
        proof = {kind: [f"synthetic/{gate}-{kind}.md"] for kind in FIXTURE_CATEGORIES}
        for items in proof.values():
            write(local / items[0], "Synthetic only. No real evidence or authority.\n")
        row["signoff"] = {"reviewer": "Synthetic test reviewer", "reviewed_version": "isolated-test",
                          "reviewed_commit": BASELINE, "decision_id": f"D-{number}", "evidence": proof}
        decisions.append(f"| D-{number} | {gate} 通过 | Synthetic only. |\n")


def prepare_variant(name, tracker, checkpoint, local):
    decisions = []
    if name in {"formal_09_before_approval", "formal_10_before_approval", "bounded_preparation"}:
        phase = "10" if name == "formal_10_before_approval" else "09"
        task = next(row for row in tracker["tasks"] if row["phase"] == phase)
        task["status"] = "partial" if name == "bounded_preparation" else "completed"
        task["execution_log"] = "synthetic/preflight.md"
        write(local / task["execution_log"], "Synthetic so no resource research was performed.\n")
    elif name == "external_submission_before_g5":
        task = next(row for row in tracker["tasks"] if row["id"] == "16.20")
        task["status"] = "completed"
        task["execution_log"] = "synthetic/external-submission.md"
        write(local / task["execution_log"], "Synthetic only. Nothing was sent.\n")
    elif name == "unrecorded_g2":
        tracker["gates"]["G2"] = "passed"
    elif name == "untethered_g3":
        sign(tracker, checkpoint, decisions, local, ["G3"])
    elif name in {"recorded_g3", "g3_unmet_risk", "g3_wrong_public_decision", "g3_missing_science_file",
                  "g3_wrong_edition", "g3_duplicate_decision", "g3_divergent_checkpoint", "g3_missing_evidence_kind"}:
        sign(tracker, checkpoint, decisions, local, ["G2", "G3"])
        row = next(row for row in checkpoint["gates"] if row["id"] == "G3")
        if name == "g3_unmet_risk":
            row["unmet"] = ["Synthetic outstanding requirement"]
        elif name == "g3_wrong_public_decision":
            decisions[-1] = "| D-902 | G3 通过条件仍待确认 | Synthetic only. |\n"
        elif name == "g3_missing_science_file":
            (local / row["signoff"]["evidence"]["science"][0]).unlink()
        elif name == "g3_wrong_edition":
            row["signoff"]["reviewed_commit"] = "main"
        elif name == "g3_duplicate_decision":
            decisions.append(decisions[-1])
        elif name == "g3_divergent_checkpoint":
            row["status"] = "open"
        elif name == "g3_missing_evidence_kind":
            del row["signoff"]["evidence"]["provenance_and_risk"]
    elif name == "g5_record_with_predecessors":
        sign(tracker, checkpoint, decisions, local, ["G2", "G3", "G4", "G5"])
    return decisions


def compare(old, new, tracker, checkpoint, decisions, plan):
    outcomes = []
    cases = (
        ("open_baseline", True, None),
        ("bounded_preparation", True, None),
        ("formal_09_before_approval", True, "Formal Phase 09/10 completion requires G3 approval"),
        ("formal_10_before_approval", True, "Formal Phase 09/10 completion requires G3 approval"),
        ("external_submission_before_g5", True, "Final external submission requires G5 approval"),
        ("unrecorded_g2", True, "G2 checkpoint differs from tracker"),
        ("untethered_g3", False, "G3 approval requires its predecessor"),
        ("recorded_g3", False, None),
        ("g3_unmet_risk", False, "G3 has unresolved acceptance conditions"),
        ("g3_wrong_public_decision", False, "G3 approval has no matching DECISIONS.md status"),
        ("g3_missing_science_file", False, "Missing or external artifact:"),
        ("g3_wrong_edition", False, "G3 lacks a versioned approval record"),
        ("g3_duplicate_decision", False, "Duplicate approval decision identifier"),
        ("g3_divergent_checkpoint", False, "G3 checkpoint differs from tracker"),
        ("g3_missing_evidence_kind", False, "G3 approval lacks provenance_and_risk evidence"),
        ("g5_record_with_predecessors", False, None),
    )
    ids = {key for item in tracker["tasks"] for key in item["evidence_ids"]} | {"P03-G1-CONFIRMATION"}
    with TemporaryDirectory(prefix="ai4s-gate-approval-check-") as root:
        local = Path(root)
        archived = local / CHECKER
        archived.parent.mkdir(parents=True)
        archived.write_bytes(old)
        before_module = runpy.run_path(str(archived))
        archived.write_bytes(new)
        after_module = runpy.run_path(str(archived))
        for label, before_pass, expected in cases:
            model, history = deepcopy(tracker), deepcopy(checkpoint)
            test_root = local / label
            test_root.mkdir()
            rows = prepare_variant(label, model, history, test_root)
            write(test_root / CHECKPOINT, json.dumps(history))
            write(test_root / "TASK_TRACKER.json", json.dumps(model))
            write(test_root / "MASTER_PLAN.md", plan)
            write(test_root / "DECISIONS.md", decisions + "\n" + "".join(rows))
            for task in model["tasks"]:
                if task["status"] != "planned":
                    for path in [task["execution_log"], *task["outputs"]]:
                        target = test_root / path
                        assert target.resolve().is_relative_to(test_root.resolve())
                        if not target.exists():
                            target.mkdir(parents=True, exist_ok=True)
            results = []
            for module in (before_module, after_module):
                check = module["check_project"]
                check.__globals__["ROOT"] = test_root
                try:
                    checked = check(ids, set())
                except ValueError as error:
                    results.append({"passed": False, "diagnostic": str(error)})
                else:
                    results.append({"passed": True, "task_count": checked})
            before, after = results
            assert before["passed"] == before_pass and after["passed"] == (expected is None), (label, before, after)
            if expected is not None:
                assert after["diagnostic"].startswith(expected), (label, after)
            outcomes.append({"case": label, "historical": before, "current": after})
    return outcomes


def main():
    old, new = pinned(CHECKER), (ROOT / CHECKER).read_bytes()
    tracker_raw, checkpoint_raw = pinned("TASK_TRACKER.json"), pinned(CHECKPOINT)
    tracker, checkpoint = json.loads(tracker_raw), json.loads(checkpoint_raw)
    cases = compare(old, new, tracker, checkpoint, pinned("DECISIONS.md").decode(), pinned("MASTER_PLAN.md").decode())
    print(json.dumps({"baseline": BASELINE, "tracker_sha256": sha256(tracker_raw).hexdigest(),
                      "historical_checkpoint_sha256": sha256(checkpoint_raw).hexdigest(),
                      "historical_checker_sha256": sha256(old).hexdigest(), "candidate_checker_sha256": sha256(new).hexdigest(),
                      "current_gate_states": tracker["gates"], "fixtures_passed": len(cases), "fixtures": cases,
                      "records_real_approval": False, "authorizes_external_submission": False}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
