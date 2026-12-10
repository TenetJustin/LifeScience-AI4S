"""Check the Phase 01.13 draft against its pinned evidence and accepted dependency."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def pinned_bytes(commit, path):
    return subprocess.run(
        ["git", "show", f"{commit}:{path}"], cwd=ROOT, check=True, capture_output=True
    ).stdout


def verify(retained_root):
    draft = json.loads((HERE / "principles.json").read_bytes())
    commit = draft["baseline"]
    tracker = {row["id"]: row for row in json.loads((ROOT / "TASK_TRACKER.json").read_bytes())["tasks"]}
    upstream = json.loads((HERE / draft["upstream_acceptance_report"]).read_bytes())
    assert tracker[draft["task_id"]]["depends_on"] == [draft["depends_on"]]
    assert tracker[draft["depends_on"]]["status"] == "completed"
    assert upstream["passed"] and len(upstream["checks"]) == 9 and all(upstream["checks"].values())

    registry = json.loads(pinned_bytes(commit, "07_evidence/evidence_registry.json"))["evidence"]
    retained = {row["id"]: row for row in registry}
    source_rechecks = json.loads(pinned_bytes(commit, "07_evidence/governance/source_rechecks.json"))
    skos = next(row for row in source_rechecks if row["id"] == "M1-SKOS-W3C")
    assert skos["http_status"] == 200 and all(skos["locators"].values())
    sources = json.loads(pinned_bytes(commit, "02_taxonomy/science_review/g2_batch5/source_receipts.json"))["sources"]
    nist = next(row for row in sources if row["id"] == "FACTORIAL_NIST")
    assert nist["http_status"] == 200 and nist["used_for_adjudication"]
    standards = json.loads(pinned_bytes(
        commit, "01_research/phase_07a/phase07a_v0.1.0/metadata_standards_registry.json"
    ))
    dcat = next(row for row in standards["standards"] if row["id"] == "dcat")
    assert dcat["applicable_version"] == "DCAT 3" and any(row["status"] == 200 for row in dcat["evidence"])
    receipt_refs = {"M1-SKOS-W3C", "FACTORIAL_NIST", "W3C-DCAT3"}

    results = {}
    originals = {}
    for rule in draft["principles"]:
        assert all(rule[key] for key in ("title", "borrow", "suspend", "counterexample"))
        assert rule["id"] not in results and len(rule["checks"]) == 2
        for source in rule["authorities"]:
            ident = source["id"]
            assert source["locator"] and (ident in retained or ident in receipt_refs), ident
            if ident in retained and ident not in originals:
                record = retained[ident]
                body = (retained_root / record["path"]).read_bytes()
                assert len(body) == record["stored_bytes"], ident
                assert sha256(body).hexdigest() == record["stored_sha256"], ident
                originals[ident] = record["stored_sha256"]
        for check in rule["checks"]:
            records = json.loads(pinned_bytes(commit, check["file"]))[check["collection"]]
            record, = [row for row in records if row[check["key"]] == check["value"]]
            for key, expected in check["expect"].items():
                assert record[key] == expected, (rule["id"], check["value"], key)
        results[rule["id"]] = len(rule["checks"])

    decisions = pinned_bytes(commit, "DECISIONS.md").decode()
    checkpoint = json.loads(pinned_bytes(commit, "11_validation/audit_reports/governance/gate_checkpoint.json"))
    gates = {row["id"]: row["status"] for row in checkpoint["gates"]}
    assert draft["g1"] == "approved_dual_track" and "D-011 | 已生效" in decisions
    assert draft["g2"] == gates["G2"] == "open"
    return {
        "baseline": commit,
        "dependency": {draft["depends_on"]: tracker[draft["depends_on"]]["status"]},
        "upstream_comparison_checks_passed": sum(upstream["checks"].values()),
        "verified_rule_checks": results,
        "retained_authority_hashes": originals,
        "prior_research_receipts_checked": sorted(receipt_refs),
        "status": draft["status"],
        "g1": draft["g1"],
        "g2": draft["g2"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retained-root", type=Path, default=Path("/workspace/LifeScience-AI4S"))
    options = parser.parse_args()
    print(json.dumps(verify(options.retained_root), ensure_ascii=False, indent=2))
