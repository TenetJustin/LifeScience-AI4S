"""Verify the first G2 evidence batch and its completion ledger."""

import json
import subprocess
from collections import Counter

from import_m1_science import ROOT, read, require

REVIEW = ROOT / "11_validation/audit_reports/g2_batch1"
BATCH = ROOT / "02_taxonomy/science_review/g2_batch1"
KEY = "completed"


def main():
    adjudications = read(BATCH / "adjudications.json")
    ledger = read(REVIEW / "task_acceptance.json")
    previous = json.loads(subprocess.check_output(
        ["git", "-C", ROOT, "show", f"{ledger['base_commit']}:TASK_TRACKER.json"], text=True
    ))
    current = read(ROOT / "TASK_TRACKER.json")
    before = {t["id"]: t for t in previous["tasks"]}
    now = {t["id"]: t for t in current["tasks"]}
    new = {item["id"]: item for item in ledger["items"]}
    require(before.keys() == now.keys() and len(now) == ledger["task_count"], "Master Plan tasks changed")
    require({k for k in now if now[k]["status"] != before[k]["status"]} == new.keys(),
            "Unregistered status change")
    for key, item in new.items():
        require(before[key]["status"] == item["prior_status"] and now[key]["status"] == KEY, key)
        require(all((ROOT / output).is_file() for output in item["outputs"]), f"Missing task evidence: {key}")
    require(sum(t["status"] == KEY for t in before.values()) == ledger["completed_before"]
            and sum(t["status"] == KEY for t in now.values()) == ledger["completed_after"], "Progress count mismatch")

    refs = {s["id"]: s for file in ("evidence_registry.json", "phase_02/registry.json", "phase_03/registry.json")
            for s in read(ROOT / "07_evidence" / file)["evidence"]}
    receipts = {s["id"]: s for s in read(ROOT / "07_evidence/g2_batch1/source_receipts.json")}
    inherited_nodes = {n["node_id"] for n in read(ROOT / "02_taxonomy/m1/candidate_nodes.json")["nodes"]}
    inherited_assets = {r["case_id"] for r in read(ROOT / "02_taxonomy/m1/stress_review.json")["cases"]}
    cases = {item["id"]: item for item in adjudications["cases"]}
    require(len(cases) == 8 == len(adjudications["cases"]), "Unexpected case coverage")
    for item in cases.values():
        for key in item["evidence"]:
            require(key in refs or receipts.get(key, {}).get("status") == "observed", f"Unsupported source: {key}")
        require(set(item.get("nodes", [])) <= inherited_nodes, f"Unknown candidate node: {item['id']}")
        require("asset" not in item or item["asset"] in inherited_assets, f"Unknown asset: {item['id']}")
    require(receipts["G2-ANIMALTRAITS-DOI"]["observed"]["version"] == "v1.0.7"
            and all(receipts[key]["observed"]["version"] is None for key in
                    ("G2-CARDIAC-DOI", "G2-CARDIAC-REGISTRY")), "Public version evidence drifted")
    require(current["gates"] == previous["gates"] and current["gates"]["G2"] == "open", "A gate was changed")
    for path in ("02_taxonomy/m1", "01_research/phase_05", "01_research/phase_07a"):
        diff = subprocess.check_output(["git", "-C", ROOT, "diff", "--name-only", ledger["base_commit"], "--", path],
                                       text=True)
        require(not diff.strip(), f"Baseline changed: {path}")
    require(read(REVIEW / "phase07_recheck.json")["passed"], "Phase 07 regression failed")

    report = dict(result="engineering_pass", science_scope="bounded_adjudications",
                  cases=dict(Counter(item["result"] for item in cases.values())),
                  completed_before=ledger["completed_before"], completed_after=ledger["completed_after"],
                  total=ledger["task_count"], gates=current["gates"])
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
