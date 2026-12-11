"""Attach four bounded second-level reviews to the frozen list of twenty open nodes."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "a2e57102682b81c0a940c65307bc0b5bb85c890a"
SCIENCE = "02_taxonomy/science_review"
PREVIOUS = f"{SCIENCE}/level_two_open_boundary_followup_next/verification.json"
TREE = "02_taxonomy/m1/candidate_nodes.json"
ANIMAL = f"{SCIENCE}/animal_comparative_scope_next"
DEVELOPMENT = f"{SCIENCE}/g2_batch51"
AGRO = "11_validation/audit_reports/level_two_agricultural_systems_next"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def current(folder, name):
    path = f"{folder}/{name}"
    raw = (ROOT / path).read_bytes()
    parsed = json.loads(raw)
    assert parsed["baseline"] == BASELINE
    return parsed, {"path": path, "sha256": sha256(raw).hexdigest()}


def attach(scope, eligible, provenance):
    if not scope or not scope.keys() <= eligible:
        raise ValueError("Review must link only to previously unlinked open nodes")
    return {identifier: {**provenance, "scope_status": role} for identifier, role in scope.items()}


def main():
    parent_raw = pinned(PREVIOUS)
    parent = json.loads(parent_raw)
    previous = set(parent["previously_linked"]) | set(parent["new_scoped_reviews"])
    pending = set(parent["remainder_without_direct_trace"])
    assert len(previous) == parent["cumulative_scoped_review_count"] == 12
    assert len(pending) == 8 and not previous & pending
    assert parent["original_open_node_count"] == len(previous | pending) == 20
    assert parent["formal_node_closures"] == 0 and parent["g2"] == "open"
    tree = json.loads(pinned(TREE))
    assert tree["g2"] == "open"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    assert all(nodes[key]["scientific_containment_status"] == "open_boundary_conflict" for key in previous | pending)

    animal, animal_ref = current(ANIMAL, "verification.json")
    assert animal["limits"]["g2"] == "open" and not animal["limits"]["node_full_acceptance"]
    assert set(animal["scoped_open_level_two_nodes"]) == {"A05.03"}
    old_note = animal["scoped_open_level_two_nodes"]["A05.03"]
    assert old_note["previous"] == nodes["A05.03"][old_note["field"]]
    dev, dev_ref = current(DEVELOPMENT, "verification.json")
    dev_plan, _ = current(DEVELOPMENT, "review.json")
    assert dev_plan["g2"] == "open" and not dev_plan["formal_acceptance"]
    assert set(dev_plan["open_second_level"]) == {"A03.03", "E01.06"}
    change, _ = current(DEVELOPMENT, "proposed_edits.json")
    assert len(change["changes"]) == 2
    for edit in change["changes"]:
        assert edit["before"] == nodes[edit["node_id"]][edit["field"]]
    agro, agro_ref = current(AGRO, "verification.json")
    agro_plan, _ = current(AGRO, "review.json")
    assert agro_plan["target"] == "E04.05" and not agro_plan["apply_to_tree"] and agro_plan["g2"] == "open"
    latest = {}
    for bound, citation in (
        ({"A05.03": "scoped_comparative_design"}, animal_ref),
        ({"A03.03": "scoped_organ_development_boundary", "E01.06": "scoped_morphology_and_time_boundary"}, dev_ref),
        ({"E04.05": "scoped_agricultural_observation_role"}, agro_ref),
    ):
        if latest.keys() & bound.keys():
            raise ValueError("Duplicate target in current-round receipts")
        latest.update(attach(bound, pending, citation))
    assert len(latest) == 4 and not latest.keys() & previous
    try:
        attach({"E01.07": "duplicate"}, pending, agro_ref)
    except ValueError:
        pass
    else:
        raise AssertionError("Preceding review was counted twice")
    print(json.dumps({"baseline": BASELINE, "previous_trace": PREVIOUS,
                      "previous_trace_sha256": sha256(parent_raw).hexdigest(),
                      "open_nodes": 20, "new_scoped_reviews": latest,
                      "cumulative_scoped_review_count": len(previous | latest.keys()),
                      "remainder_without_direct_trace": sorted(pending - latest.keys()), "formal_node_closures": 0,
                      "g2": "open", "rejected_fixtures": ["old_review_double_count"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
