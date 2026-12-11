"""Recheck the scoped S18 candidate edits, release identities and cases offline."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
COMPREHENSIVE = ["A07.08.03", "E03.03.02.03"]
ACUTE = ["A07.07.02", "E03.03.01.02"]
OUTCOMES = {
    "multi_setting_release": (COMPREHENSIVE, "comprehensive_ehr_candidate"),
    "single_care_setting_release": (ACUTE, "emergency_release_candidate"),
    "official_scoped_component": (ACUTE, "icu_component_candidate_only"),
    "concept_not_release": ([], "hold_concept_only"),
    "unbound_filter": ([], "hold_unregistered_filter"),
    "unbound_version_mixture": ([], "hold_version_mixture"),
}
RECORDS = {
    "10.13026/kpb9-mt58": ("MIMIC4_RELEASE31", "MIMIC4_31_DATACITE", "3.1", "10.13026/07hj-2a80"),
    "10.13026/5ntk-km72": ("MIMIC4_ED_RELEASE22", "MIMIC4_ED22_DATACITE", "2.2", "10.13026/1cjn-2370"),
    "10.13026/dp1f-ex47": ("MIMIC4_DEMO_RELEASE22", "MIMIC4_DEMO22_DATACITE", "2.2", "10.13026/ng9m-3n32"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def patch_check(patch, nodes, conflicts):
    candidates = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    addresses = set()
    for change in patch["changes"]:
        target = candidates[change["registry"]][change["id"]]
        *parents, field = change["field"]
        for key in parents:
            target = target[key]
        address = (change["registry"], change["id"], *parents, field)
        check(address not in addresses, address)
        check(target[field] == change["before"] and change["before"] != change["after"], address)
        target[field] = change["after"]
        addresses.add(address)
    new_rule = candidates["m1_conflict_review"]["S18"]["m1_rule"]["decision"]
    check("官方模块定位" in new_rule and "不等同独立数据集" in new_rule, "S18 scope")
    return len(addresses), candidates


def check_receipts(rows):
    check(len({x["id"] for x in rows}) == len(rows), "unique receipts")
    sources = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for row in sources.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["version_or_snapshot"], row["id"])
    for doi, (host_id, registry_id, version, concept) in RECORDS.items():
        host = sources[host_id]["observed"]
        registry = sources[registry_id]["observed"]
        check(host["doi"] == registry["doi"] == doi, doi)
        check(host["version"] == registry["version"] == version and registry["resource_type"] == "Dataset", doi)
        check(registry["related_identifiers"]["IsVersionOf"] == [concept], doi)
    base_concept = sources["MIMIC4_MAIN_CONCEPT_DATACITE"]["observed"]
    check(base_concept["version"] == "latest" and base_concept["doi"] == "10.13026/07hj-2a80", "concept identity")
    versions = base_concept["related_identifiers"]["HasVersion"]
    check(len(versions) > 1 and "10.13026/kpb9-mt58" in versions, "multi-release concept")
    check(any(row["id"] == "MIMIC4_ICU_DIRECTORY" and row["http_status"] == 403 and not row["used_for_adjudication"]
              for row in rows), "component directory access")
    return sources


def run(preview=False):
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"], "baseline")
    check(review["issue"] == patch["scientific_issue"] == "S18", "S18")
    check(review["candidate_version"] == tree["version"] == patch["candidate_version"], "candidate version")
    check(review["g2"] == tree["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["automatic_conversion"] is False and review["formal_acceptance"] is False, "scope")
    fields_replayed, staged = patch_check(patch, nodes, conflicts)
    evidence = read(BATCH / "source_receipts.json")["sources"]
    sources = check_receipts(evidence)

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
        identity = case["identity"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= sources.keys() and set(case["primary_paths"]) <= nodes.keys(), cid)
        check((case["primary_paths"], case["disposition"]) == OUTCOMES[case["scope"]], cid)
        if case["kind"] == "official_release":
            host_id, _, version, _ = RECORDS[identity]
            host = sources[host_id]["observed"]
            check(case["version"] == version and case["access_state"] == host["access_state"], cid)
            check(case["project_license_label"] == host["license_label"] and case["asset_relation"] is None, cid)
        if case["kind"] == "official_scope_component":
            relation = case["asset_relation"]
            check(identity is None and case["project_license_label"] is None, cid)
            check(relation["target"] == "10.13026/kpb9-mt58" and relation["type"] == "component_of" and relation["locator"], cid)
            check(case["version"] == RECORDS[relation["target"]][2], cid)
    if preview:
        return {
            "state": "research_candidate_preview",
            "candidate_nodes": {**tree, "nodes": list(staged["m1_candidate_nodes"].values())},
            "S18_conflict_preview": staged["m1_conflict_review"]["S18"],
        }
    return {
        "result": "passed_retained_mapping_scoped_assets_and_candidate_simulation",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields_replayed,
        "patch_on_repository": "not_applied",
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "fixed_release_identifiers": list(RECORDS),
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(evidence),
        "used_source_receipts": len(sources),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Print the patched research candidate and S18 rule")
    args = parser.parse_args()
    print(json.dumps(run(args.preview), ensure_ascii=False, indent=2))
