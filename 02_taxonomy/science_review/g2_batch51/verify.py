"""Replay natural plant morphology, flowering evidence, and observation-unit boundaries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"
OPEN=["A03.03","E01.06"]


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git(base,path):
    return subprocess.check_output(["git","show",f"{base}:{path}"],cwd=REPO,encoding="utf-8")


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_scope(review,proposal):
    commit=review["baseline"]
    tree=json.loads(git(commit,"02_taxonomy/m1/candidate_nodes.json"))
    nodes={n["node_id"]:n for n in tree["nodes"]}
    check(tree["g2"]=="open" and review["open_second_level"]==OPEN,"fixed open state")
    level=json.loads(git(commit,review["level_two_review"]))
    for code in OPEN:
        group=level["results"][code[0]]
        check(code in group["open_boundary_ids"] and group["level_two_inventory"][code]["containment_state"]=="open_boundary_conflict",
              "canonical open-boundary state")
    for code,snapshot in review["node_snapshots"].items():
        check(snapshot=={key:nodes[code][key] for key in snapshot},code)
    check(nodes["A03.03.04"]["parent_id"]=="A03.03" and nodes["E01.06.01.04"]["parent_id"]=="E01.06.01" and
          nodes["E01.06.01"]["parent_id"]=="E01.06","organ development stays nested")
    check(nodes["E01.06.02"]["parent_id"]=="E01.06" and
          nodes["E01.07.03.02"]["parent_id"]=="E01.07.03","tissue and whole-plant boundaries")
    rows={r["row"]:r for r in map(json.loads,git(commit,SCI+"mapping_proposals.jsonl").splitlines())}
    check(set(proposal["held_mapping_rows"])=={39,41,52} and
          all(snapshot==rows[int(key)] for key,snapshot in review["mapping_snapshots"].items()),"existing mappings exact")
    check(rows[41]["proposed_relation"]=="conditional_same_scope" and rows[52]["proposed_relation"]=="broader_than_candidate",
          "no promotion or merge")
    for reference in proposal["held_prior_scope_refs"]:
        old=json.loads(git(commit,reference))
        check(old["status"]=="proposed_not_applied" and old["changes"],"old proposals remain available")
    edited=set()
    for item in proposal["changes"]:
        code=item["node_id"]
        check(code in OPEN and code not in edited and item["field"]=="candidate_exclusion","narrow field only")
        check(item["before"]==nodes[code]["candidate_exclusion"]!=item["after"] and
              item["after"].startswith(item["before"]),"preserved old wording")
        check("标本" in item["after"] and "纵向" in item["after"],"documented unit distinction")
        edited.add(code)
    check(edited==set(OPEN) and proposal["no_second_level_equivalence"],"no full-scope mapping")
    return len(edited)


def verify_sources(review,evidence,response_dir):
    sources={r["id"]:r for r in evidence["sources"]}
    works={case["id"]:case for case in review["new_cases"]}
    check(len(sources)==len(evidence["sources"])==2 and len(works)==len(review["new_cases"])==2,"source and work identities")
    check(set(sources)=={key for case in works.values() for key in case["source_ids"]},"simple source closure")
    check(len(evidence["blocked_access"])==2 and all(r["http_status"]==403 and r["fallback_id"] in sources
                                                  for r in evidence["blocked_access"]),"real publisher blocks and fallback")
    for case in works.values():
        receipt=sources[case["source_ids"][0]]
        observed=receipt["observed"]
        check(case["doi"]==observed["doi"] and case["online"]==observed["online"] and receipt["http_status"]==200 and
              receipt["bytes"]>0 and re.fullmatch("[a-f0-9]{64}",receipt["sha256"]),"exact publication identity")
        check(case["verified_same_entity_trajectory"] is case["file_version_verified"] is False,"no observed entity links asserted")
        if response_dir:
            content=(response_dir/f'{receipt["id"]}.raw').read_bytes()
            check(len(content)==receipt["bytes"] and hashlib.sha256(content).hexdigest()==receipt["sha256"],receipt["id"])
    morphology=works["NATURAL_WOODY_LEAF_SHAPE_2024"]
    obs=sources[morphology["source_ids"][0]]["observed"]
    check(morphology["observed_unit"]=="leaf_morphology_of_specimen" and not morphology["possible_scientific_routes"] and
          not obs["same_organ_repeated_development_verified"] and obs["print_issue"]=="2024-12-01","static organ evidence")
    flowering=works["FIELD_AND_HERBARIUM_FLOWERING_2015"]
    obs=sources[flowering["source_ids"][0]]["observed"]
    check(flowering["possible_scientific_routes"]==["A05.01.02","E01.07.03.02"] and
          flowering["primary_result"]=="flowering_timing_comparison" and not obs["paired_same_individual_series_verified"],
          "phenology estimate with no paired identity")
    return len(sources)


def verify_prior(review):
    count=0
    for case in review["previous_cases"]:
        original=json.loads(git(review["baseline"],SCI+f'g2_batch{case["batch"]}/review.json'))
        old,=[item for item in original["cases"] if item["id"]==case["id"]]
        check(old["primary_paths"]==case["paths"],"retained original comparator")
        count+=1
    return count


def classify(example):
    if not example["fixed"]:
        return "hold_release"
    return {
        "static_organ":"hold_developmental_claim",
        "within_plant_different_organs":"retain_variable_units_no_same_leaf_followup",
        "identified_organ_development":"review_row41_local_organ_development",
        "specimen_phenology_proxy":"review_phenology_preserve_inference",
        "proxy_comparison":"do_not_infer_paired_individuals",
        "whole_plant_observation":"review_whole_plant_branch",
        "nested_label":"hold_independent_component",
    }[example["role"]]


def run(response_dir):
    review=read("review.json")
    prop=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==prop["baseline"]==evidence["baseline"],"same pinned snapshot")
    check(review["g2"]=="open" and not review["formal_acceptance"] and
          review["automatic_conversion"] is prop["automatic_conversion"] is False and
          prop["status"]=="proposed_not_applied","scientific candidate guards")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"no payload")
    fields=verify_scope(review,prop)
    srcs=verify_sources(review,evidence,response_dir)
    previous=verify_prior(review)
    tests={}
    for case in review["synthetic_fixtures"]:
        answer=classify(case)
        check(answer==case["expected"] and case["id"] not in tests,case["id"])
        tests[case["id"]]=answer
    return {
        "result":"passed_plant_organ_unit_and_phenology_second_level_replay","baseline":review["baseline"],
        "open_second_level":OPEN,"candidate_fields":fields,"new_publications":len(review["new_cases"]),
        "prior_cases_replayed":previous,"source_receipts":srcs,"actual_publisher_blocks":len(evidence["blocked_access"]),
        "synthetic_fixtures":tests,"new_verified_organ_longitudinal_assets":0,
        "asset_payloads_fetched":0,"patch_on_repository":"not_applied","g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional original publishing responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
