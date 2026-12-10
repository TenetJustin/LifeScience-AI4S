"""Offline replay for six source-bound scientific attribute-role comparisons."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ["source_locator", "author_says_input", "scientific_scope_match"]
CONTENT = ["exact_release_component", "feature_values_verified"]
RULES = {
    "documented_analysis_role": (SOURCE, "author_documented_role"),
    "training_feature_in_run": (SOURCE + ["exact_release_component", "actual_run_binding", "feature_values_verified"],
                                "eligible_for_training_trace_review"),
    "independent_label": (["independent_source_label", "independent_split", "denominator_defined", "observed_label_verified"],
                          "eligible_for_independent_reference_review"),
    "derived_artifact": (["derived_artifact_fixed"] + CONTENT, "derived_asset_ready_for_review"),
    "transformed_output_distribution": (["own_artifact_rights", "upstream_component_rights", "use_includes_transformation",
                                         "derived_distribution_terms", "copy_conditions_satisfied"], "candidate_for_rights_review"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(value, path):
    for selector in path:
        value = value[selector]
    return value


def matches(actual, expected):
    if isinstance(expected, str):
        return isinstance(actual, str) and expected in actual
    return type(actual) is type(expected) and actual == expected


def qualify(claim, fields):
    required, result = RULES[claim]
    for field in required:
        if fields[field] is not True:
            return f"pending:{field}"
    return result


def replay_captures(cache, captures):
    results = {}
    for identifier, row in captures.items():
        raw = (cache / row["cache"]).read_bytes()
        assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], identifier
        clean = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw.decode())))
        for marker in row["markers"]:
            assert marker in clean, (identifier, marker)
        results[identifier] = len(row["markers"])
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.15 | 识别传统科学数据体系对 AI 需求的覆盖缺口 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, path)) for key, path in evidence["artifacts"].items()}
    receipts = evidence["receipts"]
    for identifier, (key, path, url, status, digest) in receipts.items():
        row = locate(artifacts[key], path)
        assert row[url].startswith("https://") and row[status] == 200, identifier
        assert re.fullmatch(r"[0-9a-f]{64}", row[digest]), identifier
    for identifier, (key, path, expected) in evidence["selectors"].items():
        assert matches(locate(artifacts[key], path), expected), identifier
    blocked = {}
    for identifier, (key, path, expected, recovery) in evidence["inherited_blockages"].items():
        assert locate(artifacts[key], path) == expected and recovery, identifier
        blocked[identifier] = expected
    captures = evidence["document_captures"]
    for row in captures.values():
        assert row["status"] == 200 and row["url"].startswith("https://")
        assert row["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
    field_count = 0
    for case in evidence["cases"]:
        assert set(case["sources"]) <= receipts.keys() | captures.keys()
        assert set(case["selectors"]) <= evidence["selectors"].keys()
        assert case["supports_independent_labels"] is None
        assert case["artifact_boundary"] and case["rights_boundary"]
        for field in case["fields"]:
            catalogue_role = field["role"] in {"catalogue_or_documentation_only", "candidate_example_only"}
            assert catalogue_role == (field["evidence_status"] == "catalogue_only"), (case["id"], field["name"])
            field_count += 1
    assert evidence["scope_counts"]["new_public_document_requests"] == len(captures)
    assert all(value == 0 for name, value in evidence["scope_counts"].items() if name != "new_public_document_requests")
    assert fixtures["scope"] == "synthetic_metadata_only"
    results = {}
    for case in fixtures["cases"]:
        result = qualify(case["claim"], fixtures["defaults"] | case["overrides"])
        assert case["id"] not in results and result == case["expected"], case["id"]
        results[case["id"]] = result
    capture_replay = replay_captures(args.source_cache, captures) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "case_count": len(evidence["cases"]), "field_roles_reviewed": field_count,
        "fixed_receipts_checked": len(receipts), "fixed_selectors_checked": len(evidence["selectors"]),
        "inherited_blockages": blocked, "new_document_capture_replay": capture_replay,
        "synthetic_cases_passed": len(results), "synthetic_results": results, "scope_counts": evidence["scope_counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
