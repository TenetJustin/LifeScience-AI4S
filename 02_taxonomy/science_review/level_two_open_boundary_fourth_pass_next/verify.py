"""Trace bounded reviews for the last four previously unlinked second-level nodes."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "ba93acc0241adab029fa39d63a191a3f1f374402"
SCIENCE = "02_taxonomy/science_review"
PREVIOUS = f"{SCIENCE}/level_two_open_boundary_third_pass_next/verification.json"
ORIGINAL = "11_validation/audit_reports/phase03_level_two_acceptance_next/verification.json"
STAGE = f"{SCIENCE}/life_stage_outcome_scope_next/verification.json"
MICRO = "11_validation/audit_reports/level_two_a12_04_next/verification.json"
ENGINEERING = f"{SCIENCE}/g2_batch52/verification.json"


def pinned(path):
    raw = subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)
    return json.loads(raw), sha256(raw).hexdigest()


def receipt(path):
    raw = (ROOT / path).read_bytes()
    report = json.loads(raw)
    assert report["baseline"] == BASELINE
    return report, {"path": path, "sha256": sha256(raw).hexdigest()}


def attach(reviewed, selected, path, scope):
    if not selected or not selected <= reviewed:
        raise ValueError("Current trace must use an unlinked open node")
    return {key: {**path, "scope_status": scope} for key in sorted(selected)}


def main():
    prev, prev_sha = pinned(PREVIOUS)
    original, _ = pinned(ORIGINAL)
    pending = set(prev["remainder_without_direct_trace"])
    assert pending == {"A07.06", "A12.04", "E05.02", "E05.03"}
    assert prev["open_nodes"] == 20 and prev["cumulative_scoped_review_count"] == 16
    assert prev["formal_node_closures"] == 0 and prev["g2"] == "open"
    tree, _ = pinned("02_taxonomy/m1/candidate_nodes.json")
    open_second_level = {row["node_id"] for row in tree["nodes"] if row["node_id"].count(".") == 1
                         and row.get("scientific_containment_status") == "open_boundary_conflict"}
    assert len(open_second_level) == 20 and pending <= open_second_level
    assert tree["g2"] == "open"
    assert {key for scheme in original["results"].values() for key in scheme["open_boundary_ids"]} == open_second_level

    stage, stage_ref = receipt(STAGE)
    assert stage["limits"]["g2"] == "open" and not stage["limits"]["apply_to_tree"]
    assert not stage["limits"]["formal_acceptance"] and len(stage["direct_role_contrasts"]) == 5
    micro, micro_ref = receipt(MICRO)
    assert micro["g2"] == "open" and not micro["tree_changed"]
    assert len(micro["public_contrasts"]) == 2 and micro["positive_target_asset_scopes_verified"] == 0
    engineering, engineering_ref = receipt(ENGINEERING)
    assert engineering["g2"] == "open" and not engineering["formal_acceptance"]
    assert engineering["direct_positive_engineering_releases"] == 0
    assert engineering["candidate_fields_changed"] == 0 == engineering["formal_node_closures"]
    assert (engineering["historical_old_node"], engineering["candidate_current_node"]) == ("E05.03.01.01", "E05.02.03")
    direct = attach(pending, {stage["target"]}, stage_ref, "scoped_life_stage_and_deliverable_contrasts")
    direct.update(attach(pending, {micro["target"]}, micro_ref, "negative_scope_contrasts_only"))
    structural = attach(pending, set(engineering["nodes_with_limited_safe_unit_evidence"]),
                        engineering_ref, "structural_migration_and_natural_unit_evidence")
    assert direct.keys().isdisjoint(structural) and direct.keys() | structural.keys() == pending
    try:
        attach(pending, {"E04.05"}, micro_ref, "wrong_duplicate")
    except ValueError:
        pass
    else:
        raise AssertionError("An earlier review was counted a second time")
    print(json.dumps({"baseline": BASELINE, "previous_trace": PREVIOUS, "previous_trace_sha256": prev_sha,
                      "open_nodes": 20, "new_direct_role_or_exclusion_reviews": direct,
                      "new_structural_and_unit_only_reviews": structural,
                      "cumulative_direct_role_or_exclusion_review_count": 16 + len(direct),
                      "cumulative_nodes_with_bounded_review": 16 + len(direct) + len(structural),
                      "remainder_without_direct_role_or_exclusion_contrasts": sorted(structural),
                      "current_round_without_positive_target_coverage": sorted({"A12.04", *structural}),
                      "formal_node_closures": 0, "g2": "open", "rejected_fixtures": ["old_review_double_count"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
