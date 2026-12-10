"""Replay fixed source receipts and synthetic design/validation record requirements."""

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

DESIGN = [("protocol_id", "protocol"), ("contrast_defined", "comparison_conditions")]
SELECTION = DESIGN + [
    ("candidate_set_versioned", "candidate_set"),
    ("criterion_frozen", "frozen_criterion"),
    ("tuning_scope_identified", "tuning_scope"),
]
AUTHOR = [
    ("result_source_identified", "published_result_source"),
    ("metric_and_denominator", "metric_and_denominator"),
]
BENCHMARK = AUTHOR + [
    ("model_release_bound", "model_release"),
    ("test_frozen_before_selection", "pre_selection_test_lock"),
    ("disjoint_groups_verified", "disjoint_groups"),
]
REFERENCE = [
    ("reference_provenance", "reference_provenance"),
    ("assessment_scope_matched", "assessment_scope"),
    ("reference_access_verified", "reference_access"),
    ("disjoint_groups_verified", "disjoint_groups"),
    ("selection_independence_verified", "sample_selection"),
    ("reference_value_independent", "label_independence"),
]
CLAIM_RULES = {
    "design": (DESIGN, "design_documented"),
    "selection": (SELECTION, "comparison_for_candidate_selection"),
    "optimization": (SELECTION + [
        ("trial_ledger_complete", "trial_ledger"),
        ("outcomes_and_failures_reported", "trial_denominator"),
    ], "optimization_trace_documented"),
    "author_summary": (AUTHOR, "author_result_reported"),
    "benchmark": (BENCHMARK, "documented_locked_benchmark"),
    "external_ref": (REFERENCE, "external_reference_ready_for_review"),
    "target_validation": (BENCHMARK + REFERENCE + [
        ("actual_target_outcome", "real_target_outcome"),
        ("independent_replay", "independent_replay"),
    ], "evidence_ready_for_separate_scientific_review"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(value, path):
    for key in path:
        value = value[key]
    return value


def qualify(claim, values):
    requirements, stage = CLAIM_RULES[claim]
    for field, reason in requirements:
        if values[field] is not True:
            return f"pending:{reason}"
    return stage


def main():
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 05.08 | 分析各主题的设计、优化及实验验证数据需求 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, path)) for key, path in evidence["artifacts"].items()}
    for identifier, (artifact, path, status, url, checksum) in evidence["source_receipts"].items():
        row = locate(artifacts[artifact], path)
        assert row.get("id", identifier) == identifier
        assert row[status] == 200 and row[url].startswith("https://"), identifier
        assert re.fullmatch(r"[0-9a-f]{64}", row[checksum]), identifier
    for identifier, (artifact, path, expected) in evidence["selectors"].items():
        actual = locate(artifacts[artifact], path)
        assert type(actual) is type(expected) and actual == expected, identifier
    for case in evidence["cases"]:
        assert set(case["sources"]) <= evidence["source_receipts"].keys()
        assert set(case["selectors"]) <= evidence["selectors"].keys()
        assert case["exclusion_or_blocker"]
    assert all(value == 0 for value in evidence["counts"].values())
    assert fixtures["scope"] == "synthetic_boolean_metadata_only"
    results = {}
    for fixture in fixtures["cases"]:
        values = fixtures["defaults"] | fixture["overrides"]
        result = qualify(fixture["claim"], values)
        assert result == fixture["expected"], fixture["id"]
        assert fixture["id"] not in results
        results[fixture["id"]] = result
    print(json.dumps({
        "baseline": baseline,
        "task": evidence["task"],
        "recommendation": evidence["recommendation"],
        "real_metadata_cases": len(evidence["cases"]),
        "fixed_source_receipts_passed": len(evidence["source_receipts"]),
        "fixed_selectors_passed": len(evidence["selectors"]),
        "synthetic_cases_passed": len(results),
        "synthetic_results": results,
        "scope_counts": evidence["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
