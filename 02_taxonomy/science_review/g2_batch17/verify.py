"""Replay the proposed condition and verify recorded evidence and boundary cases."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
TAXONOMY = "02_taxonomy"


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def baseline_text(baseline, relative_path):
    return subprocess.check_output(
        ["git", "show", f"{baseline}:{TAXONOMY}/{relative_path}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_sources(receipts, cases):
    sources = {source["id"]: source for source in receipts}
    check(len(sources) == len(receipts), "unique source receipts")
    for source in receipts:
        check(source["http_status"] == 200 and source["bytes"] > 0, source["id"])
        check(re.fullmatch("[a-f0-9]{64}", source["sha256"]), source["id"])
        check(source["locator"] and source["observed_at"] and source["observed"]["supports"], source["id"])
    by_case = {case["id"]: case for case in cases}
    check(len(by_case) == len(cases), "unique cases")
    check(set().union(*(case["sources"] for case in cases)) == sources.keys(), "evidence coverage")
    for case in cases:
        check(case["a"] == case["e"] and case["a"] != "qualified", case["id"])
    biodiversity = by_case["OPENBIODIV_FACTS"]
    check(biodiversity["asset_doi"] is biodiversity["asset_version"] is None, biodiversity["id"])
    check(biodiversity["evidence_doi"] == sources["OPENBIODIV_PRIMARY"]["observed"]["doi"], biodiversity["id"])
    collection = sources["OPENBIODIV_ONTOLOGY_DATACITE"]["observed"]
    check(collection["resource_type"] == "Collection" and collection["version"] is None, "ontology role")
    check(by_case["OPENBIODIV_ONTOLOGY"]["asset_doi"] == collection["doi"], "ontology DOI")
    record = sources["OPENBIODIV_FAIRSHARING_DATACITE"]["observed"]
    check(record["resource_type"] == "Dataset" and record["title"].startswith("FAIRsharing record for:"), "catalogue role")
    check(by_case["OPENBIODIV_CATALOGUE"]["asset_doi"] == record["doi"], "catalogue DOI")
    seed = sources["KWG_SEED_FIGSHARE_META"]["observed"]
    seed_index = sources["KWG_SEED_DATACITE"]["observed"]
    seed_case = by_case["KWG_SEED"]
    check(seed_case["asset_doi"] == seed["doi"] == seed_index["doi"], "seed DOI")
    check(seed_case["asset_version"] == seed["version"] == 1 and seed_index["version"] is None, "seed version")
    check(seed_case["identity"] == seed["title"] and "Seed Graph Repository" in seed["title"], "seed identity")
    check(seed_case["evidence_doi"] != seed_case["asset_doi"], "design paper has separate identity")
    index = by_case["OPENALEX_INDEX"]
    check(index["asset_version"] is index["asset_doi"] is None and index["asset_role"] == "scholarly_index_documentation", index["id"])
    return len(sources)


def verify_patch(review, patch, mapping):
    check(review["baseline_mapping"] == mapping, "original row snapshot")
    change, = patch["changes"]
    check(change["registry"] == "mapping_proposals" and change["row"] == 224, "proposal destination")
    check(change["field"] == "scope_condition" and change["before"] == mapping["scope_condition"], "proposal precondition")
    staged = deepcopy(mapping)
    staged[change["field"]] = change["after"]
    check({key for key in staged if staged[key] != mapping[key]} == {"scope_condition"}, "one change only")
    check(staged["base_relation"] == "equivalent" and staged["proposed_relation"] == "overlap_candidate", "historical and proposed relation")
    check(staged["status"] == "under_scientific_review", "scientific status")
    check(staged["usable_for_automatic_conversion"] is staged["exact_match_authorized"] is False, "conversion prohibition")


def verify_overlap(patch, review, baseline):
    previous = json.loads(baseline_text(baseline, "science_review/g2_batch12/proposed_edits.json"))
    overlap = patch["overlap"]
    pair = {review["baseline_mapping"]["a"], review["baseline_mapping"]["e"]}
    check(set(overlap["ids"]) == pair and overlap["shared_subject_only"] is True, "shared subject")
    for edit in previous["changes"]:
        if edit["id"] in pair:
            check(edit["registry"] == "m1_candidate_nodes" and edit["field"] == overlap["fields"], "previous node proposal")


def replay_cases(fixtures, nodes):
    output = {}
    for fixture in fixtures:
        result = {}
        for scheme, roots in fixture["roots"].items():
            check(all(nodes[root]["parent_id"] == f"{scheme}-ROOT" for root in roots), fixture["id"])
            result[scheme] = (
                len(set(roots)) >= 2
                and fixture["fixed_release"]
                and fixture["scientific_relation"]
                and fixture["loss_after_split"]
                and not fixture["restorable"]
            )
        check(result == fixture["expected"], fixture["id"])
        output[fixture["id"]] = result
    check(len(output) == len(fixtures), "unique fixtures")
    return output


def run():
    review = read("review.json")
    patch = read(review["patch"])
    source_meta = read("source_receipts.json")
    baseline = review["baseline"]
    check(baseline == patch["baseline"] == source_meta["baseline"], "baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate state")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate limits")
    check(review["asset_payloads_fetched"] == source_meta["asset_payloads_fetched"] == 0, "metadata only")
    rows = baseline_text(baseline, "science_review/mapping_proposals.jsonl").splitlines()
    mapping = next(row for row in map(json.loads, rows) if row["row"] == 224)
    verify_patch(review, patch, mapping)
    verify_overlap(patch, review, baseline)
    tree = json.loads(baseline_text(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "upstream G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    verified_sources = verify_sources(source_meta["sources"], review["cases"])
    return {
        "result": "passed_candidate_condition_evidence_record_and_fixture_replay",
        "baseline": baseline,
        "row": mapping["row"],
        "candidate_relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]),
        "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["cases"]),
        "empirically_qualified_mapping_cases": 0,
        "synthetic_fixtures": replay_cases(review["synthetic_fixtures"], nodes),
        "source_receipts": verified_sources,
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
