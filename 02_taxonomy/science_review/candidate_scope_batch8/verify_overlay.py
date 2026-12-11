"""Verify the evidence-backed scope overlay and optionally render a research preview."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAXONOMY = HERE.parents[1]
REVIEW = HERE.parent
ALLOWED_FIELDS = {"candidate_inclusion", "family_boundary"}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verified_preview():
    overlay = load_json(HERE / "overlay.json")
    tree_path = TAXONOMY / "m1/candidate_nodes.json"
    assert sha256(tree_path.read_bytes()).hexdigest() == overlay["candidate_tree_sha256"]
    original = load_json(tree_path)
    assert original["version"] == overlay["candidate_tree_version"]
    assert overlay["status"] == "candidate_only" and overlay["gate"] == "G2_open"
    assert overlay["formal_codes_assigned"] == 0 and not overlay["automatic_cross_track_conversion"]

    nodes = {row["node_id"]: row for row in original["nodes"]}
    previous_review = {row["node_id"] for row in load_json(REVIEW / "proposal_scope.json")["nodes"]}
    mappings = {
        row["row"]: row
        for line in (REVIEW / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
        for row in [json.loads(line)]
    }
    cases = {
        batch: {row["id"]: row for row in load_json(REVIEW / batch / "review.json")["cases"]}
        for batch in {row["source_batch"] for row in overlay["nodes"]}
    }
    touched = set()
    for row in overlay["nodes"]:
        node_id, fields = row["node_id"], row["proposed"]
        assert node_id not in touched and node_id not in previous_review
        assert set(fields) == set(row["previous"]) == ALLOWED_FIELDS
        node = nodes[node_id]
        assert node["parent_id"] in nodes and not node["child_ids"]
        assert all(node[field] == row["previous"][field] and value != node[field]
                   for field, value in fields.items())

        mapping = mappings[row["mapping_row"]]
        assert node_id in (mapping["a"], mapping["e"])
        assert mapping["status"] == "under_scientific_review"
        assert not mapping["usable_for_automatic_conversion"] and not mapping["exact_match_authorized"]
        reviewed = cases[row["source_batch"]]
        assert row["supporting_cases"] and row["contrast_cases"]
        assert all(node_id in reviewed[case]["primary_paths"] for case in row["supporting_cases"])
        assert all(node_id not in reviewed[case]["primary_paths"] for case in row["contrast_cases"])
        node.update(fields)
        touched.add(node_id)

    return original, {
        "base_version": overlay["candidate_tree_version"],
        "candidate_scopes_checked": len(touched),
        "scope_fields_updated_in_preview": len(touched) * len(ALLOWED_FIELDS),
        "mapping_scopes_referenced": sorted({row["mapping_row"] for row in overlay["nodes"]}),
        "formal_code_changes": 0,
        "G2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Print the research preview instead of the check summary")
    args = parser.parse_args()
    preview, summary = verified_preview()
    print(json.dumps(preview if args.preview else summary, ensure_ascii=False, indent=2))
