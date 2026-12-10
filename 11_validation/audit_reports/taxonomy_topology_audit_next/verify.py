"""Independently trace taxonomy paths from fixed published candidate snapshots."""

from collections import Counter, defaultdict, deque
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAXONOMY = ROOT / "02_taxonomy"
BASELINE = "5c1025d6987cca7ecfe257d4dd4e000fdf4f357b"
ID_PATTERN = re.compile(r"[AE](?:-ROOT|[0-9]{2}(?:\.[0-9]{2})*)")
SEP = " > "


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(rows, tracks, representation):
    registry = {}
    roots = {}
    for row in rows:
        node = row["node_id"]
        scheme = row["scheme"]
        if node in registry:
            raise ValueError("duplicate_node_identity")
        if scheme not in tracks or not ID_PATTERN.fullmatch(node) or node[0] != scheme:
            raise ValueError("invalid_candidate_path_id")
        registry[node] = row
        if row["parent_id"] in (None, ""):
            if scheme in roots or node != scheme + "-ROOT":
                raise ValueError("unexpected_root")
            roots[scheme] = node
    if set(roots) != set(tracks):
        raise ValueError("missing_expected_root")

    children = defaultdict(list)
    for node, row in registry.items():
        parent = row["parent_id"]
        scheme = row["scheme"]
        if parent not in (None, ""):
            if parent not in registry:
                raise ValueError("missing_parent")
            if registry[parent]["scheme"] != scheme:
                raise ValueError("cross_track_parent")
            children[parent].append(node)

    visited_paths = {}
    depths = Counter()
    levels = Counter()
    queue = deque((root, (root,)) for root in roots.values())
    while queue:
        node, path = queue.popleft()
        if node in visited_paths:
            raise ValueError("cycle_or_multiple_routes")
        visited_paths[node] = path
        row = registry[node]
        depth = len(path) - 1
        levels[depth] += 1
        depths[row["scheme"]] = max(depths[row["scheme"]], depth)
        queue.extend((child, (*path, child)) for child in children[node])
    if set(visited_paths) != set(registry):
        raise ValueError("cycle_or_unreachable_component")

    for node, path in visited_paths.items():
        row = registry[node]
        if len(path) == 2 and "." in node:
            raise ValueError("invalid_inherited_index")
        if len(path) > 2 and node.rpartition(".")[0] != path[-2]:
            raise ValueError("invalid_inherited_index")
        human_path = SEP.join(registry[key]["name_zh"] for key in path)
        if representation == "historical":
            if (row["path_ids"], row["path_zh"], row["level"]) != (SEP.join(path), human_path, len(path) - 1):
                raise ValueError("historical_path_or_depth_disagrees")
            if (row["child_count"], row["is_leaf"]) != (len(children[node]), not children[node]):
                raise ValueError("historical_child_count_disagrees")
        else:
            if row["path"] != human_path:
                raise ValueError("candidate_path_disagrees")
            if set(row["child_ids"]) != set(children[node]) or len(row["child_ids"]) != len(children[node]):
                raise ValueError("candidate_child_links_disagree")
            expected_peers = set(children[row["parent_id"]]) - {node}
            if set(row["peer_ids"]) != expected_peers or len(row["peer_ids"]) != len(expected_peers):
                raise ValueError("candidate_peer_links_disagree")

    return {
        "nodes": dict(sorted(Counter(row["scheme"] for row in rows).items())),
        "leaves": dict(sorted(Counter(registry[key]["scheme"] for key in registry if not children[key]).items())),
        "maximum_depth": dict(sorted(depths.items())),
        "levels": dict(sorted(levels.items())),
        "edges": len(rows) - len(roots),
        "cycles_or_unreachable": 0,
        "unexpected_roots": 0,
        "invalid_paths": 0,
    }


