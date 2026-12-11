"""Replay the scoped S05 evidence and proposed changes without editing the tree."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
NONDEGENERATIVE = ["A07.05.01", "E03.02.02.01"]
DEGENERATIVE = ["A07.05.03", "E03.02.02.03"]
POPULATION = ["A07.09.01", "E03.05.01.01"]
ETIOLOGY = {
    "documented_degenerative": (DEGENERATIVE, "neurodegenerative_candidate"),
    "documented_nondegenerative": (NONDEGENERATIVE, "nondegenerative_candidate"),
    "clinical_syndrome_etiology_unresolved": (NONDEGENERATIVE, "unresolved_etiology_candidate"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def adjudicate(case):
    scope = case["scientific_scope"]
    if scope == "disease_defined_neurology":
        return ETIOLOGY[case["etiology_evidence"]]
    if scope == "weighted_population_prevalence":
        return POPULATION, "population_prevalence_candidate"
    if scope == "mixed_or_unbound_repository_scope":
        return [], "hold_asset_scope"
    check(scope == "symptom_only", case["id"])
    return [], "hold_no_clinical_definition"


def patch_check(patch, nodes, conflicts):
    registries = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    addresses = set()
    for change in patch["changes"]:
        target = registries[change["registry"]][change["id"]]
        *parents, field = change["field"]
        for parent in parents:
            target = target[parent]
        address = (change["registry"], change["id"], *parents, field)
        check(address not in addresses, address)
        check(target[field] == change["before"] and change["before"] != change["after"], address)
        target[field] = change["after"]
        addresses.add(address)
    amended = registries["m1_candidate_nodes"]
    for nid in NONDEGENERATIVE:
        check("分别保存已知非退行与病因未定" in amended[nid]["candidate_inclusion"], nid)
    for nid in DEGENERATIVE:
        check("混合病因分别记录" in amended[nid]["candidate_inclusion"], nid)
        check("未给出病种判定标准的 MCI" in amended[nid]["candidate_exclusion"], nid)
    return len(addresses)


def verify_receipts(rows):
    check(len({row["id"] for row in rows}) == len(rows), "unique receipts")
    used = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for r in used.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["version_or_snapshot"], r["id"])
    pairs = [
        ("ALZ_CRITERIA_NLM_QUERY", "ALZ_CRITERIA_PMC_BIOC", "38934362"),
        ("ADPATH_DOI_ESEARCH", "ADPATH_NLM", "16682536"),
        ("ADTRAJ_ESEARCH", "ADTRAJ_NLM_35444054", "35444054"),
    ]
    for query, record, pmid in pairs:
        check(used[query]["observed"]["matched_pmids"] == [pmid], query)
        check(used[record]["observed"]["pmid"] == pmid, record)
    check(used["HCAP_NLM"]["observed"]["doi"] == "10.1001/jamaneurol.2022.3543", "HCAP identity")
    check(used["ARMR_CROSSREF"]["observed"]["doi"] == "10.1111/head.13688", "ARMR identity")
    v11 = used["NACC_NP_V11_DOC"]["observed"]
    check(v11["kind"] == "form_documentation" and v11["form_version"] == "11" and v11["dataset_release_version"] is None, "NACC form scope")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    candidate = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in candidate["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(patch["baseline"] == review["baseline"], "baseline")
    check(review["issue"] == patch["scientific_issue"] == "S05", "S05")
    check(patch["candidate_version"] == candidate["version"] == review["candidate_version"], "version")
    check(review["g2"] == candidate["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False and review["automatic_conversion"] is False, "status")
    fields_replayed = patch_check(patch, nodes, conflicts)
    evidence = read(BATCH / "source_receipts.json")["sources"]
    used = verify_receipts(evidence)
    check(set(review["authority_sources"]) <= used.keys(), "authority receipt resolution")
    proposal_file = TAXONOMY / "science_review" / "mapping_proposals.jsonl"
    original = {row["row"]: row for row in map(json.loads, proposal_file.read_text(encoding="utf-8").splitlines())}
    for r in review["candidate_mappings"]:
        source = original[r["row"]]
        check(r["pair"] == [source["a"], source["e"]], r["row"])
        check(r["status"] == source["proposed_relation"] == "conditional_same_scope", r["row"])
        check(source["usable_for_automatic_conversion"] is False, r["row"])
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    outcomes = {}
    for c in cases:
        check(bool(c["sources"]) != (c["kind"] == "synthetic_boundary_fixture"), c["id"])
        check(set(c["sources"]) <= used.keys() and set(c["primary_paths"]) <= nodes.keys(), c["id"])
        check((c["primary_paths"], c["disposition"]) == adjudicate(c), c["id"])
        outcomes[c["id"]] = c["disposition"]
    return {
        "result": "passed_candidate_preconditions_scope_and_case_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields_replayed,
        "patch_on_repository": "not_applied",
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "case_outcomes": outcomes,
        "source_receipts": len(evidence),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
