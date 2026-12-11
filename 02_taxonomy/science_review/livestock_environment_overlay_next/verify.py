"""Compose the 300307 proposal with the accepted engineering preview, in memory only."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef"
SCIENCE = "02_taxonomy/science_review"
AUDIT = "11_validation/audit_reports"
TREE = "02_taxonomy/m1/candidate_nodes.json"
CONFLICTS = "02_taxonomy/m1/conflict_review.json"
MAPPING = f"{SCIENCE}/mapping_proposals.jsonl"
EVIDENCE = f"{SCIENCE}/g2_batch55/review.json"
INDEPENDENT = f"{SCIENCE}/g2_batch56/review.json"
NEIGHBOR = f"{AUDIT}/level_two_agricultural_systems_next/review.json"
PRIOR = f"{SCIENCE}/combined_scoped_preview"
EXPECTED_NODES = {"A08.04", "A08.04.02", "E04.05", "E04.05.01", "E04.05.01.02"}
TARGETS = {"A08.04.02", "E04.05.01.02"}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def guarded_input(path):
    saved = pinned(path)
    assert (ROOT / path).read_bytes() == saved, path
    return saved


def classify(case):
    if not case["fixed_identity"]:
        return "identity_pending"
    principal = case["principal"]
    if principal != "receiver_water":
        return {"resource": "resource_use", "animal": "animal_outcome", "natural": "natural_ecology",
                "unresolved": "mixed_primary_unresolved"}.get(principal, "outside_scoped_extension")
    if not case["receiving_observation"]:
        return "receiving_observation_pending"
    if not case["production_analysis"]:
        return "general_water_status_or_pending"
    if not case["purpose_confirmed"]:
        return "production_question_pending"
    return "surface_water_association_candidate"


def guarded_alternatives(engine, registry, proposals):
    issue, valid = proposals[0]
    cases = {
        "stale_prior_scope": ([(issue, dict(valid, before="outdated fixture"))], "invalid candidate precondition"),
        "unreviewed_same_field": ([proposals[0], ("independent_conflict", valid)], "overlapping candidate fields"),
    }
    for label, (changes, prefix) in cases.items():
        try:
            engine["compose"](registry, changes)
        except ValueError as error:
            assert str(error).startswith(prefix), (label, str(error))
        else:
            raise AssertionError(label)
    return list(cases)


def make_output():
    input_paths = (TREE, CONFLICTS, MAPPING, EVIDENCE, NEIGHBOR, f"{PRIOR}/verify.py",
                   f"{PRIOR}/verification_through16.json", f"{PRIOR}/reconciliation_through14.json")
    checksums = {path: sha256(guarded_input(path)).hexdigest() for path in input_paths}
    independent_raw = (ROOT / INDEPENDENT).read_bytes()
    checksums[INDEPENDENT] = sha256(independent_raw).hexdigest()
    independent = json.loads(independent_raw)
    tree = json.loads(pinned(TREE))
    conflicts = json.loads(pinned(CONFLICTS))
    source = json.loads(pinned(EVIDENCE))
    neighbor = json.loads(pinned(NEIGHBOR))
    assert source["g2"] == tree["g2"] == neighbor["g2"] == "open"
    assert tree["version"] == source["candidate_version"] == neighbor["candidate_version"]
    assert not source["apply_candidate_deltas"] and source["new_codes"] == source["formal_node_closures"] == 0
    assert independent["baseline"] == BASELINE and independent["g2"] == "open"
    assert independent["candidate_fields_applied"] == independent["formal_node_closures"] == 0
    assert not neighbor["apply_to_tree"]
    engine = runpy.run_path(str(ROOT / PRIOR / "verify.py"))
    previous = engine["run"](False, 16)
    assert previous == json.loads(pinned(f"{PRIOR}/verification_through16.json"))
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    registry = {
        engine["NODE_REGISTRY"]: nodes,
        engine["CONFLICT_REGISTRY"]: {row["issue_id"]: row for row in conflicts["items"]},
    }
    old_changes = engine["reconcile"](engine["patch_changes"](tree["version"], 16),
                                      json.loads(pinned(f"{PRIOR}/reconciliation_through14.json"))["resolutions"])
    scope_fields = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
    proposals = [("ANZSRC-300307-bounded-water-scope", {"registry": engine["NODE_REGISTRY"], "id": row["node"],
                  "field": [row["field"]], "before": row["before"], "after": row["candidate_after"]})
                 for row in source["candidate_deltas"]]
    assert len(proposals) == 12 and {d["id"] for _, d in proposals} == EXPECTED_NODES
    assert all(set(row["field"]) <= scope_fields for _, row in proposals)
    for _, row in proposals:
        if row["field"] == ["candidate_exclusion"]:
            assert row["after"].startswith(row["before"])
    refinements = []
    reconciliations = []
    for item in independent["unapplied_clarifiers"]:
        code, field = item["node"], item["field"]
        (owner, original), = [(issue, change) for issue, change in proposals
                               if change["id"] == code and change["field"] == [field]]
        assert original["before"] == item["base_before"] and original["after"] == item["batch55_after"]
        sentence = item["suggested_clarifier"]
        alternate = {**original, "after": sentence}
        refinements.append(("independent-receiver-review", alternate))
        reconciliations.append({**original, "after": original["after"] + sentence,
                                "alternatives": {owner: original["after"], "independent-receiver-review": sentence},
                                "rationale": "保留实际共同分析的范围，加上明确生产问题与可定位受体结果两项条件。",
                                "evidence": ["../g2_batch55/review.json", "../g2_batch56/review.json"]})
    assert len(reconciliations) == 2 and {r["id"] for r in reconciliations} == TARGETS
    combined_proposals = engine["reconcile"](proposals + refinements, reconciliations)
    inherited, old_fields = engine["compose"](registry, old_changes)
    replay, combined_fields = engine["compose"](registry, old_changes + combined_proposals)
    applied = replay[engine["NODE_REGISTRY"]]
    inherited_nodes = inherited[engine["NODE_REGISTRY"]]
    assert len(old_fields) == 89 and len(combined_fields) == 101
    for key, node in inherited_nodes.items():
        assert engine["ancestors"](nodes, key) == engine["ancestors"](applied, key)
        assert {k: v for k, v in node.items() if k not in scope_fields} == {k: v for k, v in applied[key].items() if k not in scope_fields}
        if key not in EXPECTED_NODES:
            assert applied[key] == inherited_nodes[key]
    paths = {leaf: [*engine["ancestors"](applied, leaf), leaf] for leaf in sorted(TARGETS)}
    assert paths == {"A08.04.02": ["A-ROOT", "A08", "A08.04", "A08.04.02"],
                     "E04.05.01.02": ["E-ROOT", "E04", "E04.05", "E04.05.01", "E04.05.01.02"]}
    assert all("受体环境观测" in applied[node]["candidate_inclusion"] for node in EXPECTED_NODES)
    mapping = {x["row"]: x for x in map(json.loads, pinned(MAPPING).splitlines())}
    assert all(not mapping[row]["usable_for_automatic_conversion"] and not mapping[row]["exact_match_authorized"]
               for row in (176, 177, 178))
    assert {mapping[177]["a"], mapping[177]["e"]} == TARGETS
    assert mapping[177]["proposed_relation"] == "conditional_same_scope"
    assert neighbor["focused_child"]["node"] == "E04.05.01.01"
    assert {r["number"] for r in neighbor["preserved_mapping_rows"]} == {176, 177, 178}
    resource_neighbors = {code: nodes[code]["candidate_definition"] for code in ("A08.04.03", "E04.05.02")}
    assert "综合评价" in resource_neighbors["A08.04.03"]
    assert resource_neighbors["E04.05.02"].startswith("聚焦农业生产系统优化")
    assert resource_neighbors["A08.04.03"] != resource_neighbors["E04.05.02"]
    cases = json.loads((HERE / "routing_fixtures.json").read_text())["cases"]
    routing = {row["case"]: classify(row) for row in cases}
    assert len(routing) == len(cases) == 12 and all(routing[r["case"]] == r["expected"] for r in cases)
    rejected = guarded_alternatives(engine, registry, proposals)
    return {
        "baseline": BASELINE, "candidate_version": tree["version"], "g2": "open",
        "prior_field_count": len(old_fields), "new_field_count": len(proposals), "composition_field_count": len(combined_fields),
        "candidate_fields_applied_to_active_tree": 0, "scope_only": "observed_receiving_surface_water_association",
        "formal_mapping_changes": 0, "affected_parent_paths": paths, "protected_mappings": [176, 177, 178],
        "resource_neighbors_reviewed_separately": list(resource_neighbors),
        "independent_clarifications_reconciled": [{"node": r["id"], "field": r["field"][0]} for r in reconciliations],
        "added_proposal_nodes": sorted(EXPECTED_NODES), "source_publications": [r["id"] for r in source["publication_cases"]],
        "guarded_fixtures": rejected, "routing_fixtures": routing, "inputs_sha256": checksums,
    }, {"baseline": BASELINE, "candidate_version": tree["version"], "status": "preview_only", "sources": [EVIDENCE, INDEPENDENT],
        "active_tree_sha256": checksums[TREE], "scope": "observed_receiving_surface_water_association", "g2": "open",
        "changes": [row for _, row in combined_proposals]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--patch", action="store_true", help="Emit the candidate-only overlay with exact preconditions")
    options = parser.parse_args()
    receipt, patch = make_output()
    print(json.dumps(patch if options.patch else receipt, ensure_ascii=False, indent=2))
