"""Replay fixed model-source evidence and synthetic scope tests without network."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CARD = ["publisher_identity", "frozen_card", "variant_matches"]
TRAINING = ["publisher_identity", "training_family_disclosed"]
RESULT = ["variant_matches", "published_result_locator", "endpoint_defined", "denominator_defined"]
REQUIREMENTS = {
    "card": (CARD, "fixed_card"),
    "training_description": (TRAINING, "training_source_disclosed"),
    "exact_training_manifest": (TRAINING + ["exact_members_observed"], "exact_training_manifest_ready_for_review"),
    "author_eval": (RESULT, "author_reported_result"),
    "independent_eval": (
        RESULT + ["exact_run_release", "reference_disjoint_verified", "result_independently_reproduced"],
        "candidate_for_independent_science_review",
    ),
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


def assign(claim, values):
    requirements, outcome = REQUIREMENTS[claim]
    for field in requirements:
        if values[field] is not True:
            return f"pending:{field}"
    return outcome


def check_capture(cache, receipts):
    results = {}
    for identifier, row in receipts.items():
        raw = (cache / row["cache_name"]).read_bytes()
        assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], identifier
        if row["format"] == "json":
            body = json.loads(raw)
            checks = [locate(body, path) == expected for path, expected in row["fields"]]
        else:
            body = raw.decode()
            if row["format"] == "html":
                body = html.unescape(re.sub(r"<[^>]+>", " ", body))
            body = re.sub(r"\s+", " ", body)
            checks = [anchor in body for anchor in row["markers"]]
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
    assert "| 04.12 | 搜集代表性模型的论文、模型卡及训练数据说明 |" in git_text(baseline, "MASTER_PLAN.md")
    artifacts = {key: json.loads(git_text(baseline, path)) for key, path in evidence["artifacts"].items()}
    originals = evidence["original_receipts"]
    recent = evidence["new_public_document_receipts"]
    for identifier, (key, path, status, url, digest) in originals.items():
        receipt = locate(artifacts[key], path)
        assert receipt[status] == 200 and receipt[url].startswith("https://"), identifier
        assert re.fullmatch(r"[0-9a-f]{64}", receipt[digest]), identifier
    for identifier, (key, path, expected) in evidence["original_selectors"].items():
        assert matches(locate(artifacts[key], path), expected), identifier
    for identifier, receipt in recent.items():
        assert receipt["status"] == 200 and receipt["url"].startswith("https://"), identifier
        assert receipt["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", receipt["sha256"]), identifier
    for case in evidence["cases"]:
        assert set(case["receipts"]) <= originals.keys() | recent.keys()
        assert set(case["selectors"]) <= evidence["original_selectors"].keys()
        assert (case["card_identifier"] is None) == (case["card_status"] == "no_standalone_card_verified_in_scope")
        assert case["unknown"]
    assert all(value == 0 for value in evidence["counts"].values())
    assert fixtures["scope"] == "synthetic_metadata_only"
    results = {}
    for case in fixtures["cases"]:
        result = assign(case["claim"], fixtures["defaults"] | case["overrides"])
        assert result == case["expected"], case["id"]
        assert case["id"] not in results
        results[case["id"]] = result
    replay = check_capture(args.source_cache, recent) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "model_cases": len(evidence["cases"]),
        "fixed_public_cards": sum(case["card_identifier"] is not None for case in evidence["cases"]),
        "prior_document_receipts_checked": len(originals),
        "prior_source_locators_checked": len(evidence["original_selectors"]),
        "new_public_document_receipts": len(recent), "new_captured_byte_checks": replay,
        "synthetic_cases_passed": len(results), "synthetic_results": results,
        "scope_counts": evidence["counts"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
