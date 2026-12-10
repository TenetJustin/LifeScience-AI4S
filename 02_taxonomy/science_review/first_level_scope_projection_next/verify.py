"""Replay the first six top-level scopes at a common immutable baseline."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "07cb124ce765d277cece1598f916a35cef514774"
REVIEW = "02_taxonomy/science_review"
TREE = "02_taxonomy/m1/candidate_nodes.json"
PAST = f"{REVIEW}/proposal_scope.json"
GROUPS = {
    "organism_function_and_behavior": (f"{REVIEW}/g2_batch40", "proposed_edits.json", {"A04", "E01"}),
    "ecology": ("11_validation/audit_reports/ecology_top_level_boundaries_next", "scope_candidates.json", {"A06", "E02"}),
    "human_medicine_and_health": (f"{REVIEW}/health_top_level_boundaries_next", "preview.json", {"A07", "E03"}),
}
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def pointer(doc, path):
    for item in path.strip("/").split("/"):
        doc = doc[int(item)] if isinstance(doc, list) else doc[item]
    return doc


def apply_scoped_fields(nodes, earlier, updates):
    projected = deepcopy(nodes)
    history = {}
    for group, node_id, field, before, after in updates:
        key = (node_id, field)
        if key in history:
            raise ValueError(f"Overlapping candidate field: {key}")
        if node_id not in GROUPS[group][2] or field not in FIELDS:
            raise ValueError("Scope update extends beyond the audited node and field set")
        original = nodes[node_id]
        if before != original[field] or not after.strip():
            raise ValueError(f"Stale before-value or empty text: {key}")
        history[key] = {
            "review_group": group,
            "canonical_before": before,
            "earlier_unadopted": earlier[node_id]["proposed"][field],
            "candidate_value": after,
        }
        projected[node_id][field] = after
    for node_id in {key[0] for key in history}:
        node = projected[node_id]
        if node["candidate_inclusion"] == node["candidate_exclusion"] or node["candidate_definition"] == node["candidate_exclusion"]:
            raise ValueError(f"Candidate still repeats its exclusion: {node_id}")
    return projected, history


def main():
    canon_body = pinned(TREE)
    earlier_body = pinned(PAST)
    tree = json.loads(canon_body)
    assert tree["g2"] == "open" and tree["version"] == "m1-draft.1"
    raw_prior = json.loads(earlier_body)
    earlier = {node["node_id"]: node for node in raw_prior["nodes"]}
    nodes = {node["node_id"]: node for node in tree["nodes"] if node["parent_id"] in ("A-ROOT", "E-ROOT")}
    assert Counter(node["scheme"] for node in nodes.values()) == {"A": 15, "E": 7}
    assert all(node["candidate_definition"] == node["candidate_exclusion"] for node in nodes.values())
    manifests = {}
    updates = []
    for group, (folder, filename, ids) in GROUPS.items():
        source_path = f"{folder}/{filename}"
        check_path = f"{folder}/verification.json"
        source = (ROOT / source_path).read_bytes()
        receipt = (ROOT / check_path).read_bytes()
        data = json.loads(source)
        check = json.loads(receipt)
        assert data["baseline"] == check["baseline"] == BASE
        manifests[group] = {"proposal_path": source_path, "proposal_sha256": sha256(source).hexdigest(),
                            "replay_receipt": check_path, "receipt_sha256": sha256(receipt).hexdigest()}
        if group == "organism_function_and_behavior":
            assert data["status"] == "proposed_not_applied" and not data["tree_codes_or_paths_changed"]
            assert set(data["affected_first_level"]) == ids
            for older in data["replaced_prior_proposal"]:
                assert older == earlier[older["node_id"]]
            parts = [(row["node_id"], row["field"], row["before"], row["after"]) for row in data["changes"]]
        elif group == "ecology":
            assert data["auto_apply"] is False and data["g2"] == "open"
            assert data["current_tree_sha256"] == sha256(canon_body).hexdigest()
            assert data["prior_unadopted_proposal_sha256"] == sha256(earlier_body).hexdigest()
            parts = []
            for proposal in data["proposals"]:
                key = proposal["node_id"]
                assert nodes[key] == pointer(tree, proposal["current_node"]["pointer"])
                assert earlier[key] == pointer(raw_prior, proposal["prior_unadopted_proposal"]["pointer"])
                parts.extend((key, field, nodes[key][field], after)
                             for field, after in proposal["eligible_for_field_review"].items())
        else:
            assert data["limits"]["formal_changes"] == 0 and data["limits"]["g2"] == "open"
            parts = []
            for key, fields in data["candidate_fields"].items():
                for field, info in fields.items():
                    assert info["earlier_unadopted_candidate"] == earlier[key]["proposed"][field]
                    parts.append((key, field, info["before"], info["candidate"]))
        assert {part[0] for part in parts} == ids
        updates.extend((group, *part) for part in parts)

    projected, history = apply_scoped_fields(nodes, earlier, updates)
    unaffected = [node for node in sorted(projected) if projected[node] == nodes[node]]
    assert len(unaffected) == 16 and len(history) == 14
    actual = sorted(set(nodes) - set(unaffected))
    assert actual == ["A04", "A06", "A07", "E01", "E02", "E03"]
    sentinel = updates[0]
    failures = {
        "competing_edit": updates + [sentinel],
        "stale_original": [(sentinel[0], sentinel[1], sentinel[2], "", sentinel[4])],
        "cross_branch_edit": [(sentinel[0], "A14", sentinel[2], sentinel[3], sentinel[4])],
    }
    for name, invalid in failures.items():
        try:
            apply_scoped_fields(nodes, earlier, invalid)
        except ValueError:
            continue
        raise AssertionError(f"Invalid candidate passed: {name}")

    active = [{"node_id": node_id, "parent": nodes[node_id]["parent_id"],
               "review_fields": {field: history[node_id, field] for field in sorted(FIELDS) if (node_id, field) in history}}
              for node_id in actual]
    result = {"baseline": BASE, "status": "research_preview",
              "canonical_top_level_nodes": len(nodes), "reviewed_top_level_nodes": actual,
              "candidate_field_count": len(history), "other_top_level_nodes_without_this_review": unaffected,
              "sources": manifests, "field_review": active, "rejected_synthetic_controls": list(failures),
              "limits": {"formal_changes": 0, "approved_codes": 0, "automatic_conversion": False, "g2": "open"}}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
