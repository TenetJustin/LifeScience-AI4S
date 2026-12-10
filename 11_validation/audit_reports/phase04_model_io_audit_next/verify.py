"""Replay fixed scientific model I/O evidence and synthetic scope boundaries offline."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
METRIC = ["same_task_definition", "scientific_denominator_defined", "within_scope"]
REFERENCE = ["measurement_distinct", "reference_provenance", "independently_confirmed"]
RULES = {
    "prediction_asset": (["generation_role_known", "fixed_model_and_input", "actual_output_asset"], "prediction_asset_candidate"),
    "training_members": (["separate_upstream_stage", "train_manifest_observed"], "training_manifest_candidate"),
    "author_metric": (METRIC, "author_reported_metric"),
    "independent_reference": (REFERENCE, "independent_reference_candidate"),
    "independent_evaluation": (
        METRIC + REFERENCE + ["fixed_model_and_input", "reproduction_recorded"],
        "separate_science_review_candidate",
    ),
    "pooled_judgment": (["pool_annotation_present", "within_scope"], "scope_bound_annotation"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(data, path):
    for key in path:
        data = data[key]
    return data


def matches(actual, expected):
    if isinstance(expected, str):
        return isinstance(actual, str) and expected in actual
    return type(actual) is type(expected) and actual == expected


def decide(claim, record):
    required, result = RULES[claim]
    for field in required:
        if record[field] is not True:
            return f"pending:{field}"
    return result


def replay_bytes(cache, specifications, fingerprints):
    results = {}
    for identifier, spec in specifications.items():
        path = cache / spec["path"]
        raw = path.read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == fingerprints[identifier], identifier
        if spec["format"] == "pdf":
            document = subprocess.check_output(["pdftotext", "-raw", str(path), "-"], encoding="utf-8")
        else:
            document = raw.decode()
            if spec["format"] == "html":
                document = html.unescape(re.sub(r"<[^>]+>", " ", document))
        document = re.sub(r"\s+", " ", document)
        results[identifier] = len(spec["markers"])
        for marker in spec["markers"]:
            assert marker in document, (identifier, marker)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    data = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = data["baseline"]
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in git_text(baseline, "MASTER_PLAN.md")
    sources = {key: json.loads(git_text(baseline, filename)) for key, filename in data["artifacts"].items()}
    fingerprints = {}
    for identifier, (key, path, url, code, digest, size) in data["source_receipts"].items():
        row = locate(sources[key], path)
        assert row[url].startswith("https://") and row[code] == 200, identifier
        assert row[size] > 0 and re.fullmatch(r"[0-9a-f]{64}", row[digest]), identifier
        fingerprints[identifier] = (row[size], row[digest])
    for identifier, (key, path, expected) in data["fixed_selectors"].items():
        assert matches(locate(sources[key], path), expected), identifier
    for case in data["cases"]:
        assert set(case["evidence"]) <= fingerprints.keys(), case["id"]
        assert set(case["selectors"]) <= data["fixed_selectors"].keys(), case["id"]
        assert case["training"]["actual_members_manifest"] is None, case["id"]
        assert case["inference_output_asset_identity"] is None, case["id"]
        assert case["evaluation"]["independent_reference_verified"] is None, case["id"]
        assert all(metric["scientific_denominator"] for metric in case["evaluation"]["metrics"])
    assert all(value == 0 for value in data["counts"].values())
    tested = {}
    assert fixtures["scope"] == "synthetic_metadata_only"
    for row in fixtures["cases"]:
        outcome = decide(row["claim"], fixtures["defaults"] | row["overrides"])
        assert outcome == row["expected"] and row["id"] not in tested, row["id"]
        tested[row["id"]] = outcome
    captures = replay_bytes(args.source_cache, data["snapshot_bytes"], fingerprints) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": data["task"], "recommendation": data["recommendation"],
        "model_or_workflow_cases": len(data["cases"]),
        "author_metric_rows": sum(len(case["evaluation"]["metrics"]) for case in data["cases"]),
        "fixed_source_receipts_verified": len(fingerprints),
        "fixed_source_locators_verified": len(data["fixed_selectors"]),
        "document_byte_replay": captures,
        "synthetic_cases_passed": len(tested), "synthetic_results": tested,
        "scope_counts": data["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
