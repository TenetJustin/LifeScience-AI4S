"""Verify the 225 text corpus candidate against its fixed Git baseline."""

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


def at_commit(commit, filename):
    return subprocess.check_output(
        ["git", "show", f"{commit}:{TAXONOMY}/{filename}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_condition(review, patch, baseline_mapping):
    check(review["baseline_mapping"] == baseline_mapping, "baseline row")
    change, = patch["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 225, "scope_condition"), "patch scope")
    check(change["before"] == baseline_mapping["scope_condition"] != change["after"], "patch preconditions")
    revised = deepcopy(baseline_mapping)
    revised[change["field"]] = change["after"]
    check({key for key in revised if revised[key] != baseline_mapping[key]} == {"scope_condition"}, "one field")
    check(revised["base_relation"] == "equivalent" and revised["proposed_relation"] == "overlap_candidate", "relation history")
    check(revised["status"] == "under_scientific_review", "science still under review")
    check(revised["usable_for_automatic_conversion"] is revised["exact_match_authorized"] is False, "mapping guard")


def verify_neighbors(review, patch):
    original = review["baseline_mapping"]
    for neighbor in patch["neighbor_proposals"]:
        check(neighbor["same_field"] is False, neighbor["batch"])
        path = (BATCH / neighbor["batch"]).resolve().relative_to(BATCH.parents[1])
        older = json.loads(at_commit(review["baseline"], path.as_posix()))
        for planned in older["changes"]:
            check(planned.get("row") != original["row"], "already proposed row")
            check(planned.get("id") not in {original["a"], original["e"]}, "already proposed node")


def verify_sources(source_data, review):
    sources = {entry["id"]: entry for entry in source_data["sources"]}
    check(len(sources) == len(source_data["sources"]), "unique receipts")
    used = {key for key, entry in sources.items() if entry["used_for_adjudication"]}
    cases = {case["id"]: case for case in review["cases"]}
    check(len(cases) == len(review["cases"]), "unique cases")
    referenced = set().union(*(case["sources"] for case in cases.values()))
    check(used == referenced, "all used sources traced")
    for entry in sources.values():
        check(entry["http_status"] == 200 and entry["bytes"] > 0, entry["id"])
        check(re.fullmatch("[0-9a-f]{64}", entry["sha256"]) is not None, entry["id"])
        check(all(entry[key] for key in ("anchors", "locator", "supports")), entry["id"])

    check(cases["PMC_OA"]["version"] is None, "underlying subset release unresolved")
    check(cases["PUBMED_BASELINE"]["version"] is None, "underlying snapshot release unresolved")
    check(cases["PUBMED_BASELINE"]["role"] == "citation_abstract_snapshot_family", "index and abstract identity")
    check(sources["PUBMED_NLM"]["used_for_adjudication"] is False, "retired NLM source")
    corpus = cases["S2ORC_20200705"]
    release_anchors = sources["S2ORC_OFFICIAL_VERSION"]["anchors"]
    check(corpus["version"] != corpus["coverage_date"], "release date differs from coverage date")
    check(all(any(value in anchor for anchor in release_anchors)
              for value in (corpus["version"], corpus["coverage_date"])), "publisher dating")
    check(corpus["evidence_doi"] in sources["S2ORC_PRIMARY"]["anchors"], "article DOI")
    check(all(case["asset_doi"] is None for case in cases.values()), "no evidence DOI inherited to asset")
    benchmark = cases["BIOASQ_13B"]
    check(benchmark["role"] == "benchmark_training_component", "benchmark role")
    check(benchmark["identity"] in sources["BIOASQ_DATA"]["anchors"], "benchmark edition")
    check(benchmark["version_authority"] == "release_edition_label", "no fine-grained version inferred")
    check(all(case["disposition"] != "qualified" for case in cases.values()), "actual bounds unresolved")
    return len(sources), len(used)


def replay_fixtures(review, nodes):
    outputs = {}
    for fixture in review["synthetic_fixtures"]:
        result = {}
        for scheme, roots in fixture["roots"].items():
            check(all(nodes[root]["parent_id"] == f"{scheme}-ROOT" for root in roots), fixture["id"])
            result[scheme] = (
                len(set(roots)) >= 2
                and fixture["identified_release"]
                and fixture["corpus_role"]
                and fixture["scientific_shared_scope"]
                and not fixture["division_restorable"]
            )
        check(result == fixture["expected"], fixture["id"])
        outputs[fixture["id"]] = result
    check(len(outputs) == len(review["synthetic_fixtures"]), "unique fixtures")
    return outputs


def run():
    review = read("review.json")
    patch = read(review["patch"])
    source_data = read("source_receipts.json")
    commit = review["baseline"]
    check(commit == patch["baseline"] == source_data["baseline"], "common baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "gate and candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate flags")
    check(review["asset_payloads_fetched"] == source_data["asset_payloads_fetched"] == 0, "metadata only")
    rows = at_commit(commit, "science_review/mapping_proposals.jsonl").splitlines()
    mapping = next(row for row in map(json.loads, rows) if row["row"] == 225)
    verify_condition(review, patch, mapping)
    verify_neighbors(review, patch)
    tree = json.loads(at_commit(commit, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "upstream gate")
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    sources, used = verify_sources(source_data, review)
    return {
        "result": "passed_candidate_scope_evidence_and_boundary_replay",
        "baseline": commit,
        "row": mapping["row"],
        "candidate_relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]),
        "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["cases"]),
        "empirically_qualified_mapping_cases": 0,
        "synthetic_fixtures": replay_fixtures(review, nodes),
        "source_receipts": sources,
        "used_source_receipts": used,
        "asset_payloads_fetched": 0,
        "formal_acceptance": False,
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
