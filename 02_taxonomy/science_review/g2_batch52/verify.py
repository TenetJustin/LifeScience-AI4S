"""Replay an existing category migration and safe evidence for organizational scale."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"
OPEN=["E05.02","E05.03"]


def read(name):
    return json.loads((BATCH/name).read_text(encoding="utf-8"))


def git(commit,path):
    return subprocess.check_output(["git","show",f"{commit}:{path}"],cwd=REPO,encoding="utf-8")


def check(test,label):
    if not test:
        raise ValueError(label)


def verify_tree(review):
    base=review["baseline"]
    old=json.loads(git(base,"02_taxonomy/phase_03/baseline/taxonomy_e.json"))
    current=json.loads(git(base,"02_taxonomy/m1/candidate_nodes.json"))
    history=json.loads(git(base,"02_taxonomy/m1/node_history.json"))
    recorded=review["historical_migration"]
    legacy={node["node_id"]:node for node in old["nodes"]}
    nodes={node["node_id"]:node for node in current["nodes"]}
    check(current["g2"]=="open" and review["nodes_reviewed"]==OPEN,"pinned gate and scope")
    check(recorded["old_node_id"]=="E05.03.01.01" and recorded["old_parent"]=="E05.03.01" and
          legacy[recorded["old_node_id"]]["parent_id"]==recorded["old_parent"],"original placement")
    event,=[event for event in history["historical_paths"] if event["old_node_id"]==recorded["old_node_id"]]
    target,=event["targets"]
    check(event["action"]==recorded["action"]=="reparented" and target["node_id"]==recorded["new_node_id"]=="E05.02.03",
          "exact historical replacement")
    check(history["formal_migration"] is recorded["formal_migration"] is False and
          recorded["from_version"]==history["from_version"]=="phase03-v1.0" and
          recorded["to_version"]==history["to_version"]=="m1-draft.1","candidate migration only")
    check(recorded["old_node_id"] not in nodes and nodes[target["node_id"]]["parent_id"]==recorded["new_parent"]=="E05.02",
          "current location moved")
    for key,description in review["current_nodes"].items():
        check(description["parent_id"]==nodes[key]["parent_id"] and
              set(description["children"])=={node["node_id"] for node in nodes.values() if node["parent_id"]==key},
              "current parent and direct children: "+key)
    check(set(review["current_nodes"]["E05.03"]["children"])=={"E05.03.01","E05.03.02"} and
          review["current_nodes"]["E05.03.01"]["children"]==["E05.03.01.02"],"current multicellular parent boundary")
    review_trace=json.loads(git(base,review["open_tracking_report"]))
    check(set(OPEN)<=set(review_trace["remainder_without_direct_trace"]) and review_trace["open_nodes"]==20 and
          review_trace["formal_node_closures"]==0,"unverified positive scope and open tracks")

    mappings={row["row"]:row for row in map(json.loads,git(base,SCI+"mapping_proposals.jsonl").splitlines())}
    for key,details in review["held_mapping_rows"].items():
        check(details=={field:mappings[int(key)][field] for field in details},"preserved cross-track record")
        check(details["usable_for_automatic_conversion"] is details["exact_match_authorized"] is False,"preserved guards")
    check([mappings[row]["e"] for row in (197,198,199)]==["E05.02.03","E05.03.01.02","E05.03.02"],"distinct current endpoints")
    check(review["proposal"]["changes"]==[] and review["proposal"]["pending_nodes"]==OPEN,"no closure or patch")
    return recorded


def verify_sources(review,evidence,raw_dir):
    sources={source["id"]:source for source in evidence["official_sources"]}
    check(len(sources)==len(evidence["official_sources"])==4,"four official source pages")
    check({key for assessment in review["assessments"] for key in assessment["source_ids"]}==sources.keys(),"small source closure")
    for key,source in sources.items():
        check(source["http_status"]==200 and source["bytes"]>0 and source["locator"] and
              re.fullmatch("[a-f0-9]{64}",source["sha256"]),key)
        if raw_dir:
            raw=(raw_dir/f"{key}.raw").read_bytes()
            check(len(raw)==source["bytes"] and hashlib.sha256(raw).hexdigest()==source["sha256"],key)
    human=sources["OPENSTAX_AP2_NATURAL_ORGANIZATION"]["observed"]
    plant=sources["OPENSTAX_BIO2_NATURAL_PLANT_LEVELS"]["observed"]
    check((human["edition"],human["section"],human["book_date"])==("Anatomy and Physiology 2e","1.2","2022-04-20"),
          "human textbook identity")
    check((plant["edition"],plant["section"],plant["book_date"])==("Biology 2e","30.1","2018-03-28"),
          "plant textbook identity")
    check(human["units_comparable"]==plant["units_comparable"]==["cell","tissue","organ"],"natural organizational levels")
    property_document=sources["DATACITE_46_RELATION_DEFINITIONS"]["observed"]
    appendix=sources["DATACITE_46_PART_SEMANTICS"]["observed"]
    check(property_document["edition"]==appendix["edition"]=="DataCite Metadata Schema 4.6" and
          property_document["section"]=="12 RelatedIdentifier" and appendix["role"]=="resource_part_relation_not_measurement_evidence",
          "formal relationship evidence limited to metadata")
    check([n["node"] for n in review["assessments"]]==OPEN and
          all(not n["direct_positive_verified"] for n in review["assessments"]),"both only supported as limited exclusions")
    return len(sources)


def verify_history(review):
    old=review["historical_natural_case"]
    source=json.loads(git(review["baseline"],old["path"]))
    case,=[row for row in source["new_cases"] if row["id"]==old["id"]]
    check(case["observed_unit"]=="leaf_morphology_of_specimen" and
          case["primary_result"]=="comparative_leaf_shape_and_variation" and
          not case["verified_same_entity_trajectory"] and old["does_not_route_to_E05"],"old natural contrast")
    return 1


def classify(case):
    if not case["fixed"]:
        return "hold_asset_identity"
    return {
        "natural_cell":"review_natural_cell_science","natural_tissue":"review_natural_tissue_science",
        "nested_label":"hold_separate_cell_claim","part_relation_only":"retain_metadata_without_scientific_assignment",
        "resource_record_only":"verify_primary_scientific_result","descriptive_doc":"review_document_not_data_release",
        "mixed_unbound":"hold_primary_classification",
    }[case["role"]]


def run(raw_dir):
    review=read("review.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==evidence["baseline"],"fixed base")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"] and
          not review["positive_engineering_scope_verified"],"no gate or engineering evidence claim")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"metadata only")
    migration=verify_tree(review)
    official=verify_sources(review,evidence,raw_dir)
    previous=verify_history(review)
    fixtures={}
    for case in review["synthetic_fixtures"]:
        result=classify(case)
        check(result==case["expected"] and case["id"] not in fixtures,case["id"])
        fixtures[case["id"]]=result
    return {
        "result":"passed_structural_migration_and_natural_unit_boundary_replay","baseline":review["baseline"],
        "nodes_with_limited_safe_unit_evidence":OPEN,"historical_old_node":migration["old_node_id"],
        "candidate_current_node":migration["new_node_id"],"official_pages_verified":official,
        "prior_natural_comparators":previous,"synthetic_fixtures":fixtures,
        "direct_positive_engineering_releases":0,"formal_node_closures":0,"candidate_fields_changed":0,
        "asset_payloads_fetched":0,"formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional original public source responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
