"""Replay published passive receiving-water cases through the pinned candidate policy."""

import argparse
import ast
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "6860dccbf508e705a2187e552bc996d23d164296"
CANDIDATES = ("A08.04.02", "E04.05.01.02")


def read(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def original(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def require(condition, context):
    if not condition:
        raise ValueError(context)


def verify_sources(receipts, response_dir):
    sources = {item["id"]: item for item in receipts["source_records"]}
    require(len(sources) == len(receipts["source_records"]) == 2, "two deposited abstracts")
    for source_id, source in sources.items():
        require(source["role"] == "publisher_deposited_abstract" and source["http_status"] == 200, source_id)
        require(source["source_response_bytes"] > 0 and len(bytes.fromhex(source["source_sha256"])) == 32, source_id)
        require(source["exact_dataset_version"] is None and not source["source_response_committed"], source_id)
        if response_dir:
            content = (response_dir / f"{source_id}.raw").read_bytes()
            require(len(content) == source["source_response_bytes"], source_id)
            require(hashlib.sha256(content).hexdigest() == source["source_sha256"], source_id)
            metadata = json.loads(content)["message"]
            summary = " ".join(re.sub(r"<[^>]*>", " ", unescape(metadata["abstract"])).lower().split())
            require(all(anchor in summary for anchor in source["safe_locators"]), source_id)
            require(metadata["DOI"] == source["doi"] and metadata["type"] == source["publication_type"], source_id)
            require(metadata["publisher"] == source["publisher"] and
                    metadata["published-online"]["date-parts"][0] == source["date_online_registered"] and
                    metadata["published-print"]["date-parts"][0] == source["date_print_registered"], source_id)
    marine = sources["MF_CROSSREF"]
    dairy = sources["DAIRY_OLDER_CROSSREF"]
    require(marine["date_online_registered"] == [2021, 9, 30], "CSIRO online date")
    require(dairy["date_print_registered"] == [2006, 3] and dairy["date_online_registered"] == [2010, 3, 30],
            "different print and online dates for 2006 article")
    require([record["status"] for record in receipts["observed_publisher_access"]] == ["HTTP 403", "HTTP 403", "HTTP 404"],
            "original landing limitations")
    return sources


def verify_overlay(review):
    for path, digest in review["pinned_files"].items():
        require(hashlib.sha256(original(path)).hexdigest() == digest, path)
    active = json.loads(original(review["candidate_tree"]))
    parents = {node["node_id"]: node["parent_id"] for node in active["nodes"]}
    for key, parent in review["pinned_parent_paths"].items():
        require(parents[key] == parent, key)
    require(active["g2"] == "open", "active tree gate")
    overlay = review["overlay_path"]
    patch = json.loads(original(overlay + "candidate_patch.json"))
    require(patch["status"] == "preview_only" and patch["g2"] == "open", "no live patch")
    preview = json.loads(original(overlay + "verification.json"))
    require(preview["candidate_fields_applied_to_active_tree"] == 0 and
            preview["protected_mappings"] == [176, 177, 178], "protected overlay")
    require(preview["scope_only"] == "observed_receiving_surface_water_association", "bounded overlay")
    mappings = {str(row["row"]): row for row in map(json.loads, original(review["mapping_path"]).splitlines())}
    for row, fields in review["protected_mappings"].items():
        require({key: mappings[row][key] for key in fields} == fields and not fields["usable_for_automatic_conversion"],
                row)
    # Run only the recorded classifier, without importing the unrelated patch engine.
    module = ast.parse(original(overlay + "verify.py"))
    classifier, = (node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "classify")
    namespace = {"__builtins__": {}}
    exec(compile(ast.Module(body=[classifier], type_ignores=[]), "<pinned overlay classify>", "exec"), namespace)
    return namespace["classify"]


def run(response_dir):
    review = read("review.json")
    receipts = read("source_receipts.json")
    require(review["baseline"] == receipts["baseline"] == BASELINE and review["g2"] == "open", "pinned baseline")
    require(list(CANDIDATES) == review["both_track_candidates"], "exact two candidate paths")
    sources = verify_sources(receipts, response_dir)
    classify = verify_overlay(review)
    actual_results = {}
    for case in review["publication_cases"]:
        require(case["doi"] == sources[case["source"]]["doi"] and not case["accepted_dataset"], case["id"])
        require(not case["changes_formal_assignment"], case["id"])
        outcome = classify(case["overlay_inputs"])
        require(outcome == case["overlay_expected"], case["id"])
        actual_results[case["id"]] = outcome
    require(list(actual_results.values()) == ["surface_water_association_candidate", "general_water_status_or_pending"],
            "direct joint observational analysis and stated purpose only are distinct")
    fixtures = {}
    for row in review["synthetic_replay"]:
        fixture = row["fixture"]
        outcome = classify(fixture)
        require(outcome == row["expected"] and fixture["case"] not in fixtures, fixture["case"])
        fixtures[fixture["case"]] = outcome
    no_changes = ("candidate_fields_changed", "formal_mapping_changes", "scientific_payloads_fetched",
                  "formal_node_closures", "formal_acceptance")
    require(not any(review[key] for key in no_changes) and receipts["science_payloads_fetched"] == 0, "scope preserved")
    return {
        "result": "passed_published_observation_and_purpose_counterexample_on_pinned_two_track_overlay",
        "baseline": BASELINE,
        "candidate_paths": list(CANDIDATES),
        "original_abstracts": len(sources),
        "actual_overlay_results": actual_results,
        "bounded_positive_publications_at_abstract_level": 1,
        "independent_fixed_datasets_verified": 0,
        "causality_verified": False,
        "synthetic_fixtures": fixtures,
        "formal_node_closures": 0,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original deposit metadata byte hashes and anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
