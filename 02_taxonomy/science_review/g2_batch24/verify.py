"""Verify the row 90 evidence distinctions without accessing dataset payloads."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.03.02", "E02.02.01.02"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"], cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, patch):
    baseline = review["baseline"]
    text = at_commit(baseline, "science_review/mapping_proposals.jsonl")
    rows = {row["row"]: row for row in map(json.loads, text.splitlines())}
    source = rows[90]
    check(source == review["baseline_mapping"] and [source["a"], source["e"]] == PAIR, "mapping snapshot")
    edit, = patch["changes"]
    check((edit["registry"], edit["row"], edit["field"]) ==
          ("mapping_proposals", 90, "scope_condition"), "one scope field")
    check(edit["before"] == source["scope_condition"] != edit["after"], "preconditions")
    preview = deepcopy(source)
    preview["scope_condition"] = edit["after"]
    check({key for key in preview if preview[key] != source[key]} == {"scope_condition"}, "scope only")
    check(preview["proposed_relation"] == "conditional_same_scope" and preview["status"] == "under_scientific_review", "candidate relationship")
    check(preview["usable_for_automatic_conversion"] is preview["exact_match_authorized"] is False, "not automatic")
    check(all(row in rows and row != 90 for row in patch["neighboring_rows_unchanged"]), "neighbor rows")
    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    for key in PAIR:
        old = patch["baseline_leaf_values"][key]
        check(old == {field: nodes[key][field] for field in old}, key)
    past = patch["past_batch_context"]
    previous = json.loads(at_commit(baseline, f"science_review/g2_batch{past['batch']}/review.json"))
    item = next(row for row in previous["metadata_cases"] if row["id"] == past["case"])
    check(item["role"] == past["role"] and item["paths"] == [rows[89]["a"], rows[89]["e"]], "past population reference")
    return source


def verify_sources(review, evidence):
    by_id = {entry["id"]: entry for entry in evidence["sources"]}
    check(len(by_id) == len(evidence["sources"]), "unique sources")
    cases = {row["id"]: row for row in review["published_cases"]}
    check(len(cases) == len(review["published_cases"]), "unique cases")
    check(set.union(*(set(row["source_ids"]) for row in cases.values())) == by_id.keys(), "all receipt claims referenced")
    for source in by_id.values():
        check(source["used_for_adjudication"] is True, source["id"])
        check(source["http_status"] == 200 and source["bytes"] > 0, source["id"])
        check(re.fullmatch("[a-f0-9]{64}", source["sha256"]) is not None, source["id"])
        check(source["locator"] and source["observed"]["scope"], source["id"])

    bio = cases["BIOTIME_PINNED_ASSEMBLAGE"]
    bio_spec = by_id["BIOTIME_V2_SPECIFIC"]["observed"]
    bio_repo = by_id["BIOTIME_V2_ZENODO"]["observed"]
    bio_concept = by_id["BIOTIME_V2_CONCEPT"]["observed"]
    check(bio["doi"] == bio_spec["doi"] == bio_repo["doi"] != bio_concept["doi"], "BioTIME pinned DOI")
    check(bio["concept_doi"] == bio_spec["concept_doi"] == bio_concept["doi"], "concept DOI")
    check(bio["doi"] in bio_concept["versions"] and bio["paper_doi"] != bio["doi"], "version relationship")
    check(bio["paper_doi"] == by_id["BIOTIME_MATCHED_ARTICLE_QUERY"]["observed"]["doi"], "article match")
    check(bio["versions"]["product"] == bio_repo["product_version"] == "2.0", "product version")
    check(bio["versions"]["repository"] == bio_repo["repository_revision"] == "v4", "repository revision")
    check(bio_spec["structured_version"] is None and bio["issued"] == bio_spec["issued"] == bio_repo["issued"], "precise dating")

    dopi = cases["DOPI_HISTORICAL_V1"]
    dopi_repo = by_id["DOPI_V1_ZENODO"]["observed"]
    dopi_spec = by_id["DOPI_V1_SPECIFIC"]["observed"]
    check(dopi["doi"] == dopi_repo["doi"] == dopi_spec["doi"] != dopi_spec["concept_doi"], "DoPI deposit DOI")
    check(dopi["versions"]["published"] == dopi_repo["version"] == dopi_spec["version"] == "1.0", "DoPI release")
    check(dopi["issued"] == dopi_repo["issued"] == dopi_spec["issued"] != dopi_spec["legacy_available_label"], "deposit vs historical availability")
    check(dopi["paper_doi"] == by_id["DOPI_MATCHED_ARTICLE"]["observed"]["doi"] != dopi["doi"], "DoPI paper is separate")
    check(set(dopi_spec["evidence_types"]) == {"direct_visit_observation", "inference_from_pollen_analysis"}, "multiple types")
    pollens = cases["FLOWER_VISITOR_AND_POLLEN_LOAD_V4"]
    archive = by_id["POLLEN_DRYAD_V4"]["observed"]
    check(pollens["doi"] == archive["doi"] and pollens["versions"]["published"] == archive["version"] == "4", "Dryad deposit revision")
    check(pollens["paper_doi"] == archive["article_doi"] != pollens["doi"], "independent article")
    check(len(by_id["POLLEN_DRYAD_REPO"]["observed"]["anchors"]) == 2, "two instruments of evidence")
    rejected = evidence["rejected_candidate"]
    check(rejected["http_status"] == 200 and rejected["used_for_adjudication"] is False, "rejected candidate receipt")
    check(rejected["observed_doi"] != dopi["paper_doi"] and
          rejected["observed_title"] != by_id["DOPI_MATCHED_ARTICLE"]["observed"]["title"], "different article")
    check(re.fullmatch("[a-f0-9]{64}", rejected["sha256"]) is not None, "rejected response hash")
    for case in cases.values():
        check(case["paths"] == PAIR, case["id"])
        check(case["direct_interactions_verified"] is case["pollination_effect_verified"] is False, "no row-level inference")
    return len(by_id)


def replay_fixtures(fixtures):
    roles = {
        "community_structure": "community_structure_only",
        "cooccurrence": "cooccurrence_without_interaction_claim",
        "species_population": "population_scope_separate",
    }
    evidence = {
        "direct_visit": "direct_visit_edge_only",
        "proxy": "indirect_edge_evidence",
        "model": "modeled_edge",
        None: "hold_edge_provenance",
    }
    results = {}
    for row in fixtures:
        if not row["fixed_release"]:
            state = "hold_release_identity"
        elif row["deliverable"] == "interaction":
            state = evidence[row["edge_basis"]]
        else:
            state = roles[row["deliverable"]]
        check(state == row["expected"], row["id"])
        results[row["id"]] = state
    check(len(results) == len(fixtures), "unique synthetic fixtures")
    return results


def run():
    review = read("review.json")
    proposal = read(review["patch"])
    sources = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == sources["baseline"], "fixed baseline")
    check(review["g2"] == "open" and proposal["status"] == "proposed_not_applied", "open candidate only")
    check(review["asset_payloads_fetched"] == sources["asset_payloads_fetched"] == 0, "metadata only")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate guard")
    mapping = verify_patch(review, proposal)
    used = verify_sources(review, sources)
    return {
        "result": "passed_community_interaction_role_and_version_replay",
        "baseline": review["baseline"], "mapping": 90, "relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(proposal["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["published_cases"]),
        "records_or_edges_independently_verified": 0,
        "synthetic_fixtures": replay_fixtures(review["synthetic_fixtures"]),
        "source_receipts": used, "rejected_candidate_receipts": 1, "asset_payloads_fetched": 0, "formal_acceptance": False,
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
