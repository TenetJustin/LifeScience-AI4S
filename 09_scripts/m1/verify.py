"""Verify M1 overlays, historical inputs and gate invariants."""

import json
import re
import subprocess
import sys
from collections import Counter

from phase05 import build as phase05
from review_cases import build as cases
from taxonomy import BASE, OUT as TAXONOMY, ROOT, build as taxonomy, by_key, read

BASE_COMMIT = "5a992b93b68ff128e45ea21f2fa84ceb911510ef"
META = ROOT / "01_research/phase_07a/m1"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git", "-C", ROOT, *args], text=True).strip()


def verify():
    git("merge-base", "--is-ancestor", BASE_COMMIT, "HEAD")
    preserved = [
        "02_taxonomy/phase_03", "07_evidence/phase_03", "02_taxonomy/phase_02",
        "01_research/phase_07a/phase07a_v0.1.0", "01_research/phase_07a/upstream",
        "01_research/phase_07a/history",
    ]
    require(not git("diff", "--name-only", BASE_COMMIT, "--", *preserved),
            "Historical research files changed")
    taxonomy_counts = taxonomy()
    case_counts = cases()
    demand_counts = phase05()

    before = by_key(read(BASE / "definitions.json")["nodes"], "node_id")
    after = by_key(read(TAXONOMY / "candidate_nodes.json")["nodes"], "node_id")
    for track in ("A", "E"):
        key = f"{track}-ROOT"
        require(set(before[key]["child_ids"]) == set(after[key]["child_ids"]), f"{track} leadership changed")
    for node in after.values():
        for field in ("candidate_definition", "candidate_inclusion", "candidate_exclusion", "classification_basis"):
            require(bool(node.get(field)), f"Empty {field} for {node['node_id']}")
        labels = [after[child]["name_zh"] for child in node["child_ids"]]
        require(len(labels) == len(set(labels)), f"Duplicate sibling labels under {node['node_id']}")
    expected = {
        "E05.02.03": "E05.02", "E01.05.03": "E01.05", "E01.05.02.05": "E01.05.02",
        "A03.02.04": "A03.02", "A03.05": "A03", "E01.11": "E01",
    }
    for node, parent in expected.items():
        require(after[node]["parent_id"] == parent, f"Incorrect proposed parent for {node}")
    require("E05.03.01.01" not in after, "Old E path accepted in revised hierarchy")
    history = by_key(read(TAXONOMY / "node_history.json")["historical_paths"], "old_node_id")
    require(history.keys() == before.keys(), "Historical path coverage")
    for key, entry in history.items():
        require(entry["old_path"] == before[key]["path"], f"Original path mismatch: {key}")
        for target in entry["targets"]:
            require(target["path"] == after[target["node_id"]]["path"], f"Invalid target: {target}")
    require(history["E01.05.02.05"]["action"] == "manual_asset_reassessment"
            and len(history["E01.05.02.05"]["targets"]) == 2, "A split path cannot have an automatic target")

    crosswalk = read(TAXONOMY / "crosswalk.json")["mappings"]
    baseline_walk = read(BASE / "crosswalk.json")
    require({tuple(m["phase03_pair"]) for m in crosswalk if m["phase03_pair"]} ==
            {(m["a_node_id"], m["e_node_id"]) for m in baseline_walk["mappings"]}, "Crosswalk lineage")
    for row in crosswalk:
        require(row["a_node_id"] in after and row["e_node_id"] in after, "Missing crosswalk endpoint")
        require(row["e_to_a"] == baseline_walk["relation_reverse"].get(row["a_to_e"]), "Non-inverse crosswalk")
    require(any(m["phase03_pair"] == ["A05.02.03", "E01.07.04.03"] and m["a_to_e"] is None
                for m in crosswalk), "Unresolved mapping needs to stay unresolved")

    evid = ROOT / "07_evidence"
    evidence_ids = {n["id"] for path in (evid / "evidence_registry.json", evid / "phase_02/registry.json",
                                       evid / "phase_03/registry.json") for n in read(path)["evidence"]}
    new_sources = by_key(read(evid / "m1/source_observations.json")["sources"], "id")
    for source in new_sources.values():
        if source["status"] == "locator_verified":
            require(re.fullmatch(r"[a-f0-9]{64}", source["sha256"]) and source["scope"],
                    f"Invalid source receipt: {source['id']}")
        else:
            require(source["scope"] is None, f"Unverified source used as scope: {source['id']}")
    evidence_ids |= {key for key, receipt in new_sources.items() if receipt["status"] == "locator_verified"}
    for item in read(TAXONOMY / "cross_domain_rules.json")["rules"]:
        require(set(item["evidence_ids"]) <= evidence_ids, f"Unknown rule evidence {item['id']}")
    stress = by_key(read(TAXONOMY / "stress_review.json")["cases"], "case_id")
    for item in stress.values():
        require(set(item["m1"]["additional_evidence_ids"]) <= evidence_ids,
                f"Unknown added stress evidence: {item['case_id']}")
    require(stress["P03-24"]["m1"]["primary_a"] is None and stress["P03-24"]["m1"]["primary_e"] is None
            and new_sources["M1-CARDIAC-DOI"]["metadata"]["version"] is None,
            "Unverified cardiac version must remain unassigned")
    registry = read(ROOT / "04_standards/m1/formal_classification_registry.json")
    tracker = read(ROOT / "TASK_TRACKER.json")
    require(not registry["publications"] and tracker["gates"]["G2"] == "open", "Premature formal gate publication")
    require(tracker["active_research_tracks"] == ["A", "E"], "A/E tracks must be preserved")
    m1 = tracker["m1"]
    require(m1["source_commit"] == BASE_COMMIT, "Wrong M1 source")
    require(all((ROOT / item["execution_log"]).is_file() and all((ROOT / path).is_file() for path in item["outputs"])
                for item in m1["tasks"]), "M1 tracker references missing artifact")

    metadata = json.loads(subprocess.check_output([sys.executable, "-B", META / "test_classification.py"], text=True))
    require(metadata["passed"], "M1 classification failed")
    return dict(
        status="engineering_pass", scientific_signoff="pending", project_owner_gate="G2_open",
        source_commit=BASE_COMMIT, taxonomy=taxonomy_counts, test_case_review=case_counts,
        phase05=dict(demands=demand_counts["original_ids_preserved"], candidate_path_checks=demand_counts["scope_states"],
                     prioritized_editorial=demand_counts["targeted_editorial_rows"]),
        evidence_receipts=dict(Counter(s["status"] for s in new_sources.values())),
        metadata_tests=dict(original=metadata["original_cases"]["cases"],
                            adapted=metadata["migrated_cases"]["cases"],
                            added=len(metadata["classification_cases"])),
        integrity_checks=["immutable research trees", "stable A/E roots", "required scope fields",
                          "sibling label uniqueness", "historical path resolution", "reversible crosswalk relations",
                          "source receipt integrity", "registry publication gate", "task artifact paths"],
    )


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
