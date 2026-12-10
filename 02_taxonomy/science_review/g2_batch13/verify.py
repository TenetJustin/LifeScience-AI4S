"""Replay the S10 candidate edits, source-state checks and scope cases offline."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
WHOLE = ["A03.03.02", "E01.06.01.02"]
ORGAN = ["A03.03.04", "E01.06.01.04"]
OUTCOMES = {
    "whole_embryo_reference": (WHOLE, "whole_embryo_candidate"),
    "independent_organ_development_result": (ORGAN, "organ_scientific_scope_candidate"),
    "parent_organ_labels": ([], "hold_component_identity"),
    "method_score_only": ([], "hold_method_asset_scope"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(patch, nodes, conflicts):
    registries = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    fields = set()
    for edit in patch["changes"]:
        target = registries[edit["registry"]][edit["id"]]
        *parents, field = edit["field"]
        for parent in parents:
            target = target[parent]
        address = (edit["registry"], edit["id"], *parents, field)
        check(address not in fields, address)
        check(target[field] == edit["before"] and edit["before"] != edit["after"], address)
        target[field] = edit["after"]
        fields.add(address)
    updated = registries["m1_candidate_nodes"]
    for node in WHOLE:
        check("跨样本阶段、同单位实测和模型估计" in updated[node]["candidate_inclusion"], node)
    for node in ORGAN:
        check("演示视图不自动生成器官主路径" in updated[node]["candidate_exclusion"], node)
    return len(fields)


def verify_sources(rows):
    check(len({row["id"] for row in rows}) == len(rows), "unique source ids")
    used = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for row in used.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["version_or_snapshot"], row["id"])
    article = used["EMBRYO_CROSSREF"]["observed"]
    check(article["doi"] == "10.1126/science.aag0053" and article["type"] == "journal-article", "embryo article identity")
    doi = used["MACAQUE_BRAIN_DATACITE"]["observed"]
    host = used["MACAQUE_BRAIN_NITRC_META"]["observed"]
    check(doi["doi"] == host["doi"] == "10.25790/bml0cm.177" and doi["type"] == "Dataset", "macaque dataset identity")
    check(doi["title"] == host["title"] and "2.0" in doi["title"] and doi["version_field"] is None, "macaque version distinction")
    check(host["deleted_template_visible"] is False, "ignore hidden generic notice")
    check(any(row["id"] == "CRL_ATLAS_DECLARED" and row["http_status"] == 503 for row in rows), "CRL actual access state")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"] and review["issue"] == patch["scientific_issue"] == "S10", "baseline")
    check(review["candidate_version"] == patch["candidate_version"] == tree["version"], "candidate version")
    check(review["g2"] == tree["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False and review["automatic_conversion"] is False, "scope")
    fields = replay_patch(patch, nodes, conflicts)
    rows = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(rows)

    proposals = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
    originals = {row["row"]: row for row in map(json.loads, proposals)}
    for row in review["candidate_mappings"]:
        upstream = originals[row["row"]]
        check(row["pair"] == [upstream["a"], upstream["e"]], row["row"])
        check(row["status"] == upstream["proposed_relation"] == "conditional_same_scope", row["row"])
        check(upstream["usable_for_automatic_conversion"] is False, row["row"])
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys() and set(case["primary_paths"]) <= nodes.keys(), cid)
        check((case["primary_paths"], case["disposition"]) == OUTCOMES[case["output"]], cid)
        check(case["version_field"] is None, cid)
        if case["kind"] == "registered_dataset":
            check(case["identity"] == used["MACAQUE_BRAIN_DATACITE"]["observed"]["doi"], cid)
        else:
            check(case["identity"] is None, cid)
    return {
        "result": "passed_artifact_scope_candidate_preconditions_and_case_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(rows),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
