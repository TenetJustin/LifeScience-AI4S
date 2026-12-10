"""Replay the related fossil taxonomy and topology candidates."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIRS = {
    82: ["A06.01.01", "E02.01.01.01"],
    83: ["A06.01.02", "E02.01.01.02"],
}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, relative):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{relative}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, patch):
    commit = review["baseline"]
    text = at_commit(commit, "science_review/mapping_proposals.jsonl")
    mappings = {row["row"]: row for row in map(json.loads, text.splitlines())}
    touched = set()
    for update in patch["changes"]:
        number = update["row"]
        check(number in PAIRS and number not in touched, "distinct adjacent proposals")
        prior = mappings[number]
        check(review["baseline_mappings"][str(number)] == prior and [prior["a"], prior["e"]] == PAIRS[number],
              "baseline row and pair")
        check((update["registry"], update["field"]) == ("mapping_proposals", "scope_condition"), "scope field")
        check(update["before"] == prior["scope_condition"] != update["after"], "preserved original value")
        staged = deepcopy(prior)
        staged[update["field"]] = update["after"]
        check({key for key in staged if staged[key] != prior[key]} == {"scope_condition"}, "condition only")
        check(staged["proposed_relation"] == "conditional_same_scope" and staged["status"] == "under_scientific_review", "mapping candidate")
        check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "mapping guard")
        touched.add(number)
    check(touched == set(PAIRS) and not touched.intersection(patch["neighbors_untouched"]), "unchanged neighbors")
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline open")
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    for key, old in patch["baseline_leaf_values"].items():
        check(old == {name: nodes[key][name] for name in old}, key)
    return len(touched)


def verify_metadata(review, manifest):
    sources = {row["id"]: row for row in manifest["sources"]}
    check(len(sources) == len(manifest["sources"]), "unique source receipt")
    cases = {item["id"]: item for item in review["metadata_cases"]}
    check(len(cases) == len(review["metadata_cases"]), "unique published cases")
    used = {key for key, row in sources.items() if row["used"]}
    check(set.union(*(set(item["source_ids"]) for item in cases.values())) == used, "evidence citation coverage")
    for key, item in sources.items():
        check(item["locator"] and item["observed"]["scope"], key)
        if item["used"]:
            check(item["http_status"] == 200 and item["bytes"] > 0, key)
            check(re.fullmatch("[a-f0-9]{64}", item["sha256"]) is not None, key)
        else:
            check(item["http_status"] is None and "timed out" in item["error"], "actual metadata timeout")

    specimen = cases["FELID_REDETERMINATION_V1"]
    figshare = sources["FELID_REIDENT_FIGSHARE"]["observed"]
    index = sources["FELID_REIDENT_DOI"]["observed"]
    check(specimen["doi"] == figshare["doi"] == index["doi"], "reidentification DOI")
    check(specimen["version"] == figshare["version"] == 1 and index["version"] == "1", "supplement version")
    check(specimen["paths"] == PAIRS[82], "specimen role")
    matrix = cases["MORPHOBANK_MATRIX_X30433"]
    data_matrix = sources["MORPHOBANK_X30433"]["observed"]
    project = sources["MORPHOBANK_PROJECT5663"]["observed"]
    check(matrix["doi"] == data_matrix["doi"] != matrix["project_doi"] == project["doi"], "matrix versus project")
    check(data_matrix["project_id"] == project["project_id"] and matrix["version"] is data_matrix["version"] is None, "registered IDs")
    check(matrix["paths"] == [], "matrix does not independently deliver a tree")
    reference = cases["DINO_REFERENCE_TREE_V1"]
    origin = sources["DINO_TREE_FIGSHARE"]["observed"]
    ref_index = sources["DINO_TREE_DOI"]["observed"]
    check(reference["doi"] == origin["doi"] == ref_index["doi"], "standalone deposited tree")
    check(reference["version"] == origin["version"] == 1 and ref_index["version"] is None, "publisher provides version")
    check(reference["purpose"] == origin["role"] == "reference_tree_for_mapping", "reference not a new inference")
    check(reference["paths"] == PAIRS[83], "reference topology candidate")
    comparison = cases["DINO_TOPOLOGY_HYPOTHESES_V5"]
    zenodo = sources["DINO_SUPPORT_NATIVE"]["observed"]
    reg = sources["DINO_SUPPORT_DOI"]["observed"]
    check(comparison["doi"] == zenodo["doi"] == reg["doi"] != reg["concept_doi"], "version concept distinction")
    check(comparison["version"] == zenodo["version"] == "v5" and reg["version"] is None, "actual repository revision")
    check(comparison["paths"] == PAIRS[83] and comparison["purpose"] == "organismal_relationship_comparison", "scientific alternatives")
    nomenclature = cases["ICZN_ARTICLE72_NOMENCLATURE"]
    check(nomenclature["version"] == sources["ICZN_TYPE"]["observed"]["section"] == "Article 72" and
          nomenclature["doi"] is None and nomenclature["paths"] == [], "standard reference alone")
    return len(sources), len(used)


def replay(fixtures):
    roles = {
        "specimen_diagnosis": "row82_candidate",
        "reference_tree": "row83_candidate_reference_only",
        "relationship_comparison": "row83_candidate_with_uncertainty",
        "matrix_only": "input_matrix_only",
        "recognition_benchmark": "separate_method_evaluation",
        "nomenclatural_standard": "separate_standard",
        "multiple_core_roles": "hold_or_split_at_deliverable",
    }
    outcomes = {}
    for row in fixtures:
        result = roles[row["role"]] if row["fixed"] else "hold_release_identity"
        check(result == row["expected"], row["id"])
        outcomes[row["id"]] = result
    check(len(outcomes) == len(fixtures), "unique replay fixtures")
    return outcomes


def run():
    review = read("review.json")
    patch = read(review["patch"])
    evidence = read("source_receipts.json")
    check(review["baseline"] == patch["baseline"] == evidence["baseline"], "one fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "gate and patch state")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "classification guard")
    check(review["asset_payloads_fetched"] == evidence["asset_payloads_fetched"] == 0, "public metadata only")
    fields = verify_patch(review, patch)
    receipts, used = verify_metadata(review, evidence)
    return {
        "result": "passed_morphological_identification_and_topology_role_replay",
        "baseline": review["baseline"], "mapping_rows": review["mapping_rows"],
        "candidate_fields_replayed": fields, "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["metadata_cases"]),
        "row_level_determinations_or_topologies_independently_verified": 0,
        "synthetic_fixtures": replay(review["synthetic_fixtures"]),
        "source_receipts": receipts, "used_source_receipts": used,
        "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": "open",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
