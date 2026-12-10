"""Replay project authority assignments against their fixed Git snapshot."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "d05e2d69328a0627fbbcd667012827f329df6fb9"


def run():
    review = json.loads((HERE / "roles.json").read_text())
    if review["baseline"] != BASELINE:
        raise ValueError("responsibility snapshot moved")
    payloads = {}

    def source(path):
        if path not in payloads:
            payloads[path] = subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)
        return payloads[path]

    assignments = {}
    for item in review["assignments"]:
        anchor = item["anchor"]
        path = anchor["path"]
        lines = source(path).decode("utf-8").splitlines()
        if "line_prefix" in anchor:
            lines = [line for line in lines if line.startswith(anchor["line_prefix"])]
        if (item["id"] in assignments or not item["authority"] or not item["execution"]
                or not any(anchor["contains"] in line for line in lines)):
            raise ValueError(f"unbound or duplicate role decision {item['id']}")
        assignments[item["id"]] = item["authority"]
    records = source("DECISIONS.md").decode("utf-8").splitlines()
    (revision,) = [line for line in records if line.startswith("| D-025 ")]
    for historical in review["retained_historical_decisions"]:
        if historical not in revision or not any(line.startswith(f"| {historical} ") for line in records):
            raise ValueError(f"lost history before changed authority: {historical}")
    tracker = json.loads(source("TASK_TRACKER.json"))
    expected = {"G1": "passed_dual_track", "G2": "open", "G3": "open", "G4": "open", "G5": "open"}
    if tracker["execution_model"]["lead_agent"] != "Codex" or tracker["gates"] != expected:
        raise ValueError("authority and gates do not match the held snapshot")
    return {"baseline": BASELINE, "verified_assignments": len(assignments), "assignments": assignments,
            "preserved_historical_decisions": review["retained_historical_decisions"], "gates": expected,
            "source_sha256": {path: sha256(raw).hexdigest() for path, raw in payloads.items()},
            "external_submission_authorized_by_this_review": False}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
