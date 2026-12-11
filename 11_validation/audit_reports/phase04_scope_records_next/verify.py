"""Offline replay of SoilGrids source records and synthetic coverage/independence checks."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLD = ["property_unit_depth_defined", "same_profile_grouped"]
COVERAGE = ["empirical_denominator_known", "nominal_interval_known"]
RULES = {
    "reported_fold": (FOLD, "reported_fold_design"),
    "independent_validation": (FOLD + ["independent_geography_proven", "out_of_fit_scope_proven", "actual_fold_members_known"],
                               "independent_validation_review_candidate"),
    "observed_coverage": (COVERAGE, "empirical_coverage_context"),
    "author_interpretation": (COVERAGE + ["paper_directions_consistent"], "author_direction_ready_for_review"),
    "snapshot_use": (["snapshot_and_manifest_match", "rights_scope_matches", "data_component_use_proven"], "source_use_review_candidate"),
}


def git_text(base, path):
    return subprocess.check_output(["git", "show", f"{base}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def get_field(value, path):
    for key in path:
        value = value[key]
    return value


def qualify(claim, values):
    needed, status = RULES[claim]
    for field in needed:
        if values[field] is not True:
            return f"pending:{field}"
    return status


def coverage_direction(inside, denominator, nominal):
    assert 0 <= inside <= denominator and denominator > 0
    empirical = Decimal(inside) / Decimal(denominator)
    expected = Decimal(str(nominal))
    if empirical == expected:
        return "at_nominal"
    if empirical > expected:
        return "above_nominal"
    return "below_nominal"


def replay_source_bytes(cache, docs):
    results = {}
    for identifier, row in docs.items():
        raw = (cache / row["cache"]).read_bytes()
        assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], identifier
        if row["format"] == "json":
            body = json.loads(raw)
            checks = [get_field(body, path) == expected for path, expected in row["fields"]]
        else:
            original = raw.decode()
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", original))).strip().casefold()
            checks = [marker.casefold() in text or marker.casefold() in original.casefold() for marker in row["markers"]]
        assert all(checks), (identifier, checks)
        results[identifier] = len(checks)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in git_text(baseline, "MASTER_PLAN.md")
    docs = evidence["captures"]
    for identifier, spec in docs.items():
        assert spec["status"] == 200 and spec["url"].startswith("https://"), identifier
        assert spec["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), identifier
    absent = evidence["unresolved_release_lookup"]
    assert absent["status"] == 404 and absent["bytes"] == 0 and absent["client_exit_code"] == 22
    model = evidence["case"]
    assert model["training_and_evaluation"]["fold_members_manifest"] is None
    assert model["training_and_evaluation"]["independent_external_test_verified"] is None
    assert model["published_outcomes"]["unified_interpretation_of_authors"] is None
    assert model["published_outcomes"]["project_recomputed"] is False
    counts = evidence["scope_counts"]
    assert counts["public_documents_acquired"] == len(docs) and counts["failed_candidate_routes"] == 1
    assert all(n == 0 for k, n in counts.items() if k not in {"public_documents_acquired", "failed_candidate_routes"})
    assert fixtures["scope"] == "synthetic_metadata_only"
    results = {}
    for row in fixtures["cases"]:
        state = qualify(row["claim"], fixtures["defaults"] | row["overrides"])
        assert state == row["expected"] and row["id"] not in results, row["id"]
        results[row["id"]] = state
    coverage = []
    for row in fixtures["coverage_direction"]:
        direction = coverage_direction(row["inside"], row["denominator"], row["nominal"])
        assert direction == row["expected"]
        coverage.append(direction)
    snapshot_checks = replay_source_bytes(args.source_cache, docs) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "public_receipts_checked": len(docs), "byte_and_content_checks": snapshot_checks,
        "synthetic_scope_cases_passed": len(results), "synthetic_scope_results": results,
        "synthetic_coverage_checks_passed": len(coverage), "synthetic_coverage_results": coverage, "scope_counts": counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
