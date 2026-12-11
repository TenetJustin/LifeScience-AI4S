"""Offline verification of fixed weather forecast references and synthetic scope checks."""

import argparse
import hashlib
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPLITS = ["explicit_training_window", "explicit_selection_window", "explicit_test_window"]
RULES = {
    "split_description": (SPLITS, "author_split_documented"),
    "unseen_holdout": (SPLITS + ["no_prior_use_proven"], "unseen_window_ready_for_review"),
    "same_run_reproduction": (["same_original_task", "matching_reference_kind", "same_time_window",
                               "matching_comparator", "exact_model_build", "actual_comparison_result"], "replication_candidate"),
    "third_party_reassessment": (["distinct_evaluators", "actual_comparison_result"], "independently_authored_reassessment"),
    "independent_direct_reference": (["independent_observed_endpoint", "reference_lineage_confirmed"], "direct_endpoint_candidate"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(base, path):
    return subprocess.check_output(["git", "show", f"{base}:{path}"], cwd=ROOT, encoding="utf-8")


def select(value, path):
    for key in path:
        value = value[key]
    return value


def decide(claim, values):
    required, status = RULES[claim]
    for field in required:
        if values[field] is not True:
            return f"pending:{field}"
    return status


def normalized_author_names(article):
    names = set()
    for row in article["message"]["author"]:
        full_name = row.get("given", "") + " " + row["family"]
        unaccented = unicodedata.normalize("NFKD", full_name).encode("ascii", "ignore").decode()
        names.add(re.sub("[^a-z0-9]", "", unaccented.casefold()))
    return names


def replay_cache(cache, captures, overlaps):
    results = {}
    json_bodies = {}
    for identifier, spec in captures.items():
        raw = (cache / spec["cache"]).read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            doc = json.loads(raw)
            json_bodies[identifier] = doc
            checks = [select(doc, path) == expected for path, expected in spec["fields"]]
        else:
            doc = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw.decode())))
            checks = [marker in doc for marker in spec["markers"]]
        assert all(checks), (identifier, checks)
        results[identifier] = len(checks)
    for pair, expected in overlaps.items():
        left, right = pair.split(":")
        overlap = normalized_author_names(json_bodies[left]) & normalized_author_names(json_bodies[right])
        assert sorted(overlap) == expected, pair
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in git_text(baseline, "MASTER_PLAN.md")
    prior = json.loads(git_text(baseline, evidence["prior_artifact"]))
    assert prior["task"] == "04.13" and prior["counts"]["independent_evaluations_verified"] == 0
    captures = evidence["captures"]
    for identifier, spec in captures.items():
        assert spec["status"] == 200 and spec["url"].startswith("https://"), identifier
        assert spec["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), identifier
    for identifier, failure in evidence["blocked"].items():
        assert failure["status"] == 403 and failure["client_exit_code"] == 22 and failure["saved_bytes"] == 0, identifier
        assert set(failure["recovery"]) <= captures.keys(), identifier
    for evaluation in evidence["evaluations"]:
        assert all(captures[ident]["kind"] == "research" for ident in evaluation["sources"])
        assert evaluation["replayed_by_project"] is False
    original, benchmark, independent = evidence["evaluations"]
    assert original["development_validation_year"] == 2019 and original["main_test_year"] == 2018
    assert benchmark["test_year"] in original["other_reported_test_years"]
    assert independent["periods"]["figure_3_one_year"] == ["2022-03-01", "2023-02-28"]
    scope = evidence["scope_counts"]
    assert scope["successful_public_document_requests"] == len(captures)
    assert scope["failed_public_document_requests"] == len(evidence["blocked"])
    assert all(value == 0 for key, value in scope.items() if not key.endswith("public_document_requests"))
    assert fixtures["scope"] == "synthetic_metadata_only"
    results = {}
    for fixture in fixtures["cases"]:
        answer = decide(fixture["claim"], fixtures["defaults"] | fixture["overrides"])
        assert answer == fixture["expected"] and fixture["id"] not in results, fixture["id"]
        results[fixture["id"]] = answer
    replay = replay_cache(args.source_cache, captures, evidence["publication_author_overlap"]) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "comparison_records": len(evidence["evaluations"]), "public_receipts": len(captures),
        "blocked_publisher_routes": len(evidence["blocked"]), "byte_and_marker_replay": replay,
        "normalized_author_pair_checks": len(evidence["publication_author_overlap"]) if replay is not None else None,
        "synthetic_cases_passed": len(results), "synthetic_results": results, "scope_counts": scope,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
