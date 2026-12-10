"""Recheck the S03 observational scopes and candidate preconditions offline."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
CELL = ["A03.02.01", "E01.05.02.01"]
WHOLE = ["A04.04.01", "E01.07.02.01"]
OUTCOMES = {
    "cell_state_proxy": (CELL, "cell_topic_candidate_with_proxy_limit"),
    "localized_tissue_age_association": ([], "hold_specific_tissue_scope"),
    "individual_integrated_function_over_time": (WHOLE, "organism_ageing_scope_candidate"),
    "unbound_cohort_program": ([], "hold_unknown_cohort_release"),
    "age_without_target_outcome": ([], "hold_no_ageing_outcome"),
    "unbound_coequal_scales": ([], "hold_mixed_scale_without_primary_result"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(patch, nodes, conflicts):
    staged = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    fields = set()
    for edit in patch["changes"]:
        check(edit["id"] in {*CELL, *WHOLE, "S03"}, "keep clinical and tissue leaves separate")
        target = staged[edit["registry"]][edit["id"]]
        *parents, key = edit["field"]
        for parent in parents:
            target = target[parent]
        identity = (edit["registry"], edit["id"], *parents, key)
        check(identity not in fields, identity)
        check(target[key] == edit["before"] and edit["before"] != edit["after"], identity)
        target[key] = edit["after"]
        fields.add(identity)
    updated_nodes = staged["m1_candidate_nodes"]
    for node in CELL:
        check("不能自动确证细胞衰老" in updated_nodes[node]["candidate_exclusion"], node)
    for node in WHOLE:
        check("同一个体重复观测" in updated_nodes[node]["candidate_inclusion"], node)
    return len(fields)


def verify_sources(rows):
    check(len({r["id"] for r in rows}) == len(rows), "unique receipts")
    used = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for r in used.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["version_or_snapshot"], r["id"])
    for prefix, pmid in (("DIMRI", "7568133"), ("SKIN_THICKNESS", "7999594"), ("AEROBIC", "16043637")):
        check(used[f"{prefix}_NLM_LOOKUP"]["observed"]["matched_pmids"] == [pmid], prefix)
        check(used[f"{prefix}_NLM"]["observed"]["pmid"] == pmid, prefix)
    aerobic = used["AEROBIC_NLM"]["observed"]
    check(aerobic["serial_individual_observation"] and aerobic["derived_change_rate"], "individual measurements and rate")
    check(used["SENNET_EVIDENCE_LIMIT"]["observed"]["doi"] == "10.1038/s41580-024-00738-8", "source for marker context")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"] and review["issue"] == patch["scientific_issue"] == "S03", "baseline")
    check(tree["version"] == patch["candidate_version"] == review["candidate_version"], "version")
    check(tree["g2"] == review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False and review["automatic_conversion"] is False, "scope")
    fields = replay_patch(patch, nodes, conflicts)
    evidence = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(evidence)
    proposals = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
    originals = {r["row"]: r for r in map(json.loads, proposals)}
    for row in review["candidate_mappings"]:
        upstream = originals[row["row"]]
        check(row["pair"] == [upstream["a"], upstream["e"]], row["row"])
        check(row["status"] == upstream["proposed_relation"] == "conditional_same_scope", row["row"])
        check(upstream["usable_for_automatic_conversion"] is False, row["row"])
    cases = review["cases"]
    check(len({r["id"] for r in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys() and set(case["nodes"]) <= nodes.keys(), cid)
        check((case["nodes"], case["disposition"]) == OUTCOMES[case["scope"]], cid)
        check(case["identity"] is None and case["data_version"] is None, cid)
        if case["scope"] == "cell_state_proxy":
            check(case["evidence_level"] == "observed_proxy", cid)
    return {
        "result": "passed_candidate_scales_source_provenance_and_case_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(evidence),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
