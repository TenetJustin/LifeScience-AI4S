"""Recheck the S04 scope, mapping states and proposed boundary edits offline."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
DISPOSITIONS = {
    "direct_functional_comparison": (["A05.03.02", "E01.07.05.02"], "functional_comparison_candidate"),
    "vertebrate_organism_trait_compilation": (["A05.02.01", "E01.07.04.01"], "vertebrate_scope_candidate"),
    "integrated_cross_animal_component": (["A05.02.03", "E01.07.04.03"], "cross_animal_component_candidate_only"),
    "multi_kingdom_unpartitioned_release": ([], "hold_mixed_scope_release"),
    "taxonomy_or_phylogeny_only": ([], "outside_animal_function_leaves"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(patch, nodes, conflicts):
    staged = {"m1_candidate_nodes": deepcopy(nodes), "m1_conflict_review": deepcopy(conflicts)}
    addresses = set()
    for change in patch["changes"]:
        target = staged[change["registry"]][change["id"]]
        *parents, key = change["field"]
        for parent in parents:
            target = target[parent]
        address = (change["registry"], change["id"], *parents, key)
        check(address not in addresses, address)
        check(target[key] == change["before"] and change["before"] != change["after"], address)
        target[key] = change["after"]
        addresses.add(address)
    updated = staged["m1_candidate_nodes"]
    for nd in ("A05.03", "A05.03.01", "A05.03.02", "E01.07.05", "E01.07.05.01", "E01.07.05.02"):
        check("同一大类群内多个物种的实证比较" in updated[nd]["candidate_exclusion"], nd)
    for nd in ("A05.02.03", "E01.07.04.03"):
        check("脊椎动物与无脊椎动物" in updated[nd]["candidate_inclusion"], nd)
        check("纯名称或分类骨架" in updated[nd]["candidate_exclusion"], nd)
    return len(addresses)


def verify_sources(rows):
    check(len({row["id"] for row in rows}) == len(rows), "unique receipts")
    used = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for r in used.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["version_or_snapshot"], r["id"])
    observed = lambda key: used[key]["observed"]
    anage = [observed(key) for key in ("ANAGE_RELEASE", "ANAGE_INVERT_SAMPLE", "ANAGE_VERT_SAMPLE")]
    check(all(x["build"] == "15" for x in anage), "AnAge build")
    check(anage[1]["taxonomic_class"] == "Insecta" and anage[2]["taxonomic_class"] == "Aves", "animal range")
    kingdom = observed("ANAGE_TAXON_BROWSER")["listed_kingdoms"]
    check("Animalia" in kingdom and "Plantae" in kingdom, "unfiltered AnAge scope")
    check(observed("ALERSTAM_PLOS")["reported_number_of_species"] == 138, "bird study scope")
    check(observed("HIRT_PUBLISHER")["reported_number_of_species"] == 474, "cross taxon study scope")
    elton = observed("ELTON_VERSIONED_DATACITE")
    check(elton["doi"] == "10.6084/m9.figshare.c.3306933.v1" and elton["resource_type"] == "Collection", "EltonTraits collection")
    check(elton["version_field"] is None and "10.1890/13-1917.1" in elton["related_dois"], "EltonTraits release metadata")
    check(observed("GBIF_BACKBONE_REGISTRY")["type"] == "CHECKLIST", "backbone function")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    candidate = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in candidate["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(patch["baseline"] == review["baseline"] and patch["scientific_issue"] == review["issue"] == "S04", "baseline")
    check(candidate["version"] == review["candidate_version"] == patch["candidate_version"], "candidate version")
    check(candidate["g2"] == review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["automatic_conversion"] is False and review["formal_acceptance"] is False, "scope")
    fields = replay_patch(patch, nodes, conflicts)
    rows = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(rows)
    proposals = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
    by_row = {row["row"]: row for row in map(json.loads, proposals)}
    for r in review["candidate_mappings"]:
        native = by_row[r["row"]]
        check(r["pair"] == [native["a"], native["e"]], r["row"])
        check(r["status"] == native["proposed_relation"] and native["usable_for_automatic_conversion"] is False, r["row"])
    check(by_row[56]["proposed_relation"] is None, "row 56 stays open")
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        case_id = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), case_id)
        check(set(case["source_ids"]) <= used.keys() and set(case["nodes"]) <= nodes.keys(), case_id)
        check((case["nodes"], case["disposition"]) == DISPOSITIONS[case["output"]], case_id)
        if case["kind"] == "official_scope_component":
            check(case["identity"] is None, case_id)
    return {
        "result": "passed_held_mapping_cross_group_scope_and_candidate_replay",
        "baseline": review["baseline"],
        "issue": review["issue"],
        "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "mapping_rows": [r["row"] for r in review["candidate_mappings"]],
        "held_mapping_rows": [r["row"] for r in review["candidate_mappings"] if r["status"] is None],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(rows),
        "used_source_receipts": len(used),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
