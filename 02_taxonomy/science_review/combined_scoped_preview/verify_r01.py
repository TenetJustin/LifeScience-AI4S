"""Replay the prior combined taxonomy preview with the independent R01 proposal."""

import json

import verify as preview


GROUPS = "sibling_groups"
TECHNICAL_LIMIT = (
    "RDF、数据库或图谱的技术表达、多来源、多语言、多关系类型不能单独证明跨一级科学领域，"
    "也不能证明拆分影响共同科学用途。"
)


def summarize():
    tree = preview.read(preview.TREE / "candidate_nodes.json")
    conflicts = preview.read(preview.TREE / "conflict_review.json")
    before = {
        preview.NODE_REGISTRY: {node["node_id"]: node for node in tree["nodes"]},
        preview.CONFLICT_REGISTRY: {item["issue_id"]: item for item in conflicts["items"]},
        GROUPS: {row["rule"]: row for row in preview.read(preview.REVIEW / "group_reviews.json")[GROUPS]},
    }
    past = list(preview.patch_changes(tree["version"], 16))
    resolutions = preview.read(preview.HERE / "reconciliation_through14.json")["resolutions"]
    r01 = preview.read(preview.REVIEW / "g2_batch20" / "proposed_edits.json")
    if r01["status"] != "proposed_not_applied" or tree["g2"] != "open":
        raise ValueError("R01 must remain a candidate")
    retained = []
    for item in r01["same_field_history"]:
        for node_id in item["ids"]:
            field = item["field"]
            (existing,) = [change for issue, change in past if issue == "S13" and change["id"] == node_id
                           and change["field"] == field]
            (addition,) = [change for change in r01["changes"] if change["id"] == node_id
                           and change["field"] == field]
            if (existing["before"] != addition["before"] or TECHNICAL_LIMIT not in existing["after"]
                    or TECHNICAL_LIMIT not in addition["after"]):
                raise ValueError(f"lost technical carrier evidence at {node_id}")
            resolutions.append({"registry": addition["registry"], "id": node_id, "field": field,
                                "before": addition["before"], "after": addition["after"],
                                "alternatives": {"S13": existing["after"], "R01": addition["after"]},
                                "rationale": item["treatment"], "evidence": ["../g2_batch20/evidence_index.json"]})
            retained.append(node_id)
    if set(retained) != {"A00.01.01", "E00.01.01"}:
        raise ValueError("scope of reconciliation changed")
    changes = past + [("R01", change) for change in r01["changes"]]
    candidate, fields = preview.compose(before, preview.reconcile(changes, resolutions))
    touched = sorted({key[1] for key in fields if key[0] == preview.NODE_REGISTRY})
    return {
        "candidate_version": tree["version"],
        "status": "replayed_in_memory",
        "prior_fields": preview.run(False, 16)["changed_fields"],
        "replayed_fields": len(fields),
        "changed_nodes": len(touched),
        "r01_reconciled_s13_fields": retained,
        "same_position_conflicts": len(resolutions),
        "r01_covered_ancestor_paths": {node: preview.ancestors(candidate[preview.NODE_REGISTRY], node)
                                       for node in touched if node.startswith(("A00", "E00"))},
        "registry_changed": False,
        "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(summarize(), ensure_ascii=False, indent=2))
