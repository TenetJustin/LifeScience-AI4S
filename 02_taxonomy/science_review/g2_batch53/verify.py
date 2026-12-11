"""Replay item-level exclusion evidence against the pinned E05 candidate branch."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


DIRECTORY = Path(__file__).resolve().parent
REPOSITORY = DIRECTORY.parents[2]
BASELINE = "fc99630987634cde8421dadf2c292d9a768bb81d"
NODES = ("E05.02", "E05.03")
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")


def load(name):
    return json.loads((DIRECTORY / name).read_text(encoding="utf-8"))


def original(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_candidate(review):
    tree = json.loads(original(review["candidate_tree_path"]))
    rows = {row["node_id"]: row for row in tree["nodes"]}
    check(tree["version"] == review["candidate_taxonomy_version"] == "m1-draft.1", "taxonomy version")
    check(tree["g2"] == review["g2"] == "open", "gate open")
    for node, expected in review["pinned_nodes"].items():
        row = rows[node]
        scope = {field: row[field] for field in SCOPE_FIELDS}
        digest = hashlib.sha256(json.dumps(scope, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        check(row["parent_id"] == expected["parent"], f"{node}: parent")
        check(row["child_ids"] == expected["children"], f"{node}: children")
        check(digest == expected["candidate_scope_sha256"], f"{node}: scope")
    check(rows["E05.02.03"]["parent_id"] == "E05.02", "independent-cell path")
    check(rows["E05.03.01"]["child_ids"] == ["E05.03.01.02"], "single-child scope remains a question")
    check("E05.03.01.01" not in rows, "retired path is absent from current candidate")
    trace = original(review["previous_open_trace"])
    check(hashlib.sha256(trace).hexdigest() == review["previous_open_trace_sha256"], "fixed preceding tracker")
    previous = json.loads(trace)
    check(previous["remainder_without_direct_role_or_exclusion_contrasts"] == list(NODES), "previous evidence level")
    check(previous["g2"] == "open" and previous["formal_node_closures"] == 0, "previous gate and count")


def verify_sources(source_record, response_directory):
    sources = {source["id"]: source for source in source_record["sources"]}
    check(len(sources) == len(source_record["sources"]) == 4, "publisher receipts")
    for source in sources.values():
        source_id = source["id"]
        check(source["http_status"] == 200 and source["media_type"] == "text/html", source_id)
        check(source["body_bytes"] > 0 and len(bytes.fromhex(source["sha256"])) == 32, source_id)
        check(source["publication_version"] is None and source["publication_date"] is None, source_id)
        check(not source["body_in_git"] and not source["loaded_referenced_media"], source_id)
        if response_directory:
            response = (response_directory / f"{source_id}.raw").read_bytes()
            check(len(response) == source["body_bytes"], source_id)
            check(hashlib.sha256(response).hexdigest() == source["sha256"], source_id)
            check(f"<title>{source['title']}</title>".encode() in response, source_id)
            check(source["locator"].encode() in response, source_id)
    return sources


def review_item(case, sources):
    source = sources[case["source"]]
    check(source["source_role"] == "specific_virtual_slide_item", "site-level evidence cannot substitute for item")
    check(source["locator"].startswith(f"{case['publisher_record_id']} "), "published item identifier")
    check(case["deliverable"] == "teaching_virtual_slide", "published deliverable indeed teaching exhibit")
    check(case["separately_identified_scientific_cell_results"] is False, "no demonstrably independent cell result")
    check(case["independent_evaluation"] is case["positive_engineering_scope_verified"] is False,
          "no evaluation or engineering inference")
    check(case["classification"] == "exclude_both_e05_nodes_for_this_item", "bounded exclusion")


def classify(case):
    if not case["identified_item"]:
        return "hold_item_identity"
    scope = case["published_scope"]
    if scope == "natural_tissue_nested_cell":
        if case["separate_scientific_record_verified"]:
            return "review_linked_natural_results_separately"
        return "retain_natural_tissue_no_separate_cell_result"
    return {
        "natural_cell_teaching_slide": "retain_natural_cell_slide_no_separate_cell_result",
        "unknown": "hold_scientific_role",
        "access_terms": "source_receipt_only",
    }[scope]


def run(response_directory):
    review = load("review.json")
    source_record = load("source_receipts.json")
    check(review["baseline"] == source_record["baseline"] == BASELINE, "fixed baseline")
    verify_candidate(review)
    sources = verify_sources(source_record, response_directory)
    cell, tissue = review["items"]
    check([cell["publisher_record_id"], tissue["publisher_record_id"]] == ["MH 033", "MH 054"], "distinct records")
    check(cell["scope"] == "direct_visible_natural_cell_morphology" and
          tissue["scope"] == "direct_visible_natural_tissue_and_nested_cell_labels", "distinct observation scope")
    check(not cell["whole_tissue_structure_is_primary"] and tissue["whole_tissue_structure_is_primary"], "primary unit")
    for case in review["items"]:
        review_item(case, sources)
    assessments = review["candidate_boundary_assessment"]
    check([assessment["node"] for assessment in assessments] == list(NODES), "exact node subset")
    for assessment in assessments:
        check(assessment["direct_item_level_exclusion_verified"] and not assessment["direct_positive_scope_verified"],
              "exclusion cannot imply inclusion")
        check(assessment["remaining_gap"], "remaining gaps")
    fixtures = {}
    for case in review["synthetic_fixtures"]:
        decision = classify(case)
        check(case["case"] not in fixtures and decision == case["expected"], case["case"])
        fixtures[case["case"]] = decision
    check(not any(review["workflow"].values()) and source_record["scientific_payloads_fetched"] == 0,
          "no edit, load, conversion, or closure")
    return {
        "result": "passed_scoped_item_level_exclusion_and_parent_boundary_replay",
        "baseline": BASELINE,
        "source_pages_verified": len(sources),
        "distinct_publisher_items": [case["publisher_record_id"] for case in review["items"]],
        "nodes_with_direct_item_exclusions_only": list(NODES),
        "parent_child_substantive_scope_still_open": ["E05.03.01", "E05.03.01.02"],
        "synthetic_fixtures": fixtures,
        "direct_positive_target_releases": 0,
        "scientific_payloads_fetched": 0,
        "formal_node_closures": 0,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optionally verify original HTML byte hashes and anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
