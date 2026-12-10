"""Replay the boundary between forestry production and woodland ecology."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git(base,path):
    return subprocess.check_output(["git","show",f"{base}:{path}"],cwd=REPO,encoding="utf-8")


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_tree(review,proposal):
    commit=review["baseline"]
    tree=json.loads(git(commit,"02_taxonomy/m1/candidate_nodes.json"))
    nodes={n["node_id"]:n for n in tree["nodes"]}
    check(tree["g2"]=="open","fixed tree gate")
    for key,expected in review["node_snapshots"].items():
        check(expected=={field:nodes[key][field] for field in expected},key)
    level_two=json.loads(git(commit,review["level_two_review_path"]))
    for code in review["open_level_two"]:
        result=level_two["results"][code[0]]
        check(code in result["open_boundary_ids"] and
              result["level_two_inventory"][code]["containment_state"]=="open_boundary_conflict",
              "independent open two-level boundary")
    check([nodes[key]["parent_id"] for key in ("A08.08","E02.03","E04.03")]==["A08","E02","E04"],
          "separate upper paths")
    rows={r["row"]:r for r in map(json.loads,git(commit,SCI+"mapping_proposals.jsonl").splitlines())}
    check(set(proposal["held_mapping_rows"])=={95,98,99,171,172} and
          all(rows[int(key)]==v for key,v in review["mapping_snapshots"].items()),"mapping snapshots unchanged")
    output=rows[171]
    check(output["a"]=="A08.08.02" and nodes[output["a"]]["parent_id"]=="A08.08" and
          output["e"]=="E04.03.03.01" and nodes[output["e"]]["parent_id"]=="E04.03.03" and
          nodes["E04.03.03"]["parent_id"]=="E04.03","production alignment lives on E04")
    landscape=rows[98]
    check(nodes[landscape["a"]]["parent_id"]=="A06.04" and nodes[landscape["e"]]["parent_id"]=="E02.03.01" and
          nodes["E02.03.01"]["parent_id"]=="E02.03","landscape alignment lives on E02")
    check(all(rows[r]["usable_for_automatic_conversion"] is False for r in proposal["held_mapping_rows"]),"candidate only")
    old=json.loads(git(commit,proposal["related_existing_ecology_proposal"]))
    check(old["changes"][0]["node_id"]=="E02.03" and old["changes"][0]["field"]=="candidate_inclusion" and
          "E02.03" in proposal["held_nodes"],"preserve prior E proposal without collision")
    edit,=proposal["changes"]
    check((edit["node_id"],edit["field"])==("A08.08","candidate_exclusion") and
          edit["before"]==nodes["A08.08"]["candidate_exclusion"]!=edit["after"],"one bounded A-side candidate")
    check("生态状态" in edit["after"] and "经营产出" in edit["after"] and "用途指定" in edit["after"],"role distinctions recorded")
    return len(proposal["changes"])


def verify_sources(review,evidence,raw_dir):
    receipts={r["id"]:r for r in evidence["sources"]}
    cases={c["id"]:c for c in review["new_components"]}
    check(len(receipts)==len(evidence["sources"])==3 and len(cases)==len(review["new_components"])==4,
          "distinct publisher documents and components")
    check({e for c in cases.values() for e in c["source_ids"]}==set(receipts),"citation closure")
    blocked,=evidence["unlocated_metadata"]
    check(blocked["http_status"]==404 and blocked["id"]=="UNBOUND_FORESTRY_KPI_GOV_URL","actual failed lookup")
    for ident,r in receipts.items():
        check(r["http_status"]==200 and r["bytes"]>0 and r["locator"] and
              re.fullmatch("[a-f0-9]{64}",r["sha256"]),ident)
        if raw_dir:
            content=(raw_dir/f"{ident}.raw").read_bytes()
            check(len(content)==r["bytes"] and hashlib.sha256(content).hexdigest()==r["sha256"],ident)
    ons=receipts["ONS_WOODLAND_NATURAL_CAPITAL_2024"]["observed"]
    check(ons["issued_civil_date"]=="2024-05-15" and ons["edition"]=="Woodland natural capital accounts, UK 2024" and
          "woodland_ecological_condition_indicators" in ons["components"] and "wood_and_fuel_provision_value" in ons["components"],
          "ecosystem and monetary components in the same official publication")
    condition=cases["ONS_WOODLAND_CONDITION_COMPONENT_2024"]
    value=cases["ONS_TIMBER_WOODFUEL_ACCOUNTING_2024"]
    check(condition["source_ids"]==value["source_ids"] and condition["e_scope_candidates"]==["E02.03"] and
          not value["e_scope_candidates"] and condition["role"]!=value["role"],"coissued material keeps different roles")
    edition=receipts["FORESTRY2025_ROOT"]["observed"]
    carbon=receipts["FORESTRY2025_CARBON"]["observed"]
    check(edition["edition"]==carbon["edition"]=="Forestry Statistics 2025" and
          edition["issued_civil_date"]==carbon["issued_civil_date"]=="2025-09-25" and
          edition["chapters"]=={"2":"UK-Grown Timber","4":"Carbon"} and carbon["chapter"]==4,"fixed official edition and chapters")
    check(set(carbon["components"])=={"forest_carbon_stocks","carbon_sequestration","woodland_carbon_code"} and
          not carbon["study_payload_verified"],"different named statistical roles")
    check(all(not c["asset_payload_verified"] and c["underlying_file_version"] is None for c in cases.values()),"payload scope")
    return len(receipts)


def verify_closed_cases(review):
    base=review["baseline"]
    keys={c["id"]:c for c in review["earlier_cases"]}
    check(len(keys)==3,"three retained actual contrasts")
    forestry=json.loads(git(base,SCI+"g2_batch41/review.json"))
    timber,=[c for c in forestry["current_cases"] if c["id"]=="FORESTRY_2025_ROUNDWOOD_COMPONENT"]
    check(timber["scope_paths"]==keys[timber["id"]]["paths"] and "roundwood" in timber["main_evidence"],"production evidence")
    old=json.loads(git(base,SCI+"g2_batch7/review.json"))
    purpose,=[c for c in old["cases"] if c["id"]=="S17-FAO-FRA-2025-DESIGNATED-PRODUCTION"]
    check(purpose["primary_paths"]==keys[purpose["id"]]["paths"] and
          purpose["provenance_type"]=="reported_area_under_designated_management_objective","declared use separate")
    spatial=json.loads(git(base,SCI+"g2_batch44/review.json"))
    birds,=[c for c in spatial["new_cases"] if c["id"]=="FOREST_BIRD_ECOLOGICAL_CONFIGURATION_2018"]
    check(birds["candidate_landscape_paths"]==keys[birds["id"]]["paths"],"landscape association retained")
    return len(keys)


def replay(example):
    if not example["fixed"]:
        return "hold_release_identity"
    return {
        "eco_condition":"A06_E02_ecological_scope","eco_landscape":"row98_separate_scope",
        "timber_output":"A08_E04_forest_production","designation":"management_context_without_realized_result",
        "carbon_stock":"hold_process_and_production_claims","monetary":"retain_service_valuation_role",
        "mixed":"hold_primary_classification",
    }[example["role"]]


def run(raw_dir):
    review=read("review.json")
    proposed=read("proposed_edits.json")
    source=read("source_receipts.json")
    check(review["baseline"]==proposed["baseline"]==source["baseline"],"fixed snapshot")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"] and
          proposed["status"]=="proposed_not_applied" and not proposed["formal_scientific_review_completion"],
          "candidate guard")
    check(review["asset_payloads_fetched"]==source["asset_payloads_fetched"]==0,"no research data")
    edits=verify_tree(review,proposed)
    receipts=verify_sources(review,source,raw_dir)
    historical=verify_closed_cases(review)
    tests={}
    for case in review["synthetic_fixtures"]:
        result=replay(case)
        check(result==case["expected"] and case["id"] not in tests,case["id"])
        tests[case["id"]]=result
    return {
        "result":"passed_woodland_ecology_and_forest_production_second_level_replay","baseline":review["baseline"],
        "level_two_boundaries_remain_open":review["open_level_two"],"candidate_fields":edits,
        "new_official_editions":2,"new_reviewed_components":len(review["new_components"]),
        "historical_contrasts":historical,"source_receipts":receipts,"failed_lookups":len(source["unlocated_metadata"]),
        "synthetic_fixtures":tests,"asset_payloads_fetched":0,"patch_on_repository":"not_applied","g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional local cache of the original sources")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
