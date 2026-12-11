"""Replay published-evidence locators and synthetic natural-response requirements offline."""

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASIC = [
    ("comparable_unit", "unit_comparability"),
    ("observed_endpoint", "observed_endpoint"),
]
EVENT = [("natural_event_source", "natural_event_source")]
RESPONSE = EVENT + BASIC + [
    ("outcome_event_alignment", "event_outcome_link"),
    ("post_event_window", "post_event_window"),
]
REFERENCE = RESPONSE + [
    ("explicit_reference", "reference_definition"),
    ("reference_comparability", "reference_comparability"),
    ("direction_and_uncertainty", "direction_and_uncertainty"),
]
REQUIREMENTS = {
    "observed_change": BASIC + [("ordered_pair", "observation_pair")],
    "environment_association": BASIC + [
        ("observed_covariate", "covariate_provenance"),
        ("covariate_outcome_alignment", "covariate_alignment"),
        ("descriptive_analysis", "association_analysis"),
    ],
    "natural_event": EVENT,
    "post_event_response": RESPONSE,
    "reference_comparison": REFERENCE,
    "causal_design": REFERENCE + [
        ("causal_method", "causal_method"),
        ("causal_assumptions", "causal_assumptions"),
        ("confounding_assessed", "confounding"),
    ],
}
OUTCOME = {
    "observed_change": "observational_change_candidate",
    "environment_association": "descriptive_association_candidate",
    "natural_event": "documented_natural_event_context",
    "post_event_response": "observed_post_event_response_candidate",
    "reference_comparison": "explicit_reference_comparison_candidate",
    "causal_design": "causal_design_ready_for_separate_review",
}


def read_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(document, path):
    for key in path:
        document = document[key]
    return document


def classify(claim, row):
    requirements = [("fixed_version", "fixed_version"), ("observed_time_axis", "observation_time")]
    for field, reason in requirements + REQUIREMENTS[claim]:
        if row[field] is not True:
            return f"pending:{reason}"
    if claim == "post_event_response" and row["ordered_pair"] is not True:
        return "post_event_status_only"
    if claim in {"observed_change", "post_event_response"}:
        change = row["change_status"]
        if change == "measured_no_detectable_difference":
            if row["sensitivity_bound"] is not True:
                return "pending:sensitivity_bound"
            if claim == "post_event_response":
                return "bounded_no_detectable_post_event_change_candidate"
            return "bounded_no_detectable_change_candidate"
        if change != "measured_difference" or row["effect_estimate"] is not True:
            return "pending:outcome_change_status"
    return OUTCOME[claim]


def main():
    evidence = read_json("evidence.json")
    fixtures = read_json("fixtures.json")
    baseline = evidence["baseline"]
    assert "| 05.04 | 分析各主题的功能、扰动与响应数据需求 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, path)) for key, path in evidence["artifacts"].items()}
    for identifier, (artifact, path, status_key) in evidence["receipts"].items():
        row = locate(artifacts[artifact], path)
        assert row.get("id", identifier) == identifier
        assert row[status_key] == 200, identifier
        assert row.get("requested_url", row.get("url", "")).startswith("https://"), identifier
        assert re.fullmatch(r"[0-9a-f]{64}", row.get("sha256", row.get("metadata_sha256", ""))), identifier
    for identifier, (artifact, path, expected) in evidence["selectors"].items():
        actual = locate(artifacts[artifact], path)
        assert type(actual) is type(expected) and actual == expected, identifier
    for artifact, path, expected, recovery in evidence["inherited_blockages"]:
        assert locate(artifacts[artifact], path) == expected and recovery
    for case in evidence["cases"]:
        assert set(case["receipts"]) <= evidence["receipts"].keys()
        assert set(case["selectors"]) <= evidence["selectors"].keys()
        assert case["raw_outcome_chain_verified"] is False
        assert case["impact_or_causality_verified"] is False
    assert all(value == 0 for value in evidence["counts"].values())
    assert fixtures["scope"] == "synthetic_boolean_metadata_only"
    results = {}
    for fixture in fixtures["cases"]:
        row = fixtures["defaults"] | fixture["overrides"]
        result = classify(fixture["requested_claim"], row)
        assert result == fixture["expected"], fixture["id"]
        assert fixture["id"] not in results
        results[fixture["id"]] = result
    print(json.dumps({
        "baseline": baseline,
        "task": evidence["task"],
        "recommendation": evidence["recommendation"],
        "real_metadata_cases": len(evidence["cases"]),
        "inherited_source_receipts_passed": len(evidence["receipts"]),
        "inherited_source_selectors_passed": len(evidence["selectors"]),
        "inherited_blockages_replayed": len(evidence["inherited_blockages"]),
        "synthetic_cases_passed": len(results),
        "synthetic_results": results,
        "scope_counts": evidence["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
