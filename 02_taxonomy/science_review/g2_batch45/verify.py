"""Replay S07's research-evaluation, bibliography, and scientific-release roles."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
RESEARCH = ["A10.05.01","E06.03.02.01"]
PREDICTION = ["A10.04.02","E06.03.01.02"]


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git_text(commit,path):
    return subprocess.check_output(
        ["git","show",f"{commit}:{path}"],cwd=REPO,encoding="utf-8",
    )


def git_json(commit,path):
    return json.loads(git_text(commit,path))


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_scope(review,prop):
    base=review["baseline"]
    original=git_json(base,"02_taxonomy/m1/conflict_review.json")
    s07,=[x for x in original["items"] if x["issue_id"]=="S07"]
    check(review["original_issue"]==s07 and s07["m1_rule"]["decision"]==prop["historical_candidate_rule"],"original S07")
    rows={r["row"]:r for r in map(json.loads,git_text(base,SCI+"mapping_proposals.jsonl").splitlines())}
    for key,row_id,paths in [("216",216,PREDICTION),("218",218,RESEARCH)]:
        row=rows[row_id]
        check(review["fixed_rows"][key]==row and [row["a"],row["e"]]==paths,"exact endpoint identity")
        check(row["proposed_relation"]=="conditional_same_scope" and
              row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False,"held relation")
    change,=prop["changes"]
    check((change["row"],change["field"])==(218,"scope_condition") and prop["unchanged_related_row"]==216,
          "only one scope candidate")
    check(change["before"]==rows[218]["scope_condition"]!=change["after"] and "无工具调用" in change["after"],
          "preserve task versus execution distinction")
    tree=git_json(base,"02_taxonomy/m1/candidate_nodes.json")
    check(tree["g2"]=="open","fixed open gate")
    nodes={x["node_id"]:x for x in tree["nodes"]}
    check([nodes[k]["parent_id"] for k in RESEARCH]==["A10.05","E06.03.02"] and
          [nodes[k]["parent_id"] for k in PREDICTION]==["A10.04","E06.03.01"],"method and research branches")
    initial=git_json(base,prop["first_review_path"])
    prior={x.get("asset"):x for x in initial["cases"]}
    stress=git_json(base,"02_taxonomy/m1/stress_review.json")
    examples={x["case_id"]:x["m1"] for x in stress["cases"]}
    for case in review["previous_cases"]:
        key=case["case_id"]
        selected=examples[key]
        paths=case["expected_paths"]
        check(prior[key]["nodes"][:2]==paths==[selected["primary_a"],selected["primary_e"]],
              "keep original limited candidate routes")
    return len(review["previous_cases"])


def verify_evidence(review,evidence,raw_dir):
    cases={case["id"]:case for case in review["new_cases"]}
    src={ref["id"]:ref for ref in evidence["sources"]}
    check(len(src)==len(evidence["sources"])==7 and len(cases)==len(review["new_cases"])==5,"distinct publications and receipts")
    check(set(src)=={key for case in cases.values() for key in case["source_ids"]},"citation closure")
    blocked,=evidence["actual_blocked_attempts"]
    check(blocked["http_status"]==429 and blocked["fallback"] in src,"failed first access and documented route")
    for name,receipt in src.items():
        check(receipt["http_status"]==200 and receipt["bytes"]>0 and receipt["locator"] and
              re.fullmatch("[a-f0-9]{64}",receipt["sha256"]),name)
        if raw_dir:
            raw=(raw_dir/f"{name}.raw").read_bytes()
            check(len(raw)==receipt["bytes"] and hashlib.sha256(raw).hexdigest()==receipt["sha256"],name)
    paper=cases["PAPERBENCH_RESEARCH_TASKS_V1"]
    raw=src["PAPERBENCH_V1_RECORD"]["observed"]
    check(paper["identity"]=="arXiv:"+raw["arxiv"] and paper["date"]==raw["version_date"]=="2025-04-02" and
          raw["benchmark_object"]=="research_replication_work_product" and
          not paper["package_version_located_at_publication_level"],"publication version and task purpose")
    phys=cases["PHYSBENCH_PHYSICAL_REASONING_V2"]
    raw=src["PHYSBENCH_V2_RECORD"]["observed"]
    check(phys["identity"]=="arXiv:"+raw["arxiv"] and phys["date"]==raw["version_date"]=="2025-01-29" and
          raw["benchmark_object"]=="physical_world_understanding","independent physical contrast")
    ads=cases["ADS_BIBLIOGRAPHIC_SERVICE"]
    check(ads["role"]=="bibliographic_evidence_index" and src["ADS_OFFICIAL_HELP"]["observed"]["live_snapshot_version"] is None and
          ads["date"]==src["ADS_FIXED_OVERVIEW_AUTHOR_RECORD"]["observed"]["version_date"]=="2000-02-04",
          "current index and historical paper identity")
    dr=cases["GAIA_DR3_FORMAL_DATA_RELEASE"]
    doc=cases["GAIA_DR3_DESCRIPTIVE_PAPER_2023"]
    check(dr["date"]==src["ESA_GAIA_DR3_OFFICIAL"]["observed"]["issued"]=="2022-06-13" and
          dr["package_version_located_at_publication_level"],"official data release found")
    check(doc["date"]==src["GAIA_DR3_DESCRIPTION_REGISTRY"]["observed"]["online"]=="2023-06-16" and
          doc["role"]!=dr["role"] and not doc["package_version_located_at_publication_level"],"article separate")
    check(all(not c["candidate_life_paths"] and not c["run_log_verified"] for c in cases.values()),"external roles and no claimed trace")
    return len(src)


def classify(example):
    if not example["fixed"]:
        return "hold_fixed_release"
    role=example["role"]
    life=example["life_domain_evidenced"]
    if role=="research_task":
        return "row218_task_layers_separate" if life else "external_research_analogy"
    if role=="predictive_benchmark":
        return "row216_independent_prediction" if life else "external_general_benchmark"
    fixed_roles={
        "bibliographic_index":"retain_index_role","publication":"retain_source_document",
        "science_release":"retain_science_release_identity","result_no_run":"score_claim_only_run_unverified",
    }
    return fixed_roles[role]


def run(raw_dir):
    review=read("review.json")
    prop=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==prop["baseline"]==evidence["baseline"],"fixed commit")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"]
          and prop["status"]=="proposed_not_applied","candidate guard")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"metadata only")
    earlier=verify_scope(review,prop)
    count=verify_evidence(review,evidence,raw_dir)
    results={}
    for example in review["synthetic_fixtures"]:
        result=classify(example)
        check(result==example["expected"] and example["id"] not in results,example["id"])
        results[example["id"]]=result
    return {
        "result":"passed_S07_research_benchmark_and_evidence_scope_replay","baseline":review["baseline"],
        "scope_candidate_fields":len(prop["changes"]),"existing_cases_replayed":earlier,
        "new_reference_cases":len(review["new_cases"]),"source_receipts":count,
        "recorded_access_failures":len(evidence["actual_blocked_attempts"]),
        "synthetic_fixtures":results,"asset_payloads_fetched":0,"verified_runtime_logs":0,
        "formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional saved official source responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
