"""Replay the A03 morphology, organ function, diagnosis, and method boundaries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
FIELDS = {"candidate_definition","candidate_inclusion","candidate_exclusion"}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    result = subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )
    return json.loads(result)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_tree(review, proposal):
    base = review["baseline"]
    candidate = at_commit(base, "02_taxonomy/m1/candidate_nodes.json")
    nodes = {item["node_id"]: item for item in candidate["nodes"]}
    check(candidate["g2"] == "open" and nodes["A03"]["parent_id"] == "A-ROOT", "fixed first-level baseline")
    duplicates = {
        code for code,node in nodes.items() if node["parent_id"] in {"A-ROOT","E-ROOT"}
        and node["candidate_definition"] == node["candidate_exclusion"]
    }
    check(len(duplicates) == 22 and "A03" in duplicates, "root duplicate before")
    old = {field:nodes["A03"][field] for field in FIELDS}
    history = at_commit(base, proposal["historical_scope_path"])
    earlier, = [node for node in history["nodes"] if node["node_id"] == "A03"]
    check(earlier == proposal["historical_scope_proposal"] and earlier["previous"] == old ==
          review["old_A03_scope"], "preserve both canonical and earlier proposal")
    staged = dict(old)
    written = set()
    for edit in proposal["changes"]:
        field = edit["field"]
        check(edit["node_id"] == "A03" and field in FIELDS and field not in written, "only A03 top scope")
        check(edit["before"] == old[field] != edit["after"], "strict prior value")
        staged[field] = edit["after"]
        written.add(field)
    check(written == FIELDS and len(set(staged.values())) == 3, "definition, inclusion, exclusion distinct")
    check(all(name in staged["candidate_exclusion"] for name in ["A04","A07","A10"]) and
          "横断面" in staged["candidate_inclusion"] and "纵向" in staged["candidate_inclusion"], "scope conditions")
    neighbors = {"A04","A05","A07","A10","E01.06","E01.07","E03","E06"}
    check(set(proposal["unchanged_comparison_nodes"]) == neighbors <= nodes.keys() and
          review["unchanged_leaf_paths"] is True, "neighbor scopes unmodified")
    check(nodes["A03.03"]["parent_id"] == nodes["A03.04"]["parent_id"] == "A03" and
          nodes["E01.06"]["parent_id"] == nodes["E01.07"]["parent_id"] == "E01", "fixed subtree boundaries")

    previous = at_commit(base, proposal["previous_top_level_review"])
    more_recent = at_commit(base, proposal["previous_additional_review"])
    already = set(previous["reviewed_top_level_nodes"]) | set(more_recent["candidate_first_level_nodes"])
    check(len(already) == 8 and already <= duplicates and "A03" not in already, "earlier reviewed projection")
    remaining = duplicates - already - {"A03"}
    check(len(remaining) == 13, "deferred root reviews")
    return len(written), len(remaining)


def verify_cases(review, evidence, response_dir):
    accepted = {s["id"]:s for s in evidence["sources"]}
    current = {c["id"]:c for c in review["new_publications"]}
    check(len(accepted) == len(evidence["sources"]) == 7 and len(current) == len(review["new_publications"]) == 5,
          "separate publication and receipt counts")
    check(set(accepted) == {key for case in current.values() for key in case["source_ids"]}, "citation closure")
    blocked, = evidence["access_blocks"]
    check(blocked["http_status"] == 403 and blocked["id"] == "FETAL_STRUCT_1992_PUBLISHER" and
          blocked["fallback"] == "FETAL_STRUCT_1992_REGISTRY", "actual authorized fallback")
    for code, r in accepted.items():
        check(r["http_status"] == 200 and r["bytes"] > 0 and r["locator"] and
              re.fullmatch("[a-f0-9]{64}", r["sha256"]), code)
        if response_dir:
            cached = (response_dir / f"{code}.raw").read_bytes()
            check(len(cached) == r["bytes"] and hashlib.sha256(cached).hexdigest() == r["sha256"], code)
    for case in current.values():
        for ref in case["source_ids"]:
            obs = accepted[ref]["observed"]
            check(obs["doi"] == case["doi"] and obs.get("published",obs.get("print_issue")) == case["issued"], "publication identity")
        check(case["underlying_data_version"] is None and case["asset_payload_verified"] is False, "paper cannot stand in for a dataset")

    morphology = current["FETAL_CARDIAC_NORMAL_CROSS_SECTION_1992"]
    obs = accepted[morphology["source_ids"][0]]["observed"]
    check(morphology["possible_roots"] == ["A03","E01"] and morphology["candidate_children"] == ["A03.03","E01.06"]
          and obs["scientific_object"] == "cross_sectional_cardiac_dimensions" and obs["online_record"] == "2003-03-05"
          and morphology["same_entity_repeat_verified"] is False, "historical cross-sectional structure")
    function = current["FETAL_FORAMEN_OVALE_FLOW_2021"]
    check(function["possible_roots"] == ["A04","E01"] and function["candidate_children"] == ["A04.01","E01.07"]
          and accepted[function["source_ids"][-1]]["observed"]["scientific_object"] == "blood_flow_with_area_as_input",
          "anatomical input distinct from blood flow")
    clinic = current["CLINICAL_FETAL_CARDIAC_DIAGNOSES_2022"]
    check(clinic["possible_roots"] == ["A07","E03"] and
          accepted[clinic["source_ids"][0]]["observed"]["scientific_object"] == "clinical_diagnostic_discrepancies",
          "patient diagnosis remains clinical")
    method = current["ULTRASOUND_PLANE_ALGORITHM_EVALUATION_2020"]
    check(method["possible_roots"] == ["A10","E06"] and
          accepted[method["source_ids"][0]]["observed"]["scientific_object"] == "image_plane_classification_performance",
          "research material does not define benchmark root")
    mixed = current["FETAL_STRUCTURE_AND_HEMODYNAMIC_RATIOS_2025"]
    check(mixed["possible_roots"] == mixed["candidate_children"] == [] and
          accepted[mixed["source_ids"][0]]["observed"]["scientific_object"] == "normal_structure_and_hemodynamics",
          "fixed publication, unresolved mixed input")
    return len(accepted)


def verify_previous(review):
    by_id = {case["id"]:case for case in review["prior_cases"]}
    check(len(by_id) == len(review["prior_cases"]) == 3, "three earlier cases")
    for record in by_id.values():
        prior = at_commit(review["baseline"], SCI + f'g2_batch{record["batch"]}/review.json')
        sampled, = [case for case in prior["cases"] if case["id"] == record["id"]]
        check(sampled["primary_paths"] == record["primary_paths"], "old candidate scope")
    check(by_id["S10-3D-ATLAS-ORGAN-LABELS"]["primary_paths"] == [] and
          by_id["S14-HF003-WOODY-PHENOLOGY-37"]["primary_paths"][0].startswith("A05."), "nested and plant contrasts")
    return len(by_id)


def classify(fixture):
    if not fixture["fixed"]:
        return "hold_release"
    outcomes = {
        "morphology":"A03_E01_06_morphology_reference", "function":"A04_E01_07_function",
        "clinical":"A07_E03_clinical", "benchmark":"A10_E06_method",
        "nested_label":"retain_parent_scope_hold_independent_organ",
        "cross_section_labeled_longitudinal":"retain_stage_reference_hold_trajectory",
        "mixed":"hold_main_assignment", "whole_plant":"retain_A05_E01_07_plant_scope",
        "tissue_formation":"A03_E01_06_preserve_structure_question",
    }
    return outcomes[fixture["primary_delivery"]]


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    evidence = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == evidence["baseline"], "shared baseline")
    check(review["g2"] == "open" and review["formal_acceptance"] is review["automatic_conversion"] is False
          and proposal["status"] == "proposed_not_applied" and proposal["automatic_conversion"] is False, "candidate guard")
    check(evidence["asset_payloads_fetched"] == review["asset_payloads_fetched"] == 0, "origin metadata")
    fields, remaining = verify_tree(review, proposal)
    sources = verify_cases(review, evidence, response_dir)
    historical = verify_previous(review)
    decisions = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture)
        check(result == fixture["expected"] and fixture["id"] not in decisions, fixture["id"])
        decisions[fixture["id"]] = result
    return {
        "result":"passed_A03_morphology_and_neighboring_scopes_replay","baseline":review["baseline"],
        "candidate_first_level_node":"A03","candidate_fields_replayed":fields,
        "remaining_roots_without_review_in_combined_projection":remaining,
        "new_publications":len(review["new_publications"]),"historical_cases_replayed":historical,
        "source_receipts":sources,"actual_access_blocks":len(evidence["access_blocks"]),
        "synthetic_fixtures":decisions,"asset_payloads_fetched":0,"patch_on_repository":"not_applied",
        "formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional cache of official source responses")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
