"""Replay abstracts, exact publication identities and synthetic literature evidence boundaries."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
METRIC = ["task_defined", "unit_defined", "query_distribution_known", "locked_comparator", "author_score_anchor"]
RULES = {
    "retrieval_score": (METRIC, "documented_retrieval_performance"),
    "citation_support": (["article_version_bound", "span_cited", "span_supports_claim", "scope_matches",
                          "missing_evidence_accounted"], "claim_support_ready_for_review"),
    "third_party": (["same_task_and_source", "same_metric_and_baseline", "third_party_run_record"],
                    "third_party_comparison_ready_for_review"),
    "target_domain": (METRIC + ["target_distribution_confirmed"], "target_distribution_ready_for_review"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(value, keys):
    for key in keys:
        value = value[key]
    return value


def qualify(claim, record):
    required, verdict = RULES[claim]
    for key in required:
        if record[key] is not True:
            return f"pending:{key}"
    return verdict


def normalize(value):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value)))


def replay_bytes(cache, snapshots):
    results = {}
    for identifier, spec in snapshots.items():
        raw = (cache / spec["cache"]).read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            parsed = json.loads(raw)
            conditions = [locate(parsed, path) == expected for path, expected in spec["checks"]]
        else:
            document = raw.decode()
            if spec["format"] == "html_abstract":
                abstract = re.search(r'<div[^>]*acl-abstract[^>]*>([\s\S]+?)</div>', document)
                assert abstract, identifier
                document = abstract[1]
            conditions = [marker in normalize(document) for marker in spec["markers"]]
        assert all(conditions), (identifier, conditions)
        results[identifier] = len(conditions)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.09 | 研究科研 Agent 与自动化实验室 |" in git_text(baseline, "MASTER_PLAN.md")
    prior = {key: json.loads(git_text(baseline, path)) for key, path in evidence["prior_sources"].items()}
    for identifier, (key, path, expected) in evidence["prior_checks"].items():
        assert locate(prior[key], path) == expected, identifier
    captures = evidence["captures"]
    for identifier, row in captures.items():
        assert row["status"] == 200 and row["url"].startswith("https://"), identifier
        assert row["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), identifier
    for case in evidence["cases"]:
        assert all(captures[identifier]["use"] == "research_evidence" for identifier in case["sources"])
        assert case["task"]["distribution"] and case["reported_score"]["scored_by"] == "research_authors"
        assert case["reported_score"]["score_run_manifest"] is None
        assert case["third_party_reproduction"]["verified"] is False
    scope = evidence["scope_counts"]
    assert scope["public_document_requests"] == len(captures)
    assert all(value == 0 for key, value in scope.items() if key != "public_document_requests")
    assert fixtures["scope"] == "synthetic_boolean_metadata_only"
    synthetic = {}
    for fixture in fixtures["cases"]:
        answer = qualify(fixture["claim"], fixtures["defaults"] | fixture["overrides"])
        assert answer == fixture["expected"] and fixture["id"] not in synthetic, fixture["id"]
        synthetic[fixture["id"]] = answer
    byte_results = replay_bytes(args.source_cache, captures) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "primary_cases": len(evidence["cases"]), "prior_locators_checked": len(evidence["prior_checks"]),
        "document_receipts_checked": len(captures), "primary_document_receipts": sum(
            row["use"] == "research_evidence" for row in captures.values()),
        "document_byte_replay": byte_results, "synthetic_cases_passed": len(synthetic),
        "synthetic_results": synthetic, "scope_counts": scope,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