def verify_history(old_rows, new_rows, manifest):
    if manifest["formal_migration"] or manifest["key_type"] != "research_node_id":
        raise ValueError("unexpected_formal_migration_scope")
    old = {row["node_id"]: row["path_zh"] for row in old_rows}
    new = {row["node_id"]: row["path"] for row in new_rows}
    traced = {}
    destinations = set()
    for item in manifest["historical_paths"]:
        node = item["old_node_id"]
        if node in traced or old.get(node) != item["old_path"]:
            raise ValueError("historical_source_changed")
        traced[node] = item["action"]
        if not item["targets"]:
            raise ValueError("missing_candidate_destination")
        for target in item["targets"]:
            key = target["node_id"]
            if key not in new or new[key] != target["path"]:
                raise ValueError("candidate_destination_changed")
            destinations.add(key)
    if set(traced) != set(old) or destinations | set(manifest["added"]) != set(new):
        raise ValueError("migration_inventory_incomplete")
    return {"historical_paths": len(traced), "added_candidates": len(manifest["added"]),
            "actions": dict(sorted(Counter(traced.values()).items())),
            "formal_migration_accepted": False}


def reject_fixtures():
    rows = [
        {"node_id": "A-ROOT", "scheme": "A", "name_zh": "根", "parent_id": None, "path": "根",
         "child_ids": ["A01"], "peer_ids": []},
        {"node_id": "A01", "scheme": "A", "name_zh": "枝", "parent_id": "A-ROOT", "path": "根 > 枝",
         "child_ids": ["A01.01"], "peer_ids": []},
        {"node_id": "A01.01", "scheme": "A", "name_zh": "叶", "parent_id": "A01", "path": "根 > 枝 > 叶",
         "child_ids": [], "peer_ids": []},
        {"node_id": "E-ROOT", "scheme": "E", "name_zh": "根", "parent_id": None, "path": "根",
         "child_ids": [], "peer_ids": []},
    ]
    check(rows, "AE", "candidate")
    corruptions = [
        ("detached_cycle", [(1, "parent_id", "A01.01")], "cycle_or_unreachable_component"),
        ("orphan", [(2, "parent_id", "A02")], "missing_parent"),
        ("cross_track_parent", [(2, "parent_id", "E-ROOT")], "cross_track_parent"),
        ("duplicate", [(2, "node_id", "A01")], "duplicate_node_identity"),
        ("unregistered_root", [(2, "parent_id", None)], "unexpected_root"),
        ("label_path_disagrees", [(2, "path", "根 > 错误")], "candidate_path_disagrees"),
        ("child_index_disagrees", [(1, "child_ids", [])], "candidate_child_links_disagree"),
        ("peer_index_disagrees", [(1, "peer_ids", ["A01.01"])], "candidate_peer_links_disagree"),
        ("inherited_index_invalid", [(2, "node_id", "A02.01"), (1, "child_ids", ["A02.01"])], "invalid_inherited_index"),
    ]
    rejected = {}
    for label, changes, expected in corruptions:
        modified = deepcopy(rows)
        for index, key, value in changes:
            modified[index][key] = value
        try:
            check(modified, "AE", "candidate")
        except ValueError as error:
            if str(error) != expected:
                raise
            rejected[label] = str(error)
        else:
            raise ValueError(f"fixture accepted: {label}")
    return rejected


def run():
    a = TAXONOMY / "phase_03/baseline/taxonomy_a.json"
    e = TAXONOMY / "phase_03/baseline/taxonomy_e.json"
    m1 = TAXONOMY / "m1/candidate_nodes.json"
    history = TAXONOMY / "m1/node_history.json"
    first, second, candidate = (load(path)["nodes"] for path in (a, e, m1))
    results = {
        "phase03_A": check(first, "A", "historical"),
        "phase03_E": check(second, "E", "historical"),
        "m1_candidate": check(candidate, "AE", "candidate"),
    }
    return {"baseline": BASELINE, "snapshots": results, "history_linkage": verify_history(first+second, candidate, load(history)),
            "input_hashes": {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in (a, e, m1, history)},
            "synthetic_rejections": reject_fixtures(), "formal_codes_verified": 0, "scientific_containment_verdicts": 0}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
