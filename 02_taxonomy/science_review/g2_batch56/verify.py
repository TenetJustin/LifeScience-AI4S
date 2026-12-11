"""Replay an EPA macro-environment result against the Batch 55 candidate boundary."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef"
SCOPE = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")
TARGETS = ("A08.04.02", "E04.05.01.02")
UPSTREAM_BATCH55 = "02_taxonomy/science_review/g2_batch55/review.json"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_sources(record, response_dir):
    pages = {source["id"]: source for source in record["official_web_pages"]}
    check(len(pages) == len(record["official_web_pages"]) == 4, "four official pages for one report")
    bodies = {}
    for key, page in pages.items():
        check(page["http_status"] == 200 and len(bytes.fromhex(page["sha256"])) == 32 and page["response_bytes"] > 0,
              key)
        check(not page["response_in_repository"] and not page["scientific_payload_loaded"], key)
        if response_dir:
            body = (response_dir / f"{key}.raw").read_bytes()
            check(len(body) == page["response_bytes"] and hashlib.sha256(body).hexdigest() == page["sha256"], key)
            check(page["locator"].encode() in body, key)
            bodies[key] = body
    publication = record["same_publication"]
    check(publication["identifier"] == "EPA 841-R-22-004" and publication["observation_edition"] == "2018–19",
          "exact report identifier and survey edition")
    check(publication["publication_month"] == "2024-09" and publication["exact_release_day"] is None,
          "report revision versus survey edition")
    check(record["known_page_metadata_mismatch"]["used_for_identity"] is False, "incorrect page description ignored")
    if response_dir:
        summary = bodies["EPA_NRSA_FINDINGS"]
        primary = bodies["EPA_NRSA_PRIMARY_REPORT"]
        entry = bodies["EPA_NRSA_REPORT"]
        check(all(anchor.encode() in summary for anchor in record["qualifying_source_anchors"]),
              "2024 results protected by observable anchors")
        check(b"published in September 2024" in primary and b"Revised from December 2023." in primary,
              "publisher version statement")
        check(b"Results for the National Wetlands Condition Assessment 2016" in entry and
              b"The National Rivers and Streams Assessment 2018-2019 report presents" in entry,
              "proven metadata/body discrepancy")
    return pages


def verify_review(review):
    tree = json.loads(git(review["tree_path"]))
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    check(tree["g2"] == review["g2"] == "open", "gate remains open")
    for node_id, pinned in review["pinned_nodes"].items():
        node = nodes[node_id]
        summary = json.dumps({key: node[key] for key in SCOPE}, sort_keys=True, ensure_ascii=False).encode()
        check(node["parent_id"] == pinned["parent"] and hashlib.sha256(summary).hexdigest() == pinned["scope_sha256"],
              node_id)
    check(nodes["A08.04.02"]["parent_id"] == "A08.04", "A parent")
    check(nodes["E04.05.01.02"]["parent_id"] == "E04.05.01" and
          nodes["E04.05.01"]["parent_id"] == "E04.05", "E parents")
    check(nodes["A08.04.01"]["parent_id"] == "A08.04" and nodes["E04.05.01.01"]["parent_id"] == "E04.05.01",
          "close soil-water siblings")
    check("综合评价" in nodes["A08.04.03"]["candidate_definition"] and
          nodes["E04.05.02"]["candidate_definition"].startswith("聚焦农业生产系统优化"), "noninterchangeable A/E referrals")
    for path, digest in review["upstream"].items():
        check(hashlib.sha256(git(path)).hexdigest() == digest, path)
    batch55 = json.loads(git(UPSTREAM_BATCH55))
    proposed = {(delta["node"], delta["field"]): delta for delta in batch55["candidate_deltas"]}
    check([item["node"] for item in review["unapplied_clarifiers"]] == list(TARGETS), "exact proposed receiving nodes")
    for item in review["unapplied_clarifiers"]:
        node, field = item["node"], item["field"]
        check(item["base_before"] == nodes[node][field] == proposed[node, field]["before"], "base field unchanged")
        check(item["batch55_after"] == proposed[node, field]["candidate_after"], "existing proposal unchanged")
    current_usgs = review["prior_usgs_counterexample"]
    positive = review["previous_positive_scope_replay"]
    check([case["id"] for case in positive] == [case["id"] for case in batch55["publication_cases"]] and
          not any(case["supports_independent_animal_scope"] for case in positive), "both are proxies or mixed")
    check(json.loads(git(current_usgs["previous_receipt"]))["passed"] is True and
          current_usgs["scientific_receiver_result"] is False and current_usgs["version"] == "2.0",
          "prior independently verified resource statistic contrast")


def classify(case):
    primary = case["primary"]
    if primary == "receiver":
        if case["aim"] in ("animal_production", "agricultural_production") and case["link"] in ("joint", "association"):
            return "review_receiving_environment_scope"
        if case["aim"] == "general_environment":
            return "review_general_ecosystem"
        return "hold_receiver_attribution"
    return {
        "water_use_estimate": "resource_referral_only",
        "on_farm_water_status": "review_farm_resource_condition",
        "management_evaluation": "review_a_scope_e_optimizer_unproven",
        "animal_performance": "review_animal_performance",
    }[primary]


def run(response_dir):
    review = load("review.json")
    receipts = load("source_receipts.json")
    check(review["baseline"] == receipts["baseline"] == BASELINE, "pinned baseline")
    verify_review(review)
    pages = verify_sources(receipts, response_dir)
    case = review["original_comparator"]
    check(case["publication_identifier"] == receipts["same_publication"]["identifier"] and
          set(case["source_ids"]) == pages.keys(), "linked primary output")
    check(case["role"] == "ecosystem_condition_results_report" and not case["formal_candidate_assignment"] and
          case["receiver_targets_disposition"] == "insufficient_evidence_for_animal_production_receiver_scope",
          "ambient outcome alone cannot confer agricultural attribution")
    fixtures = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture)
        check(result == fixture["expected"] and fixture["id"] not in fixtures, fixture["id"])
        fixtures[fixture["id"]] = result
    no_change = ("candidate_fields_applied", "new_codes", "formal_node_closures", "payloads_fetched", "automatic_conversion")
    check(not any(review[key] for key in no_change) and receipts["scientific_payloads_fetched"] == 0, "no live edits")
    return {
        "result": "passed_receiving_water_competitor_and_two_track_scope_replay",
        "baseline": BASELINE,
        "new_original_report": case["publication_identifier"],
        "same_report_source_pages": len(pages),
        "new_direct_animal_environment_positive_assets": 0,
        "animal_positive_scope_remains_open": True,
        "unapplied_clarifiers": list(TARGETS),
        "resource_statistics_autorouted_to_production_optimization": False,
        "synthetic_fixtures": fixtures,
        "formal_node_closures": 0,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify byte hashes and original publisher text anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
