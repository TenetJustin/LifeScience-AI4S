"""Replay safe exclusions and the limits of evidence for mapping 203."""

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


def verify_context(review,prop):
    base=review["baseline"]
    tree=json.loads(git(base,"02_taxonomy/m1/candidate_nodes.json"))
    check(tree["g2"]=="open","fixed open tree")
    nodes={n["node_id"]:n for n in tree["nodes"]}
    for code,old in review["fixed_nodes"].items():
        check(old=={field:nodes[code][field] for field in old},code)
    rows={row["row"]:row for row in map(json.loads,git(base,SCI+"mapping_proposals.jsonl").splitlines())}
    row=rows[203]
    check(row==review["original_mapping"] and [row["a"],row["e"]]==["A09.06.01","E05.04.02"],"original endpoints")
    check(row["base_relation"]=="overlaps" and row["proposed_relation"]==prop["historical_relation"]=="narrower_than_candidate",
          "historical study state and metadata candidate")
    check(row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False,"no automatic assertion")
    check([nodes[row[k]]["parent_id"] for k in ("a","e")]==["A09.06","E05.04"],"fixed parent paths")
    check(set(prop["held_neighbors"])=={100,204} and all(review["original_neighbors"][str(r)]==rows[r] for r in (100,204)),
          "fixed adjoining relationships")
    check(rows[204]["e"]==row["e"],"shared E endpoint is a structural hint")
    check(prop["changes"]==[] and prop["independent_relation_status"]=="insufficient_eligible_positive_data","no candidate changes")
    partial=json.loads(git(base,prop["historical_partial_scope"]))
    check(partial["not_final_exclusion"] and not partial["positive_performance_scope_confirmed"] and
          partial["affected_nodes"]==["A09","E05"],"previous boundaries remained partial")
    ecology=json.loads(git(base,prop["historical_restoration_review"]))
    check(ecology["mapping"]==100 and ecology["baseline_mapping"]["proposed_relation"]=="conditional_same_scope",
          "existing ecological recovery anchor")
    return row["proposed_relation"]


def verify_evidence(review,receipts,responses):
    sources={s["id"]:s for s in receipts["sources"]}
    cases={c["id"]:c for c in review["current_cases"]}
    check(len(sources)==len(receipts["sources"])==6 and len(cases)==len(review["current_cases"])==4,"source and case counts")
    check({key for c in cases.values() for key in c["sources"]}==sources.keys(),"every source linked")
    blocked,=receipts["blocked_access"]
    check(blocked["http_status"]==403 and blocked["fallback"]=="NATURAL_RECOVERY_TREE_DIVERSITY_REGISTRY",
          "actual publisher failure and abstract fallback")
    for key,source in sources.items():
        check(source["http_status"]==200 and source["bytes"]>0 and source["locator"] and
              re.fullmatch("[a-f0-9]{64}",source["sha256"]),key)
        if responses:
            raw=(responses/f"{key}.raw").read_bytes()
            check(len(raw)==source["bytes"] and hashlib.sha256(raw).hexdigest()==source["sha256"],key)
    ecology=cases["OBSERVED_TREE_DIVERSITY_RECOVERY"]
    rec=sources[ecology["sources"][0]]["observed"]
    check(ecology["identity"]==rec["doi"]=="10.1098/rstb.2021.0069" and rec["issued_online"]=="2022-11-14"
          and rec["issue_date"]=="2023-01-02","online and issue distinction")
    check(ecology["potential_other_candidate_paths"]==["A06.05.02","E02.03.02.02"] and
          rec["role"]=="natural_regeneration_and_tree_diversity","localized row100 evidence")
    wetland=cases["EPA_WETLAND_STATE_2021"]
    overview=sources[wetland["sources"][0]]["observed"]
    check(overview["cycle"]=="2021" and overview["page_revision_date"]=="2026-11-10" and
          overview["dataset_file_version"] is None and not wetland["potential_other_candidate_paths"],"condition cycle only")
    resource=cases["EPA_RESOURCES_AGGREGATE_2018"]
    main,context=[sources[key]["observed"] for key in resource["sources"]]
    check(main["reference_year"]==2018 and main["page_revision_date"]=="2026-01-22" and
          context["page_revision_date"]=="2025-12-19" and resource["role"]=="material_flow_statistical_output",
          "reference period and update dates separate")
    policy=cases["CBD_RESTORATION_TARGET_2"]
    target,framework=[sources[key]["observed"] for key in policy["sources"]]
    check(target["target"]=="2" and target["horizon_year"]==2030 and
          target["measured_achievement_verified"] is False and framework["decision"]=="15/4","policy reference only")
    check(all(c["wording_or_data_role_exclusion_only"] is True and
              c["engineering_positive_independently_confirmed"] is c["asset_payload_verified"] is False
              for c in cases.values()),"no positive engineering evidence or asset inspection")
    return len(sources)


def classify(case):
    if not case["fixed"]:
        return "hold_release"
    return {
        "natural_time_series":"review_row100_ecology","condition":"retain_state_assessment",
        "resource_aggregate":"retain_material_statistics","policy":"retain_normative_reference",
        "unresolved_mixed":"hold_main_assignment",
    }[case["role"]]


def possible_set_relations(review):
    negatives={c["id"] for c in review["current_cases"]}
    tested=set()
    for case in review["negative_evidence_models"]:
        left,right=set(case["a"]),set(case["e"])
        check(case["fits_exclusions"]==(not (left|right)&negatives),"identical exclusions in each model")
        if left==right:
            name="equal"
        elif left<right:
            name="strict_subset"
        elif left&right:
            name="overlap_with_A_only"
        else:
            name="different"
        check(name==case["name"],"abstract set relation")
        tested.add(name)
    check(tested=={"equal","strict_subset","overlap_with_A_only","different"},"negative evidence does not identify relation")
    return sorted(tested)


def run(responses):
    review=read("review.json")
    prop=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==prop["baseline"]==evidence["baseline"],"common commit")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"]
          and prop["status"]=="historical_candidate_held_no_patch","hold scope and gate")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"metadata only")
    relation=verify_context(review,prop)
    source_count=verify_evidence(review,evidence,responses)
    models=possible_set_relations(review)
    results={}
    for case in review["synthetic_fixtures"]:
        outcome=classify(case)
        check(outcome==case["expected"] and case["id"] not in results,case["id"])
        results[case["id"]]=outcome
    return {
        "result":"passed_203_eco_resource_exclusion_replay","baseline":review["baseline"],
        "mapping_row":203,"held_historical_relation":relation,"narrower_relation_independently_verified":False,
        "candidate_fields_changed":len(prop["changes"]),"actual_cases":len(review["current_cases"]),
        "source_receipts":source_count,"recorded_failures":len(evidence["blocked_access"]),
        "set_models_consistent_with_exclusions":models,"synthetic_fixtures":results,
        "asset_payloads_fetched":0,"formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional saved official source responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
