"""Replay crop production, observed phenology, and independent method roles."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"
OPEN=["A08.01","E04.02"]


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git(base,path):
    return subprocess.check_output(["git","show",f"{base}:{path}"],cwd=REPO,encoding="utf-8")


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_scope(review,proposal):
    base=review["baseline"]
    tree=json.loads(git(base,"02_taxonomy/m1/candidate_nodes.json"))
    nodes={n["node_id"]:n for n in tree["nodes"]}
    check(tree["g2"]=="open" and review["open_two_level_nodes"]==OPEN,"base tree")
    level=json.loads(git(base,review["level_two_review"]))
    for code in OPEN:
        track=level["results"][code[0]]
        check(code in track["open_boundary_ids"] and track["level_two_inventory"][code]["containment_state"]=="open_boundary_conflict",
              "two-level open boundary")
    for key,snapshot in review["node_snapshots"].items():
        check(snapshot=={field:nodes[key][field] for field in snapshot},key)
    check([nodes[key]["parent_id"] for key in OPEN]==["A08","E04"],"separate parents")
    check(nodes["A08.01.02"]["parent_id"]=="A08.01" and nodes["E04.02.01.01"]["parent_id"]=="E04.02.01" and
          nodes["E04.02.01"]["parent_id"]=="E04.02","production endpoint ancestry")
    check(nodes["E04.02.02"]["parent_id"]=="E04.02" and nodes["A08.02"]["parent_id"]=="A08","additional scope not merged")
    rows={row["row"]:row for row in map(json.loads,git(base,SCI+"mapping_proposals.jsonl").splitlines())}
    check(set(proposal["held_relation_rows"])=={160,162,178} and
          all(row==rows[int(key)] for key,row in review["held_mapping_snapshots"].items()),"hold existing mapping entries")
    check([rows[160]["a"],rows[160]["e"]]==["A08.01.02","E04.02.01.01"] and
          rows[160]["proposed_relation"]=="conditional_same_scope","local crop output candidate")
    edited=set()
    for item in proposal["changes"]:
        code=item["id"]
        check(code in OPEN and code not in edited and item["field"]=="candidate_exclusion","narrow proposed edits")
        check(item["before"]==nodes[code]["candidate_exclusion"] and
              item["after"].startswith(item["before"]) and item["before"]!=item["after"],"preserved original exclusion")
        edited.add(code)
    check(edited==set(OPEN) and proposal["first_level_equivalence"] is False and
          proposal["second_level_equivalence"] is False,"no whole-scope equivalence")
    return len(edited)


def verify_cases(review,evidence,response_dir):
    src={item["id"]:item for item in evidence["sources"]}
    cases={case["id"]:case for case in review["new_cases"]}
    check(len(src)==len(evidence["sources"])==4 and len(cases)==len(review["new_cases"])==2,"source and case identities")
    check({key for case in cases.values() for key in case["source_ids"]}==src.keys(),"evidence closure")
    for key,s in src.items():
        check(s["http_status"]==200 and s["bytes"]>0 and s["locator"] and re.fullmatch("[a-f0-9]{64}",s["sha256"]),key)
        if response_dir:
            content=(response_dir/f"{key}.raw").read_bytes()
            check(len(content)==s["bytes"] and hashlib.sha256(content).hexdigest()==s["sha256"],key)
    crop=cases["STATCAN_2024_FIELD_CROPS_RELEASE"]
    release,catalog=[src[key]["observed"] for key in crop["source_ids"]]
    check(release["fixed_release_civil_date"]==crop["fixed_release_date"]=="2024-12-05" and release["reference_year"]==2024 and
          crop["candidate_second_level_paths"]==OPEN,"fixed StatCan release")
    check(release["outputs"]==["seeded_and_harvested_area","yield","production"] and
          catalog["table"]=="32-10-0359-01" and catalog["page_modified"]=="2026-12-10" and
          not catalog["immutable_2024_table_subset_verified"],"distinct aggregates and live catalogue")
    camera=cases["ORNL_PHENOCAM_V2_REFERENCE"]
    owner,registry=[src[key]["observed"] for key in camera["source_ids"]]
    check(owner["edition"]==registry["edition"]==camera["registry_edition"]=="2" and
          owner["doi"]==registry["doi"]=="10.3334/ornldaac/1674","fixed ORNL DOI edition")
    check(owner["owner_publication_date"]==registry["created_as_registered"]=="2019-09-04" and
          registry["issued_as_registered"]=="2019-01-01" and not camera["candidate_second_level_paths"],
          "retain dates disagreement and unknown crop component")
    check(registry["observed_product_unit"]=="image_region_of_interest_aggregated_time_series" and
          all(not case["exact_payload_version_verified"] for case in cases.values()),"derived array, no file validation")
    return len(src)


def verify_history(review):
    base=review["baseline"]
    plant,method=review["earlier_cases"]
    prior=json.loads(git(base,plant["path"]))
    found,=[item for item in prior["observed"] if item["id"]==plant["id"]]
    check(found["role"]=="individual_phenology_time_status" and
          all(code in found["reason"] for code in plant["candidate_paths"]),"direct natural observation contrast")
    stress=json.loads(git(base,method["path"]))
    entry,=[item for item in stress["cases"] if item["case_id"]==method["id"]]
    check([entry["m1"]["primary_a"],entry["m1"]["primary_e"]]==method["candidate_paths"],"independent benchmark contrast")
    return len(review["earlier_cases"])


def classify(case):
    if not case["fixed"]:
        return "hold_release_identity"
    return {
        "crop_estimate":"root_shared_crop_output","field_phenotype":"review_crop_scope_measurement_distinct",
        "context_tag":"hold_crop_claim","direct_natural_pheno":"review_natural_whole_plant_scope",
        "derived_ROI":"retain_derived_array_role","evaluation":"review_method_scope","catalogue":"retain_catalogue_identity",
    }[case["role"]]


def run(response_dir):
    review=read("review.json")
    proposal=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==proposal["baseline"]==evidence["baseline"],"fixed commit")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"] and
          not proposal["automatic_conversion"] and proposal["status"]=="proposed_not_applied","candidate guard")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"publication metadata only")
    fields=verify_scope(review,proposal)
    srcs=verify_cases(review,evidence,response_dir)
    previous=verify_history(review)
    results={}
    for case in review["synthetic_fixtures"]:
        outcome=classify(case)
        check(outcome==case["expected"] and case["id"] not in results,case["id"])
        results[case["id"]]=outcome
    return {
        "result":"passed_crop_output_and_phenology_second_level_replay","baseline":review["baseline"],
        "open_second_level_nodes":OPEN,"candidate_fields":fields,"new_official_release_cases":len(review["new_cases"]),
        "historical_cases_replayed":previous,"official_response_hashes":srcs,"synthetic_fixtures":results,
        "asset_payloads_fetched":0,"patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional cached official publication responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
