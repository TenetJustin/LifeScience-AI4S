"""Replay row 178's management outcomes, production monitoring, and narrower E scope."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"
PAIR=["A08.04.03","E04.05.02"]
PARENTS=["A08.04","E04.05"]


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git(base,path):
    return subprocess.check_output(["git","show",f"{base}:{path}"],cwd=REPO,encoding="utf-8")


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_baseline(review,proposal):
    base=review["baseline"]
    tree=json.loads(git(base,"02_taxonomy/m1/candidate_nodes.json"))
    nodes={row["node_id"]:row for row in tree["nodes"]}
    check(tree["g2"]=="open","baseline gate remains open")
    check(set(review["fixed_nodes"])==set(PAIR+PARENTS),"parent and leaf snapshots")
    for node,values in review["fixed_nodes"].items():
        check({key:nodes[node][key] for key in values}==values,"fixed node values")
    check([nodes[code]["parent_id"] for code in PAIR]==PARENTS,"fixed two-track ancestry")
    check([nodes[code]["parent_id"] for code in PARENTS]==["A08","E04"],"production roots")
    rows={row["row"]:row for row in map(json.loads,git(base,SCI+"mapping_proposals.jsonl").splitlines())}
    original=rows[178]
    check(original==review["original_mapping"] and [original["a"],original["e"]]==PAIR,"row 178 unchanged")
    check(original["base_relation"]=="overlaps" and
          original["proposed_relation"]==proposal["preserved_relation"]=="broader_than_candidate","preserve prior relation")
    check(original["usable_for_automatic_conversion"] is original["exact_match_authorized"] is False,"held relation")
    edit,=proposal["changes"]
    check((edit["row"],edit["field"])==(178,"scope_condition") and edit["before"]==original["scope_condition"]!=edit["after"],
          "only conditional language proposed")
    check(set(proposal["held_neighbors"])=={176,177,179}<=rows.keys(),"neighbors unchanged")
    check(proposal["unresolved_e_path_for_nonoptimization_a"] is None,"do not fabricate E route")
    method=json.loads(git(base,review["historical_refs"][1]["path"]))
    check(any(case["id"]=="SCIPY_1_PAPER" and not case["qualifies_as_life_engineering_performance"]
              for case in method["new_cases"]),"historical generic method contrast")
    check("300207" in git(base,review["historical_refs"][0]["path"]),"historical scope reference")
    return original["proposed_relation"]


def verify_evidence(review,evidence,responses):
    receipts={x["id"]:x for x in evidence["sources"]}
    cases={x["id"]:x for x in review["actual_cases"]}
    check(len(receipts)==len(evidence["sources"])==6 and len(cases)==len(review["actual_cases"])==5,
          "distinct receipts and cases")
    check({key for c in cases.values() for key in c["sources"]}==receipts.keys(),"source closure")
    blocked,=evidence["blocked_access"]
    check(blocked["http_status"]==404 and blocked["substitute_publication"] in receipts,
          "genuine access failure and publisher fallback")
    for key,row in receipts.items():
        check(row["http_status"]==200 and row["bytes"]>0 and row["locator"] and
              re.fullmatch("[a-f0-9]{64}",row["sha256"]),key)
        if responses:
            cached=(responses/f"{key}.raw").read_bytes()
            check(len(cached)==row["bytes"] and hashlib.sha256(cached).hexdigest()==row["sha256"],key)
    for case in cases.values():
        check(all(receipts[s]["observed"]["issued"]==case["issued"] for s in case["sources"]),"published date")
        check(case["asset_payload_verified"] is False and case["exact_data_file_version"] is None,"dataset version kept open")

    profit=cases["ERR217_PRECISION_AND_FARM_PROFIT"]
    obs=receipts[profit["sources"][0]]["observed"]
    check(obs["series"]=="ERR-217" and obs["input_data_year"]==2010 and profit["issued"]=="2016-10-18"
          and obs["scientific_object"]=="precision_adoption_and_farm_profitability_association","fixed study and context")
    check(profit["e_status"]=="limited_management_outcome_overlap" and
          profit["candidate_a"]==PAIR[:1] and profit["candidate_e"]==PAIR[1:],"local evidence only")
    adoption=cases["EIB248_PRECISION_ADOPTION"]
    check(receipts[adoption["sources"][0]]["observed"]["series"]=="EIB-248" and
          adoption["candidate_a"]==PAIR[:1] and adoption["candidate_e"]==[],
          "adoption survey separate")
    climate=cases["CROP_YIELD_RESPONSES_CLIMATE_2026"]
    observed=[receipts[s]["observed"] for s in climate["sources"]]
    check(observed[0]["doi"]==observed[1]["doi"]=="10.1038/s41467-026-79786-x" and
          climate["candidate_a"]==PAIR[:1] and not climate["candidate_e"],"yield response without verified management decision")
    routine=cases["DEFRA_CROP_CHAPTER_2024"]
    check(receipts[routine["sources"][0]]["observed"]["reporting_year"]==2024 and
          not routine["candidate_a"] and not routine["candidate_e"],"routine crop statistics outside specific pair")
    policy=cases["DEFRA_RESILIENCE_ADVICE_PUBLICATION"]
    check(not policy["candidate_a"] and not policy["candidate_e"] and
          not receipts[policy["sources"][0]]["observed"]["scientific_outcomes_verified"],"policy title not an outcome")
    return len(receipts)


def classify(item):
    if not item["fixed"]:
        return "hold_release"
    criteria={
        "management_result":"shared_candidate_effect_not_assumed","adoption":"A_description_E_leaf_pending",
        "production_vulnerability":"A_resilience_E_leaf_pending","routine_production":"routine_agrarian_data_separate",
        "ambient_input":"retain_environment_or_input_scope","method_score":"independent_method_scope",
        "policy":"policy_context_only","ungrounded_mixed":"hold_component_mapping",
    }
    return criteria[item["role"]]


def run(responses):
    review=read("review.json")
    proposal=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==proposal["baseline"]==evidence["baseline"],"fixed commit")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"] and
          proposal["status"]=="proposed_not_applied","candidate status")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"metadata only")
    relation=verify_baseline(review,proposal)
    receipts=verify_evidence(review,evidence,responses)
    outcomes={}
    for item in review["synthetic_fixtures"]:
        result=classify(item)
        check(result==item["expected"] and item["id"] not in outcomes,item["id"])
        outcomes[item["id"]]=result
    return {
        "result":"passed_178_agricultural_management_boundary_replay","baseline":review["baseline"],
        "mapping_row":178,"relation":relation,"candidate_scope_fields":len(proposal["changes"]),
        "actual_cases":len(review["actual_cases"]),"source_receipts":receipts,
        "recorded_failures":len(evidence["blocked_access"]),"synthetic_fixtures":outcomes,
        "verified_new_E_paths_for_nonoptimization":0,"patch_on_repository":"not_applied",
        "asset_payloads_fetched":0,"formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional original official responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
