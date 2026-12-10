"""Link the new bounded reviews to the frozen twenty open level-two boundary records."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "8a125893bb43afdc23e9fa00577d64372306365a"
ORIGINAL = "11_validation/audit_reports/phase03_level_two_acceptance_next/verification.json"
TREE = "02_taxonomy/m1/candidate_nodes.json"
PLANTS = "02_taxonomy/science_review/plant_observation_scope_next"
FOREST = "02_taxonomy/science_review/g2_batch49"
AUXILIARY = "11_validation/audit_reports/auxiliary_cross_track_scope_closure_next"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def read(path):
    raw = (ROOT / path).read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def verify_review_link(identifier, entries, payload):
    if identifier not in entries:
        raise ValueError("Review does not bind a node from the frozen open set")
    if not payload["path"] or not payload["sha256"]:
        raise ValueError("Missing reproducible review receipt")
    return payload


def main():
    original = pinned(ORIGINAL)
    baseline = json.loads(original)
    tree = json.loads(pinned(TREE))
    assert tree["g2"] == baseline["g2"] == "open"
    assert baseline["status"] == "structural_completion_science_pending"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    frozen = {key for track in baseline["results"].values() for key in track["open_boundary_ids"]}
    assert len(frozen) == 20 and all(nodes[key]["scientific_containment_status"] == "open_boundary_conflict"
                                         for key in frozen)
    assert Counter(nodes[key]["scheme"] for key in frozen) == {"A": 10, "E": 10}

    plant, plant_sha = read(f"{PLANTS}/verification.json")
    assert plant["baseline"] == BASELINE and not plant["limits"]["node_full_acceptance"]
    these_plants = plant["scoped_open_level_two_nodes"]
    assert set(these_plants) == {"A05.01", "E01.07"}
    for key, draft in these_plants.items():
        assert draft["policy"] == "local_scope_note_only" and draft["previous"] == nodes[key][draft["field"]]

    forest, forest_sha = read(f"{FOREST}/verification.json")
    forest_plan, _ = read(f"{FOREST}/review.json")
    forest_draft, _ = read(f"{FOREST}/proposed_edits.json")
    assert forest["baseline"] == forest_plan["baseline"] == forest_draft["baseline"] == BASELINE
    assert forest_plan["g2"] == "open" and not forest_plan["formal_acceptance"]
    assert set(forest_plan["open_level_two"]) == {"A08.08", "E02.03"}
    change, = forest_draft["changes"]
    assert change["node_id"] == "A08.08" and change["before"] == nodes["A08.08"][change["field"]]

    aux, aux_sha = read(f"{AUXILIARY}/verification.json")
    aux_plan, _ = read(f"{AUXILIARY}/review.json")
    assert aux["baseline"] == aux_plan["baseline"] == BASELINE
    assert {item["node"] for item in aux_plan["targets"]} == {"A00.01", "E00.01"}
    assert aux_plan["g2"] == "open" and not aux_plan["apply_to_tree"]

    links = {}
    for folder, digest, levels in (
        (PLANTS, plant_sha, {"A05.01": "local_scope_fragment", "E01.07": "local_scope_fragment"}),
        (FOREST, forest_sha, {"A08.08": "local_scope_candidate", "E02.03": "adjacent_scope_evidence"}),
        (AUXILIARY, aux_sha, {"A00.01": "local_auxiliary_scope_candidate", "E00.01": "local_auxiliary_scope_candidate"}),
    ):
        for identifier, result in levels.items():
            if identifier in links:
                raise ValueError("Open node is covered by two overlapping stage links")
            links[identifier] = verify_review_link(identifier, frozen,
                {"path": f"{folder}/verification.json", "sha256": digest, "status": result})
    assert len(links) == 6
    try:
        verify_review_link("E01.07.03.02", frozen, links["E01.07"])
    except ValueError:
        pass
    else:
        raise AssertionError("A descendant was incorrectly counted as a reviewed second-level identification")

    result = {"baseline": BASELINE, "source_inventory": ORIGINAL, "source_inventory_sha256": sha256(original).hexdigest(),
              "tracked_open_nodes": len(frozen), "scoped_reviews_this_round": links,
              "other_open_nodes_this_round": sorted(frozen - links.keys()),
              "formal_node_closures": 0, "g2": "open"}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
