"""Verify the recorded transfer of authority and scope of this review checkpoint."""

import json
import subprocess

from import_m1_science import BASE_COMMIT, ROOT, read, require

GOV = ROOT / "11_validation/audit_reports/governance"
TOP = ROOT / "02_taxonomy/science_review"
SUBMISSION = "01_research/gpt_independent_08a_11_12_14"
PHASE05 = "c010c2ab1d4e62a3147fcceab1cf10e9f2070ad0"
PR3 = "ea95b1f647606ce30d69e68cfe1254a6619ce14c"


def unchanged_from(ref, paths):
    output = subprocess.check_output(["git", "-C", ROOT, "diff", "--name-only", ref, "--", *paths], text=True)
    require(not output.strip(), f"Historical path changed since {ref}: {output}")


def verify():
    unchanged_from(BASE_COMMIT, ["02_taxonomy/m1", "01_research/phase_07a/m1", "04_standards/m1"])
    unchanged_from(PHASE05, ["01_research/phase_05"])
    unchanged_from(PR3, [SUBMISSION])
    checkpoint = read(GOV / "gate_checkpoint.json")
    tracker = read(ROOT / "TASK_TRACKER.json")
    authority = tracker["execution_model"]["gate_authority"]
    for gate in checkpoint["gates"]:
        key = gate["id"]
        require(authority[key] == checkpoint["evaluated_by"] == "Codex", f"Wrong approval authority {key}")
        require(gate["status"] == tracker["gates"][key] == "open" and gate["unmet"], f"Gate state lost: {key}")
        for artifact in gate["available"]:
            require((ROOT / artifact).is_file(), f"Missing evidence: {artifact}")
    require(authority["G1"] == "project_owner_historical" and tracker["active_research_tracks"] == ["A", "E"],
            "G1 or its approved scope drifted")
    require("final_acceptance" in tracker["execution_model"]["project_owner_reserved"], "Final acceptance authority lost")
    mappings = [json.loads(line) for line in (TOP / "mapping_proposals.jsonl").read_text().splitlines()]
    require(len(mappings) == 228 and all(not r["usable_for_automatic_conversion"] and not r["exact_match_authorized"]
                                         for r in mappings), "Mapping proposals promoted prematurely")
    require({(row["a"], row["e"]) for row in mappings if row["candidate_kind"] == "H"} ==
            {("A03.04.03", "E01.06.02.03"), ("A05.02.03", "E01.07.04.03")}, "Held mapping state drifted")
    sources = {item["id"]: item for item in read(ROOT / "07_evidence/governance/source_rechecks.json")}
    one = sources["P08A-OPENNEURO-BYTES-01"]
    two = sources["P08A-OPENNEURO-BYTES-02"]
    require(one["byte_receipt_matches"] and two["byte_receipt_matches"] and one["source_commit"] == two["source_commit"]
            and one["observed_license"] == "CC0" and two["observed_license"] == "Open Data Commons PDDL 1.0",
            "Same-version license declarations were not verified")
    require(sources["M1-ANIMALTRAITS-107"]["registry_version"] == "v1.0.7"
            and sources["M1-CARDIAC-ZENODO"]["registry_version"] is None, "Metadata version results drifted")
    results = {phase: read(GOV / f"{phase}_recheck.json") for phase in ("phase12", "phase14")}
    require(all(result["passed"] == result["total"] for result in results.values()), "PR #3 fixture regression")
    return {
        "status": "engineering_pass",
        "gate_decision": checkpoint["reevaluation_decision"],
        "gate_status": {gate["id"]: gate["status"] for gate in checkpoint["gates"]},
        "preserved_inputs": [BASE_COMMIT, PHASE05, PR3],
        "proposal_mappings": len(mappings),
        "authorized_automatic_conversions": 0,
        "fixture_checks": {phase: result["total"] for phase, result in results.items()},
        "phase08_same_version_license_metadata_matches": 2,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
