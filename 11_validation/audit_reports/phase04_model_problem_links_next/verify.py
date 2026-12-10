"""Replay public evidence mappings and synthetic use-boundary requirements offline."""

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = ["question_scope_matches", "compatible_unit", "role_supported", "variant_matches"]
CHECKS = {
    "disclosed_mapping": (SCOPE + ["author_anchor"], "question_and_role_documented"),
    "training_use": (SCOPE + ["component_exact", "actual_member_manifest"], "candidate_training_trace"),
    "independent_eval": (SCOPE + [
        "separated_training_reference", "reference_time_matches", "reference_labels_available",
        "source_supports_independence", "evaluation_metric_scope",
    ], "candidate_reference_for_review"),
    "declared_use_rights": ([
        "exact_rights_object", "distinct_component_rights", "actor_and_purpose_bound", "terms_confirmed",
        "actual_access_confirmed",
    ], "candidate_for_rights_review"),
}


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def locate(value, path):
    for key in path:
        value = value[key]
    return value


def matches(actual, expected):
    if isinstance(expected, str):
        return isinstance(actual, str) and expected in actual
    return type(actual) is type(expected) and actual == expected


def qualify(claim, values):
    required, status = CHECKS[claim]
    for field in required:
        if values[field] is not True:
            return f"pending:{field}"
    return status


def main():
    result = read_json(HERE / "links.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = result["baseline"]
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, filename)) for key, filename in result["artifacts"].items()}
    receipts = result["publisher_receipts"]
    for identifier, (key, path, url, status, digest) in receipts.items():
        row = locate(artifacts[key], path)
        assert row[url].startswith("https://") and row[status] == 200, identifier
        assert re.fullmatch(r"[0-9a-f]{64}", row[digest]), identifier
    selectors = result["selectors"]
    for identifier, (key, path, expected) in selectors.items():
        assert matches(locate(artifacts[key], path), expected), identifier
    prior_map = {row["mapping_id"]: row for row in artifacts["mapping"]["mappings"]}
    states = {}
    for case in result["research_links"]:
        assert set(case["receipts"]) <= receipts.keys()
        assert set(case["selectors"]) <= selectors.keys()
        exact_map_id = case["existing_mapping"]
        analogy_map_id = case.get("analogy_mapping")
        assert not (exact_map_id and analogy_map_id), case["id"]
        if exact_map_id:
            row = prior_map[exact_map_id]
            assert {entry["demand_id"] for entry in row["dreq_references"]} == set(case["existing_dreq_links"])
        else:
            assert not case["existing_dreq_links"], case["id"]
        if exact_map_id or analogy_map_id:
            row = prior_map[exact_map_id or analogy_map_id]
            assert set(case["existing_pilot_links"]) <= {entry["case_id"] for entry in row["pilot_references"]}
        rights = case["rights"]
        if rights["declaration"] is None:
            assert rights["scope"] is None
            assert all(rights[key] == "unknown" for key in ("training", "evaluation", "redistribution"))
        else:
            assert rights["declaration"] == "CC BY 4.0" and case["id"] == "R04"
            assert rights["evaluation"] == "reference_access_blocked"
            assert rights["training"] == rights["redistribution"] == "not_adjudicated"
        assert case["unresolved"]
        assert case["id"] not in states
        states[case["id"]] = [entry["status"] for entry in case["stage_links"]]
        assert all(stage["stage"] and stage["input_role"] and stage["output_role"] for stage in case["stage_links"])
    assert all(value is None for value in result["case_verification"].values())
    assert all(value == 0 for value in result["counts"].values())
    assert fixtures["scope"] == "synthetic_metadata_only"
    tested = {}
    for case in fixtures["cases"]:
        status = qualify(case["claim"], fixtures["defaults"] | case["overrides"])
        assert case["id"] not in tested and status == case["expected"], case["id"]
        tested[case["id"]] = status
    print(json.dumps({
        "baseline": baseline, "task": result["task"], "recommendation": result["recommendation"],
        "research_questions": len(states), "mapped_stage_links": sum(len(s) for s in states.values()),
        "fixed_public_receipts_checked": len(receipts), "fixed_selectors_checked": len(selectors),
        "synthetic_cases_passed": len(tested), "case_states": states, "synthetic_results": tested,
        "global_verified_values": result["case_verification"], "scope_counts": result["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
