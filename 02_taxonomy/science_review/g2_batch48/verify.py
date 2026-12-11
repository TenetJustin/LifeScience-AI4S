"""Replay row 175's animal clinical, natural physiology, and human endpoint boundary."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH=Path(__file__).resolve().parent
REPO=BATCH.parents[2]
SCI="02_taxonomy/science_review/"
PAIR=["A08.06.03","E04.04.02"]
NONINFECTIOUS=["A08.06.02","E04.04.01.02"]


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
    check(tree["g2"]=="open","fixed gate")
    nodes={x["node_id"]:x for x in tree["nodes"]}
    check([nodes[code]["parent_id"] for code in PAIR]==["A08.06","E04.04"],"fixed clinical parents")
    check([nodes[code]["parent_id"] for code in NONINFECTIOUS]==["A08.06","E04.04.01"],
          "neighbor remains within animal health")
    for k,v in review["fixed_nodes"].items():
        check(v=={f:nodes[k][f] for f in v},"fixed node scope")
    rows={r["row"]:r for r in map(json.loads,git(base,SCI+"mapping_proposals.jsonl").splitlines())}
    row=rows[175]
    check(row==review["original_mapping"] and [row["a"],row["e"]]==PAIR,"exact row 175")
    check(row["base_relation"]=="overlaps" and row["proposed_relation"]==proposal["preserved_relation"]=="conditional_same_scope"
          and row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False,"preserved candidate")
    check(rows[174]==review["original_neighbor_174"] and [rows[174]["a"],rows[174]["e"]]==NONINFECTIOUS,
          "neighbor kept distinct")
    edit,=proposal["changes"]
    check((edit["row"],edit["field"])==(175,"scope_condition") and edit["before"]==row["scope_condition"]!=edit["after"] and
          proposal["held_neighbor"]==174,"only local scope")
    known=review["prior_natural_case"]
    old=json.loads(git(base,known["path"]))
    previous,=[case for case in old["fresh_publications"] if case["id"]==known["id"]]
    check(previous["primary_root_candidates"]==known["candidate_paths"]==["A04","E01"]
          and previous["scientific_delivery"]=="whole_animal_physiology","retained natural function contrast")
    return row["proposed_relation"]


def verify_cases(review,evidence,raw_folder):
    receipts={r["id"]:r for r in evidence["sources"]}
    cases={c["id"]:c for c in review["current_cases"]}
    check(len(receipts)==len(evidence["sources"])==5 and len(cases)==len(review["current_cases"])==3,
          "distinct source and publication counts")
    check({key for case in cases.values() for key in case["sources"]}==receipts.keys(),"source closure")
    blocked,=evidence["blocking_access"]
    check(blocked["http_status"]==403 and blocked["fallback"]=="FELINE_TRAUMA_2018_REGISTRY","documented normal fallback")
    for key,r in receipts.items():
        check(r["http_status"]==200 and r["locator"] and r["bytes"]>0 and re.fullmatch("[a-f0-9]{64}",r["sha256"]),key)
        if raw_folder:
            content=(raw_folder/f"{key}.raw").read_bytes()
            check(len(content)==r["bytes"] and hashlib.sha256(content).hexdigest()==r["sha256"],key)
    cats=cases["FELINE_TRAUMA_CLINICAL_COMPONENT"]
    pub=receipts[cats["sources"][0]]["observed"]
    check(pub["doi"]==cats["doi"]=="10.1111/jsap.12941" and pub["online"]==cats["online"]=="2018-11"
          and pub["print_issue"]==cats["printed"]=="2019-03","fixed publication date and issue")
    check(pub["observed_outputs"]==["injury_incidence","veterinary_discharge_survival"] and
          [part["candidate_paths"] for part in cats["published_components"]]==[PAIR,NONINFECTIOUS] and
          cats["primary_path_for_whole_asset"] is None,"separate components in published study")
    dog=cases["CANINE_PATELLA_EPIDEMIOLOGIC_COMPONENT"]
    source=receipts[dog["sources"][0]]["observed"]
    check(source["doi"]==dog["doi"]=="10.1186/s40575-016-0034-0" and source["online"]==dog["online"]=="2016-06-08"
          and dog["published_components"][0]["candidate_paths"]==NONINFECTIOUS,"documented noninfectious epidemiology")
    human=cases["HUMAN_FRACTURE_OUTCOME_DOG_CONTEXT"]
    docs=[receipts[key]["observed"] for key in human["sources"]]
    check(all(d["doi"]==human["doi"]=="10.1001/jamasurg.2019.0061" for d in docs)
          and docs[0]["print_issue"]==docs[1]["published"]==human["printed"]=="2019-05-01"
          and docs[1]["pmcid"]==docs[2]["pmcid"]=="PMC6537776","fixed human article identity")
    check(human["primary_path_for_whole_asset"]==["A07","E03"]
          and not docs[2]["cross_species_linkage_verified"],"human endpoint without false paired data")
    check(all(not c["asset_payload_verified"] and not c["component_release_identity_confirmed"] for c in cases.values()),
          "no claim to independent file versions")
    return len(receipts)


def replay(fixture):
    if not fixture["fixed"]:
        return "hold_release"
    roles={
        "animal_clinical_outcome":"row175_local_animal_clinical_scope",
        "animal_noninfectious_frequency":"row174_separate_noninfectious_scope",
        "mixed_clinical_and_epidemiology":"hold_main_keep_two_roles",
        "natural_physiology":"A04_E01_natural_measurement",
        "human_primary_outcome":"A07_E03_human_endpoint",
        "unbound_welfare":"hold_animal_health_link",
        "cross_species_mixed":"hold_cross_species_primary",
    }
    return roles[fixture["role"]]


def run(folder):
    review=read("review.json")
    proposal=read("proposed_edits.json")
    evidence=read("source_receipts.json")
    check(review["baseline"]==proposal["baseline"]==evidence["baseline"],"fixed commit")
    check(review["g2"]=="open" and not review["formal_acceptance"] and not review["automatic_conversion"] and
          not proposal["automatic_conversion"] and proposal["status"]=="proposed_not_applied","candidate guard")
    check(review["asset_payloads_fetched"]==evidence["asset_payloads_fetched"]==0,"metadata only")
    relation=verify_baseline(review,proposal)
    n=verify_cases(review,evidence,folder)
    results={}
    for fixture in review["synthetic_fixtures"]:
        verdict=replay(fixture)
        check(verdict==fixture["expected"] and fixture["id"] not in results,fixture["id"])
        results[fixture["id"]]=verdict
    return {
        "result":"passed_175_animal_clinical_and_human_endpoint_boundary_replay","baseline":review["baseline"],
        "mapping_row":175,"relation":relation,"candidate_fields":len(proposal["changes"]),
        "published_cases":len(review["current_cases"]),"retained_natural_observation":1,
        "source_receipts":n,"recorded_access_failures":len(evidence["blocking_access"]),
        "tests":results,"asset_payloads_fetched":0,"patch_on_repository":"not_applied",
        "formal_acceptance":False,"g2":"open",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir",type=Path,help="optional original source responses")
    print(json.dumps(run(parser.parse_args().response_dir),ensure_ascii=False,indent=2))
