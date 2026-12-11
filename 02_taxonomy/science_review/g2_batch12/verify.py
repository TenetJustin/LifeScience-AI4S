"""Recheck S13 candidate scopes, exact-version evidence and held mappings."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
OUTCOMES = {
    "controlled_concepts": (["A10.06.01", "E06.04.01.01"], "knowledge_representation_candidate"),
    "metadata_specification": (["A10.06.02", "E06.04.01.02"], "metadata_standard_scope"),
    "data_governance_evaluation": (["A10.06.03", "E06.04.02"], "quality_evaluation_candidate"),
    "domain_species_distribution": (["A06.03.03", "E02.02.01.03"], "species_distribution_scope_candidate"),
    "unbound_graph_scope": ([], "hold_auxiliary_scope"),
    "ordinary_management_record": ([], "hold_no_governance_evaluation"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(patch, nodes, conflicts):
    registries = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    fields = set()
    for change in patch["changes"]:
        target = registries[change["registry"]][change["id"]]
        *parent_keys, key = change["field"]
        for parent in parent_keys:
            target = target[parent]
        address = (change["registry"], change["id"], *parent_keys, key)
        check(address not in fields, address)
        check(target[key] == change["before"] and change["before"] != change["after"], address)
        target[key] = change["after"]
        fields.add(address)
    updated = registries["m1_candidate_nodes"]
    for node in ("A00.01.01", "E00.01.01"):
        check("不能单独证明跨一级科学领域" in updated[node]["candidate_exclusion"], node)
    for node in ("A10.06.01", "E06.04.01.01"):
        check("具体科学对象的事实与关联按科学内容归类" in updated[node]["candidate_inclusion"], node)
    return len(fields)


def verify_sources(rows):
    check(len({r["id"] for r in rows}) == len(rows), "unique receipts")
    used = {r["id"]: r for r in rows if r["used_for_adjudication"]}
    for r in used.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["version_or_snapshot"], r["id"])
    pack = used["AGROVOC_RELEASE_PACKAGE"]["observed"]
    check(pack["id"] == "4786ee05-c4c6-46c3-b4a9-ff028c0c3877" and pack["name"] == "agrovoc-release", "AGROVOC package")
    check(pack["version_field"] == "" and {"RDF", "NT"} <= set(pack["formats"]), "AGROVOC metadata and version")
    check(used["DCAT_3_W3C"]["sha256"] == used["DCAT_3_DATED"]["sha256"], "dated DCAT copy")
    check(used["FUJI_DOI_MATCH"]["observed"]["matched_pmids"] == ["34820651"], "F-UJI publication lookup")
    check(used["FUJI_NLM"]["observed"]["pmid"] == "34820651", "F-UJI author abstract")
    check(used["FUJI_CROSSREF"]["observed"]["doi"] == "10.1016/j.patter.2021.100370", "F-UJI original paper")
    tree_article = used["BGCI_TREE_PAPER"]["observed"]
    check(tree_article["type"] == "journal-article" and tree_article["doi"] == "10.1080/10549811.2017.1310049", "GlobalTreeSearch paper")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    candidate = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {node["node_id"]: node for node in candidate["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(patch["baseline"] == review["baseline"] and patch["scientific_issue"] == review["issue"] == "S13", "baseline")
    check(candidate["version"] == review["candidate_version"] == patch["candidate_version"], "candidate version")
    check(candidate["g2"] == review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["automatic_conversion"] is False and review["formal_acceptance"] is False, "acceptance")
    fields = replay_patch(patch, nodes, conflicts)
    evidence = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(evidence)
    proposal_file = TAXONOMY / "science_review" / "mapping_proposals.jsonl"
    upstream = {r["row"]: r for r in map(json.loads, proposal_file.read_text(encoding="utf-8").splitlines())}
    for r in review["candidate_mappings"]:
        native = upstream[r["row"]]
        check(r["pair"] == [native["a"], native["e"]], r["row"])
        check(r["status"] == native["proposed_relation"] and native["usable_for_automatic_conversion"] is False, r["row"])
    check(upstream[224]["proposed_relation"] == "overlap_candidate", "preserve auxiliary overlap")
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys() and set(case["nodes"]) <= nodes.keys(), cid)
        check((case["nodes"], case["disposition"]) == OUTCOMES[case["type_scope"]], cid)
        if case["kind"] != "normative_specification":
            check(case["version"] is None, cid)
    return {
        "result": "passed_candidate_scoped_roles_and_evidence_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "mapping_rows": [r["row"] for r in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(evidence),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
