"""Compose checked candidate fields in memory, retaining the historical registries."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
TREE = REVIEW.parent / "m1"
NODE_REGISTRY = "m1_candidate_nodes"
CONFLICT_REGISTRY = "m1_conflict_review"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def patch_changes(tree_version, through):
    for number in range(8, through + 1):
        batch = f"g2_batch{number}"
        patch = read(REVIEW / batch / "proposed_edits.json")
        if patch["candidate_version"] != tree_version or patch["status"] != "proposed_not_applied":
            raise ValueError(f"{batch}: invalid candidate state")
        for change in patch["changes"]:
            yield patch["scientific_issue"], change

    scope = read(REVIEW / "candidate_scope_batch8" / "overlay.json")
    if (scope["candidate_tree_version"] != tree_version or scope["status"] != "candidate_only"
            or scope["candidate_tree_sha256"] != digest(TREE / "candidate_nodes.json")):
        raise ValueError("scope overlay has a different candidate basis")
    for node in scope["nodes"]:
        if node["previous"].keys() != node["proposed"].keys():
            raise ValueError(f"{node['node_id']}: mismatched scope fields")
        for field, before in node["previous"].items():
            yield "specialist_case_scope", {
                "registry": NODE_REGISTRY, "id": node["node_id"], "field": [field],
                "before": before, "after": node["proposed"][field],
            }


def compose(baseline, changes):
    preview = deepcopy(baseline)
    staged = {}
    for issue, change in changes:
        registry, record, fields = change["registry"], change["id"], change["field"]
        address = (registry, record, *fields)
        if address in staged:
            owner = staged[address]
            raise ValueError(f"overlapping candidate fields: {'.'.join(address)} ({owner}, {issue})")
        target = preview[registry][record]
        *parents, field = fields
        for parent in parents:
            target = target[parent]
        if target[field] != change["before"] or change["before"] == change["after"]:
            raise ValueError(f"invalid candidate precondition: {'.'.join(address)} ({issue})")
        target[field] = change["after"]
        staged[address] = issue
    return preview, staged


def ancestors(nodes, node_id):
    chain = []
    while (parent := nodes[node_id]["parent_id"]) is not None:
        if parent in chain or node_id not in nodes[parent]["child_ids"]:
            raise ValueError(f"ancestor path is inconsistent for {node_id}")
        chain.append(parent)
        node_id = parent
    return list(reversed(chain))


def rejected_examples():
    starting = {NODE_REGISTRY: {"A-fixture": {"candidate_definition": "abc"}}}
    valid = {"registry": NODE_REGISTRY, "id": "A-fixture", "field": ["candidate_definition"],
             "before": "abc", "after": "xyz"}
    cases = [
        ("overlapping candidate fields", [("one", valid), ("two", valid)]),
        ("invalid candidate precondition", [("one", {**valid, "before": "missing"})]),
    ]
    for expected, changes in cases:
        try:
            compose(starting, changes)
        except ValueError as error:
            if not str(error).startswith(expected):
                raise
        else:
            raise ValueError(f"invalid candidate accepted: {expected}")
    return [case for case, _ in cases]


def run(want_preview, through):
    tree = read(TREE / "candidate_nodes.json")
    conflict_list = read(TREE / "conflict_review.json")
    if tree["g2"] != "open" or tree["version"] != conflict_list["version"]:
        raise ValueError("candidate registries differ in version or review status")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    conflicts = {item["issue_id"]: item for item in conflict_list["items"]}
    before = {NODE_REGISTRY: nodes, CONFLICT_REGISTRY: conflicts}
    candidate, fields = compose(before, patch_changes(tree["version"], through))
    changed_nodes = sorted({key[1] for key in fields if key[0] == NODE_REGISTRY})
    affected = {node: ancestors(candidate[NODE_REGISTRY], node) for node in changed_nodes}
    summary = {
        "result": "candidate_fields_replayed_together",
        "registry_sha256": {name: digest(TREE / name) for name in ("candidate_nodes.json", "conflict_review.json")},
        "candidate_version": tree["version"],
        "counts_by_source": dict(Counter(fields.values())),
        "changed_fields": len(fields),
        "changed_nodes": len(changed_nodes),
        "affected_ancestor_paths": affected,
        "rejected_fixtures": rejected_examples(),
        "automatic_conversion": False,
        "applied_to_registry": False,
        "g2": "open",
    }
    if want_preview:
        summary["nodes_and_ancestors"] = {
            node: {field: candidate[NODE_REGISTRY][node][field] for field in (
                "path", "candidate_definition", "candidate_inclusion", "candidate_exclusion", "family_boundary",
            )}
            for node in sorted(set(affected) | {parent for chain in affected.values() for parent in chain})
        }
        summary["conflict_rules"] = {
            issue: candidate[CONFLICT_REGISTRY][issue]["m1_rule"]
            for issue in sorted({address[1] for address in fields if address[0] == CONFLICT_REGISTRY})
        }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Show changed nodes, effective ancestor context and conflict rules")
    parser.add_argument("--through", type=int, choices=(11, 12, 13), default=11,
                        help="Select a preserved preview checkpoint by last reviewed batch")
    args = parser.parse_args()
    print(json.dumps(run(args.preview, args.through), ensure_ascii=False, indent=2))
