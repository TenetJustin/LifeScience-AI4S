"""Replay the S14 scope, version provenance and held classification rules."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
WHOLE_PLANT = ["A05.01.02", "E01.07.03.02"]
PLANT_ORGAN = ["A05.01.02", "E01.06.01.04"]
OUTCOMES = {
    "whole_plant_phenophase": (WHOLE_PLANT, "plant_phenophase_candidate"),
    "plant_specific_organ_morphogenesis": (PLANT_ORGAN, "plant_organ_different_track_scope"),
    "dynamic_multi_scope_service": ([], "hold_dynamic_snapshot"),
    "pixel_surface_phenology": ([], "hold_landscape_scope"),
    "unbound_scale_proxy": ([], "hold_observation_scale"),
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
        target = staged[edit["registry"]][edit["id"]]
        *parents, key = edit["field"]
        for parent in parents:
            target = target[parent]
        address = (edit["registry"], edit["id"], *parents, key)
        check(address not in fields, address)
        check(target[key] == edit["before"] and edit["before"] != edit["after"], address)
        target[key] = edit["after"]
        fields.add(address)
    updated = staged["m1_candidate_nodes"]
    check("植物特有生殖或组织器官结构" in updated["A05.01.02"]["candidate_inclusion"], "A botanical scope")
    check("完整生物体" in updated["E01.07.03.02"]["candidate_inclusion"], "E whole-plant scope")
    check("不构成局部器官形成结果" in updated["E01.06.01.04"]["candidate_exclusion"], "E organ exclusion")
    return len(fields)


def verify_sources(rows):
    check(len({r["id"] for r in rows}) == len(rows), "unique receipts")
    used = {r["id"]: r for r in rows if r["used_for_adjudication"]}
    for r in used.values():
        check(r["http_status"] == 200 and r["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), r["id"])
        check(r["locator"] and r["version_or_snapshot"], r["id"])
    hf003 = used["HF003_HARVARD"]["observed"]
    registry = used["HF003_DATACITE"]["observed"]
    check(hf003["doi"] == registry["doi"] == "10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91", "HF003 DOI")
    check(hf003["release_label"] == "v.37" and registry["version_field"] is None, "HF003 version provenance")
    check(hf003["observation_unit"] == "tagged_plant_individual", "HF003 plant-level scope")
    check(used["SMYTH_CROSSREF"]["observed"]["doi"] == "10.1105/tpc.2.8.755", "organ article DOI")
    check(used["SMYTH_DOI_QUERY"]["observed"]["matched_pmids"] == ["2152125"], "Smyth publication lookup")
    check(used["SMYTH_NLM"]["observed"]["pmid"] == "2152125", "Smyth author abstract")
    npn = used["USA_NPN_F78S4N1V_DATACITE"]["observed"]
    check(npn["doi"] == "10.5066/f78s4n1v" and npn["version_field"] is None, "NPN explicit dynamic scope")
    cmr = used["MODIS_MCD12Q2_CMR"]["observed"]
    check(cmr["short_name"] == "MCD12Q2" and cmr["collection_version"] == "061", "MODIS release")
    check(cmr["spatial_resolution_m"] == 500 and cmr["time_aggregation"] == "annual", "MODIS scale")
    return used


def run():
    review = read(BATCH / "review.json")
    patch = read(BATCH / review["patch"])
    tree = read(TAXONOMY / "m1" / "candidate_nodes.json")
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    conflicts = {row["issue_id"]: row for row in read(TAXONOMY / "m1" / "conflict_review.json")["items"]}
    check(review["baseline"] == patch["baseline"] and review["issue"] == patch["scientific_issue"] == "S14", "baseline")
    check(tree["version"] == review["candidate_version"] == patch["candidate_version"], "candidate version")
    check(tree["g2"] == review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False and review["automatic_conversion"] is False, "scope")
    fields = replay_patch(patch, nodes, conflicts)
    rows = read(BATCH / "source_receipts.json")["sources"]
    used = verify_sources(rows)
    proposals = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8").splitlines()
    originals = {row["row"]: row for row in map(json.loads, proposals)}
    for row in review["candidate_mappings"]:
        upstream = originals[row["row"]]
        check(row["pair"] == [upstream["a"], upstream["e"]], row["row"])
        check(row["status"] == upstream["proposed_relation"] and upstream["usable_for_automatic_conversion"] is False, row["row"])
    check(originals[52]["proposed_relation"] == "broader_than_candidate", "row 52 stays conditional")
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    for case in cases:
        cid = case["id"]
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), cid)
        check(set(case["source_ids"]) <= used.keys() and set(case["primary_paths"]) <= nodes.keys(), cid)
        check((case["primary_paths"], case["disposition"]) == OUTCOMES[case["type_scope"]], cid)
    return {
        "result": "passed_publisher_metadata_scale_boundary_and_patch_replay",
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
