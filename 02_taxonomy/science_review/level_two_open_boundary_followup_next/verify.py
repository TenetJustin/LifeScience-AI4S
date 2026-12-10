"""Verify the next evidence links for the fixed A/E level-two open boundary set."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "a7e434fe8f1184a7651a98f993ca2a2826a3c628"
SCI = "02_taxonomy/science_review"
OLDER = f"{SCI}/level_two_open_boundary_trace_next/verification.json"
NODE_TABLE = "02_taxonomy/m1/candidate_nodes.json"
CLINICAL = f"{SCI}/organ_endpoint_and_disease_scope_next"
AGRONOMY = f"{SCI}/g2_batch50"
METHODS = "11_validation/audit_reports/level_two_methods_governance_next"


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def receipt(folder):
    path = f"{folder}/verification.json"
    raw = (ROOT / path).read_bytes()
    data = json.loads(raw)
    assert data["baseline"] == BASELINE
    return data, {"path": path, "sha256": sha256(raw).hexdigest()}


def link_group(reviewed, eligible, provenance):
    if not reviewed or not reviewed.keys() <= eligible:
        raise ValueError("New review links must refer to previously unlinked open second-level nodes")
    return {key: {**provenance, "scope_status": value} for key, value in reviewed.items()}


def main():
    last_bytes = fixed(OLDER)
    last = json.loads(last_bytes)
    assert last["g2"] == "open" and last["formal_node_closures"] == 0
    assert last["tracked_open_nodes"] == 20
    prior_nodes = set(last["scoped_reviews_this_round"])
    eligible = set(last["other_open_nodes_this_round"])
    assert len(prior_nodes) == 6 and len(eligible) == 14 and not prior_nodes & eligible
    tree = json.loads(fixed(NODE_TABLE))
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    assert tree["g2"] == "open" and tree["version"] == "m1-draft.1"
    assert Counter(nodes[key]["scheme"] for key in prior_nodes | eligible) == {"A": 10, "E": 10}
    assert all(nodes[key]["scientific_containment_status"] == "open_boundary_conflict" for key in prior_nodes | eligible)

    clinical, clinical_ref = receipt(CLINICAL)
    assert clinical["limits"]["g2"] == "open" and not clinical["limits"]["node_full_acceptance"]
    assert set(clinical["scoped_open_level_two_nodes"]) == {"A07.04", "E03.01"}
    for key, change in clinical["scoped_open_level_two_nodes"].items():
        assert change["previous"] == nodes[key][change["field"]]

    crop, crop_ref = receipt(AGRONOMY)
    assert crop["g2"] == "open"
    crop_plan = json.loads((ROOT / AGRONOMY / "review.json").read_text())
    assert crop_plan["baseline"] == BASELINE and crop_plan["g2"] == "open" and not crop_plan["formal_acceptance"]
    assert set(crop_plan["open_two_level_nodes"]) == {"A08.01", "E04.02"}

    methods, methods_ref = receipt(METHODS)
    methods_plan = json.loads((ROOT / METHODS / "review.json").read_text())
    assert methods_plan["baseline"] == BASELINE
    assert {target["node"] for target in methods_plan["targets"]} == {"A10.06", "E06.04"}
    assert methods_plan["no_tree_or_mapping_change"]
    assert "open" in (methods.get("g2"), methods_plan.get("g2"))

    new_refs = {}
    for group, provenance in (
        ({"A07.04": "specific_organ_endpoint_candidate", "E03.01": "common_mechanism_boundary_evidence"}, clinical_ref),
        ({"A08.01": "production_and_observation_scope", "E04.02": "productive_trait_boundary_evidence"}, crop_ref),
        ({"A10.06": "knowledge_and_governance_axis", "E06.04": "reference_specification_and_performance_boundary"}, methods_ref),
    ):
        if new_refs.keys() & group.keys():
            raise ValueError("Duplicate current-round evidence link")
        new_refs.update(link_group(group, eligible, provenance))

    try:
        link_group({"A00.01": "repeat"}, eligible, clinical_ref)
    except ValueError:
        pass
    else:
        raise AssertionError("A previously traced node was counted as new")
    assert len(new_refs) == 6
    print(json.dumps({"baseline": BASELINE, "prior_trace": OLDER, "prior_trace_sha256": sha256(last_bytes).hexdigest(),
                      "original_open_node_count": len(prior_nodes | eligible), "previously_linked": sorted(prior_nodes),
                      "new_scoped_reviews": new_refs, "cumulative_scoped_review_count": len(prior_nodes) + len(new_refs),
                      "remainder_without_direct_trace": sorted(eligible - new_refs.keys()), "formal_node_closures": 0,
                      "g2": "open", "rejected_cases": ["prior_node_double_count"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
