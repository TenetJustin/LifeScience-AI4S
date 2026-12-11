"""Offline locator replay, fixed-schema tests, and synthetic claim scope checks."""

import copy
import json
import re
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AGGREGATE = ["unit_documented", "numerator_scope", "denominator_scope", "standard_population"]
BENCHMARK = ["benchmark_identity", "published_split"]
RUN = BENCHMARK + ["actual_run_id", "exact_model_release", "exact_component_bound", "observed_role"]
CLAIMS = {
    "aggregate": (AGGREGATE, "eligible_for_aggregate_review"),
    "individual_outcome": (AGGREGATE + ["actual_individual_outcome"], "eligible_for_individual_review"),
    "non_detection": (["event_covered", "target_in_scope", "source_detection_explicit"], "event_scoped_evidence"),
    "catalogue_release": (["version_label_declared"], "source_assertion_only"),
    "exact_component": (["version_label_declared", "same_release_bound", "payload_digest_checked"], "component_ready_for_review"),
    "benchmark_design": (BENCHMARK, "published_design_only"),
    "run_claim": (RUN, "run_ready_for_review"),
    "performance_evidence": (
        RUN + ["target_labels_accessible", "training_disjoint_verified", "measured_success_by_scope"],
        "eligible_for_performance_review",
    ),
}


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def locate(document, path):
    for part in path:
        document = document[part]
    return document


def matches(actual, expected):
    if isinstance(expected, str):
        return isinstance(actual, str) and expected in actual
    return type(actual) is type(expected) and actual == expected


def qualify(claim, record):
    fields, outcome = CLAIMS[claim]
    for field in fields:
        if record[field] is not True:
            return f"pending:{field}"
    return outcome


def schema_checks(dataset_schema, run_schema):
    dataset = {
        "id": "fixture-data", "schema_version": "0.2.0-m1", "title": "Synthetic dataset",
        "asset_kind": "dataset",
        "identifiers": [{"scheme": "repository_key", "value": "synthetic", "scope": "record", "authority": "fixture"}],
        "source": {"name": "Synthetic", "record_url": "https://example.org/resource"},
        "research_context": {"observation_unit": "aggregated group"},
    }
    use = {"purpose": "evaluation", "role": "benchmark", "qualification": "documented_asserted", "context": "synthetic"}
    binding = {
        "binding_schema_version": "0.1.0-draft",
        "run": {
            "activity_id": "fixture-activity", "run_id": "fixture-run", "stage": "evaluation",
            "occurred_at": "2026-01-01T00:00:00+00:00", "principal_scope": "fixture-team",
            "environment_region": "fixture-region",
            "model": {"model_id": "fixture-model", "model_release_id": "v1", "participation": "evaluated_model"},
        },
        "inputs": [{
            "binding_id": "fixture-input", "role": "reference",
            "asset": {"asset_id": "fixture-data", "release_id": "v1", "component_id": "fixture-component",
                      "split_id": "fixture-test", "release_reference": "https://example.org/release", "sha256": "0" * 64},
        }],
    }
    dataset_validator = Draft202012Validator(dataset_schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    binding_validator = Draft202012Validator(run_schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    missing_hash = copy.deepcopy(binding)
    del missing_hash["inputs"][0]["asset"]["sha256"]
    checks = {
        "core_accepts_unit_without_professional_denominator": dataset_validator.is_valid(dataset),
        "core_rejects_unmodeled_statistical_denominator": not dataset_validator.is_valid(
            dataset | {"research_context": dataset["research_context"] | {"population_denominator": 20}}
        ),
        "core_can_store_release_label": dataset_validator.is_valid(dataset | {"version": {"label": "1.6"}}),
        "core_use_statement_accepted_without_actual_run": dataset_validator.is_valid(dataset | {"ai_uses": [use]}),
        "core_rejects_unmodeled_id_inside_use": not dataset_validator.is_valid(
            dataset | {"ai_uses": [use | {"run_id": "fixture-run"}]}
        ),
        "candidate_companion_accepts_structured_run": binding_validator.is_valid(binding),
        "candidate_companion_requires_component_digest": not binding_validator.is_valid(missing_hash),
    }
    assert all(checks.values()), checks
    return checks


def main():
    evidence = read_json("evidence.json")
    fixtures = read_json("fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.15 | 识别传统科学数据体系对 AI 需求的覆盖缺口 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, path)) for key, path in evidence["artifacts"].items()}
    for identifier, (key, path, status, url, digest) in evidence["source_receipts"].items():
        row = locate(artifacts[key], path)
        assert row.get("id", identifier) == identifier
        assert row[status] == 200 and row[url].startswith("https://"), identifier
        assert re.fullmatch(r"[0-9a-f]{64}", row[digest]), identifier
    for identifier, (key, path, expected) in evidence["selectors"].items():
        assert matches(locate(artifacts[key], path), expected), identifier
    observed_blockages = {}
    for identifier, (key, path, expected, handling) in evidence["inherited_blockages"].items():
        found = locate(artifacts[key], path)
        assert found == expected and handling, identifier
        observed_blockages[identifier] = found
    for case in evidence["cases"]:
        assert set(case["receipts"]) <= evidence["source_receipts"].keys()
        assert set(case["selectors"]) <= evidence["selectors"].keys()
        assert case["gap_kinds"]
    assert all(value == 0 for value in evidence["counts"].values())
    assert fixtures["scope"] == "synthetic_boolean_metadata_only"
    claims = {}
    for fixture in fixtures["cases"]:
        status = qualify(fixture["claim"], fixtures["defaults"] | fixture["overrides"])
        assert status == fixture["expected"], fixture["id"]
        assert fixture["id"] not in claims
        claims[fixture["id"]] = status
    shapes = schema_checks(artifacts["dataset"], artifacts["run"])
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "metadata_cases": len(evidence["cases"]), "fixed_source_receipts": len(evidence["source_receipts"]),
        "fixed_locators": len(evidence["selectors"]), "inherited_blockages": observed_blockages,
        "actual_fixed_schema_assertions_passed": len(shapes), "actual_fixed_schema_results": shapes,
        "synthetic_claim_shape_cases_passed": len(claims), "synthetic_claim_shape_results": claims,
        "scope_counts": evidence["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
