"""Offline replay of published LoveDA spatial split, benchmark identity and use terms."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAPER = ["paper_identity_matches", "published_area_split"]
ACTUAL = PAPER + ["actual_release_bound", "fold_members_observed", "overlap_and_neighbours_checked"]
TRANSFER = ACTUAL + ["target_domain_separate", "baseline_label_access_matched", "no_evaluation_label_training"]
RULES = {
    "paper_split": (PAPER, "published_spatial_split"),
    "actual_spatial_split": (ACTUAL, "candidate_for_spatial_independence_review"),
    "target_transfer": (TRANSFER, "candidate_for_transfer_review"),
    "metric_replay": (ACTUAL + ["test_labels_available", "score_scope_and_metric_match"], "candidate_for_metric_replay"),
    "permission": (["effective_source_rights_agree", "upstream_image_terms_verified", "specific_use_authorized"],
                   "candidate_for_rights_review"),
}


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def locate(value, path):
    for segment in path:
        value = value[segment]
    return value


def normalize(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def classify(claim, values):
    required, outcome = RULES[claim]
    for field in required:
        if values[field] is not True:
            return f"pending:{field}"
    return outcome


def replay_cache(cache, receipts, expected_manifest):
    results = {}
    for identifier, spec in receipts.items():
        path = cache / spec["cache"]
        raw = path.read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            body = json.loads(raw)
            checks = [locate(body, field) == expected for field, expected in spec["fields"]]
            if identifier == "DATASET-RECORD":
                description = normalize(body["metadata"]["description"])
                checks += [marker in description for marker in spec["description_markers"]]
                manifest = {item["key"]: item["size"] for item in body["files"] if item["key"].endswith(".zip")}
                checks += [manifest == expected_manifest]
        elif spec["format"] == "pdf":
            pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], encoding="utf-8").split("\f")
            checks = [marker in normalize(pages[page - 1]) for page, marker in spec["page_markers"]]
        else:
            body = raw.decode()
            checks = [marker in body or marker in normalize(body) for marker in spec["markers"]]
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
    assert "| 04.15 | 识别传统科学数据体系对 AI 需求的覆盖缺口 |" in git_text(baseline, "MASTER_PLAN.md")
    receipts = evidence["core_receipts"]
    for identifier, spec in receipts.items():
        assert spec["status"] == 200 and spec["url"].startswith("https://"), identifier
        assert spec["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), identifier
    case = evidence["case"]
    assert case["dataset"]["explicit_version_label"] is None
    assert not case["paper"]["paper_doi_is_dataset_doi"] and not case["dataset"]["test_label_bytes_verified"]
    assert case["score_record"]["numbers_match_neurips_pdf_and_arxiv_v6"] and not case["score_record"]["project_recomputed"]
    assert case["rights"]["adjudication"] == "conflicting_source_statements_use_on_hold"
    assert not case["rights"]["component_permission_granted"]
    counts = evidence["scope_counts"]
    assert counts["core_public_receipts"] == len(receipts)
    assert counts["auxiliary_public_requests"] == len(evidence["selection_log"])
    assert all(value == 0 for name, value in counts.items() if name not in {"core_public_receipts", "auxiliary_public_requests"})
    assert fixtures["scope"] == "synthetic_metadata_only"
    tests = {}
    for row in fixtures["cases"]:
        result = classify(row["claim"], fixtures["defaults"] | row["overrides"])
        assert result == row["expected"] and row["id"] not in tests, row["id"]
        tests[row["id"]] = result
    bytes_checked = replay_cache(args.source_cache, receipts, case["dataset"]["archive_manifest"]) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "research_cases": 1, "primary_receipts_checked": len(receipts), "source_byte_checks": bytes_checked,
        "synthetic_tests_passed": len(tests), "synthetic_results": tests, "scope_counts": counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
