"""Replay candidate changes and scoped S06 cases without modifying the research tree."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
PATHS = {
    "reproductive_or_maternal": ["A07.06.01", "E03.02.03.01"],
    "pediatric_or_neonatal": ["A07.06.02", "E03.02.03.02"],
    "geriatrics": ["A07.06.03", "E03.02.03.03"],
    "cardiovascular": ["A07.04.01", "E03.02.01.01"],
    "unbound_release": [],
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def patch_check(patch, nodes, conflicts):
    staged = {
        "m1_candidate_nodes": deepcopy(nodes),
        "m1_conflict_review": deepcopy(conflicts),
    }
    checked_fields = set()
    for change in patch["changes"]:
        target = staged[change["registry"]][change["id"]]
        *parents, field = change["field"]
        for key in parents:
            target = target[key]
        address = (change["registry"], change["id"], *parents, field)
        check(address not in checked_fields, address)
        check(target[field] == change["before"] and change["before"] != change["after"], address)
        target[field] = change["after"]
        checked_fields.add(address)
    updated_nodes = staged["m1_candidate_nodes"]
    for node_id in ("A07.06", "E03.02.03"):
        check("非阶段限定" in updated_nodes[node_id]["candidate_inclusion"], node_id)
        check("资格" in updated_nodes[node_id]["candidate_exclusion"], node_id)
    for node_id in ("A07.04", "E03.02.01"):
        check("保留器官路径" in updated_nodes[node_id]["candidate_exclusion"], node_id)
    new_rule = staged["m1_conflict_review"]["S06"]["m1_rule"]["decision"]
    check("年龄作为入组" in new_rule and "生命阶段须决定" in new_rule, "S06 scope")
    return len(checked_fields), staged


def verify_sources(rows):
    check(len({row["id"] for row in rows}) == len(rows), "unique receipts")
    used = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for row in used.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["version_or_snapshot"], row["id"])
    registry = used["SPRINT_CT_GOV"]["observed"]
    check(registry["nct_id"] == "NCT01206062" and registry["minimum_age"] == "50 Years", "SPRINT identity and age")
    check("CVD Death" in registry["primary_measure"], "SPRINT outcome")
    check(used["HAPO_DBGAP"]["observed"]["accession"] == "phs000096.v4.p1", "HAPO release")
    article_ids = {
        "HAPO_NLM": ("18463375", "10.1056/nejmoa0707943"),
        "NEONATE_CAP_NLM": ("16707748", "10.1056/nejmoa054065"),
        "SPRINTT_EXACT_NLM": ("35545258", "10.1136/bmj-2021-068788"),
        "SPRINT_75PLUS_NLM": ("27195814", "10.1001/jama.2016.7050"),
    }
    for key, expected in article_ids.items():
        observed = used[key]["observed"]
        check((observed["pmid"], observed["doi"]) == expected, key)
    return used


def run(preview=False):
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"] and review["candidate_version"] == patch["candidate_version"] == tree["version"], "candidate baseline")
    check(review["issue"] == patch["scientific_issue"] == "S06", "S06")
    check(review["g2"] == tree["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["formal_acceptance"] is False and review["automatic_conversion"] is False, "acceptance")
    check(review["asset_payloads_fetched"] == 0, "metadata-only review")
    fields_replayed, staged = patch_check(patch, nodes, conflicts)
    evidence = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(evidence)

    proposal_lines = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
    original = {row["row"]: row for row in map(json.loads, proposal_lines)}
    for row in review["candidate_mappings"]:
        upstream = original[row["row"]]
        check(row["pair"] == [upstream["a"], upstream["e"]], row["row"])
        check(row["status"] == upstream["proposed_relation"] == "conditional_same_scope", row["row"])
        check(upstream["usable_for_automatic_conversion"] is False, row["row"])

    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        kind = case["kind"]
        stage_role = case["stage_role"]
        principal = case["principal"]
        check(bool(case["source_ids"]) != (kind == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys(), cid)
        check(case["primary_paths"] == PATHS[principal] and set(case["primary_paths"]) <= nodes.keys(), cid)
        if stage_role == "explicit_stage_target_generic_organ_outcome":
            check(principal == "cardiovascular", cid)
            relations = case["cross_references"]
            check(len(relations) == 1 and relations[0]["pair"] == PATHS["geriatrics"], cid)
        else:
            check(not case["cross_references"], cid)
        if stage_role in {"unbound", "coequal"}:
            check(not case["primary_paths"], cid)
    if preview:
        return {
            "state": "research_candidate_preview",
            "candidate_nodes": {**tree, "nodes": list(staged["m1_candidate_nodes"].values())},
            "S06_conflict_preview": staged["m1_conflict_review"]["S06"],
        }
    return {
        "result": "passed_preconditions_read_only_patch_simulation_and_case_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields_replayed,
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Print the patched research candidate and S06 rule")
    args = parser.parse_args()
    print(json.dumps(run(args.preview), ensure_ascii=False, indent=2))
