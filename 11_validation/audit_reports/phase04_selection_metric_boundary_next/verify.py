"""Offline replay of published nowcasting role evidence and synthetic boundary checks."""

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
EXTERNAL = ["distinct_evaluator_authorship", "benchmark_compare_reported"]
RULES = {
    "selection_boundary": (["selection_split_documented", "selection_metric_documented", "test_split_documented",
                            "test_split_not_used_for_selecting"], "documented_selection_test_split"),
    "observation_reference": (["reference_kind_identified", "processing_lineage_bound", "training_reference_overlap_known"],
                              "reference_ready_for_review"),
    "human_preference": (["human_preference_denominator", "model_masking_reported"], "author_reported_rank_only"),
    "physical_metric": (["reference_kind_identified", "physical_metric_denominator"], "author_forecast_metric"),
    "external_comparison": (EXTERNAL, "separate_comparison_reported"),
    "same_setting_replication": (EXTERNAL + ["same_test_period_and_reference", "exact_model_build", "same_outcome_metric"],
                                 "candidate_for_setting_replication_review"),
}


def git_text(base, path):
    return subprocess.check_output(["git", "show", f"{base}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def locate(document, path):
    for key in path:
        document = document[key]
    return document


def classify(claim, fields):
    necessary, result = RULES[claim]
    for field in necessary:
        if fields[field] is not True:
            return f"pending:{field}"
    return result


def author_names(data):
    normalized = set()
    for author in data["message"]["author"]:
        full_name = f"{author.get('given', '')} {author['family']}"
        unaccented = unicodedata.normalize("NFKD", full_name).encode("ascii", "ignore").decode().casefold()
        normalized.add(re.sub(r"[^a-z0-9]", "", unaccented))
    return normalized


def replay_bytes(cache, receipts):
    checks = {}
    authors = {}
    for identifier, spec in receipts.items():
        raw = (cache / spec["cache"]).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == (spec["bytes"], spec["sha256"]), identifier
        if spec["format"] == "json":
            data = json.loads(raw)
            authors[identifier] = author_names(data)
            indicators = [locate(data, path) == expected for path, expected in spec["fields"]]
        else:
            clean = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw.decode()))).casefold()
            indicators = [marker.casefold() in clean for marker in spec["markers"]]
        assert all(indicators), (identifier, indicators)
        checks[identifier] = len(indicators)
    assert not authors["DGMR-CROSSREF"] & authors["NOWCASTNET-CROSSREF"]
    return checks, {name: len(names) for name, names in authors.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in git_text(baseline, "MASTER_PLAN.md")
    receipts = evidence["document_receipts"]
    for identifier, row in receipts.items():
        assert row["status"] == 200 and row["url"].startswith("https://"), identifier
        assert row["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), identifier
    assert evidence["compared_evaluations"][0]["evaluation"]["test_year"] == 2019
    assert evidence["compared_evaluations"][1]["evaluation"]["one_radar_dataset"]["test_year"] == 2021
    assert all(value is None for value in evidence["unresolved"].values())
    scope = evidence["scope_counts"]
    assert scope["public_document_requests"] == len(receipts)
    assert all(value == 0 for key, value in scope.items() if key != "public_document_requests")
    assert fixtures["scope"] == "synthetic_metadata_only"
    synthetic = {}
    for row in fixtures["cases"]:
        status = classify(row["claim"], fixtures["defaults"] | row["overrides"])
        assert status == row["expected"] and row["id"] not in synthetic, row["id"]
        synthetic[row["id"]] = status
    byte_checks, authors = replay_bytes(args.source_cache, receipts) if args.source_cache else (None, None)
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "nowcasting_case_count": len(evidence["compared_evaluations"]), "formal_document_receipts": len(receipts),
        "byte_and_marker_checks": byte_checks, "verified_author_counts": authors,
        "author_overlap": None if authors is None else 0, "synthetic_cases_passed": len(synthetic),
        "synthetic_results": synthetic, "scope_counts": scope,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
