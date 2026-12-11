"""Attach item-level exclusions without certifying a positive taxonomy scope."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SCIENCE = "02_taxonomy/science_review"
BASELINE = "fc99630987634cde8421dadf2c292d9a768bb81d"
PREVIOUS = f"{SCIENCE}/level_two_open_boundary_fourth_pass_next/verification.json"
EXCLUSIONS = f"{SCIENCE}/g2_batch53/verification.json"
TARGETS = {"E05.02", "E05.03"}


def main():
    previous_raw = subprocess.check_output(["git", "show", f"{BASELINE}:{PREVIOUS}"], cwd=ROOT)
    previous = json.loads(previous_raw)
    assert previous["open_nodes"] == 20 and previous["formal_node_closures"] == 0
    assert previous["cumulative_direct_role_or_exclusion_review_count"] == 18
    assert set(previous["remainder_without_direct_role_or_exclusion_contrasts"]) == TARGETS
    raw = (ROOT / EXCLUSIONS).read_bytes()
    result = json.loads(raw)
    assert result["baseline"] == BASELINE
    assert set(result["nodes_with_direct_item_exclusions_only"]) == TARGETS
    assert len(set(result["distinct_publisher_items"])) == 2
    assert result["direct_positive_target_releases"] == 0 == result["formal_node_closures"]
    assert result["scientific_payloads_fetched"] == 0 and result["g2"] == "open"
    assert set(result["parent_child_substantive_scope_still_open"]) == {"E05.03.01", "E05.03.01.02"}
    tree = json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:02_taxonomy/m1/candidate_nodes.json"], cwd=ROOT))
    actual_open = {node["node_id"] for node in tree["nodes"] if node["node_id"].count(".") == 1
                   and node.get("scientific_containment_status") == "open_boundary_conflict"}
    assert len(actual_open) == previous["open_nodes"] and TARGETS <= actual_open
    print(json.dumps({"baseline": BASELINE, "previous_trace": PREVIOUS,
                      "previous_trace_sha256": sha256(previous_raw).hexdigest(),
                      "source_review": {"path": EXCLUSIONS, "sha256": sha256(raw).hexdigest()},
                      "open_nodes": len(actual_open), "new_direct_exclusion_only": sorted(TARGETS),
                      "direct_role_or_exclusion_review_count": 18 + len(TARGETS),
                      "current_positive_scope_unresolved": sorted({"A12.04", *TARGETS}),
                      "unresolved_parent_child": result["parent_child_substantive_scope_still_open"],
                      "formal_node_closures": 0, "g2": "open"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
