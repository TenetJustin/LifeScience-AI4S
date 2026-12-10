"""Reconcile auxiliary mapping proposals against their unchanged shared registry."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
ROOT = HERE.parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify():
    ledger = read(HERE / "gap_ledger.json")
    registry = {item["row"]: item for item in map(json.loads, (REVIEW / "mapping_proposals.jsonl").read_text().splitlines())}
    snapshots = []
    keys = set()
    for item in ledger["decisions"]:
        batch = REVIEW / f"g2_batch{item['batch']}"
        check = read(batch / "verification.json")
        edit = read(batch / "proposed_edits.json")
        (change,) = edit["changes"]
        row = item["row"]
        key = (change["registry"], change["row"], change["field"])
        if key in keys or key != ("mapping_proposals", row, "scope_condition"):
            raise ValueError(f"unexpected candidate fields: {key}")
        keys.add(key)
        if registry[row]["scope_condition"] != change["before"] or change["before"] == change["after"]:
            raise ValueError(f"candidate registry changed or missing evidence requirement: {row}")
        if check["row"] != row or check["g2"] != "open" or check["formal_acceptance"]:
            raise ValueError(f"non-candidate finding: {row}")
        if check["empirically_qualified_mapping_cases"] != 0:
            raise ValueError(f"revisit qualified evidence for candidate: {row}")
        if not (ROOT / item["asset_evidence"]).is_file():
            raise ValueError(f"unavailable evidence packet: {row}")
        snapshots.append({"row": row, "batch": item["batch"], "original_field_unchanged": True,
                          "published_boundary_cases": check["published_boundary_cases"],
                          "empirically_qualified_mapping_cases": 0, "pending": item["issue"]})
    if {item["row"] for item in snapshots} != {224, 225, 226}:
        raise ValueError("auxiliary mapping scope changed")
    return {"status": ledger["status"], "baseline": ledger["baseline"], "g2": "open", "mapping_changes_applied": 0,
            "rows": snapshots}


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
