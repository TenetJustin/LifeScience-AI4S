"""Replay fixed reference evidence and synthetic comparison eligibility without network."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE = ["reference_own_artifact", "used_corrected_version", "same_question_endpoint"]
COMPARE = REFERENCE + ["known_independence", "subgroup_methods_match", "model_release_bound", "actual_comparison_available"]
RULES = {
    "internal_fit": (["calibration_role_documented", "fit_model_bound"], "calibration_evidence_only"),
    "reference_source": (REFERENCE, "reference_candidate"),
    "comparison": (COMPARE, "ready_for_independent_comparison_review"),
    "generalization": (COMPARE + ["new_population_confirmed", "new_domain_observations"], "ready_for_target_scope_review"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def locate(value, path):
    for selector in path:
        value = value[selector]
    return value


def assign(claim, record):
    requirements, status = RULES[claim]
    for field in requirements:
        if record[field] is not True:
            return f"pending:{field}"
    return status


def replay_bytes(cache, sources):
    results = {}
    for identifier, spec in sources.items():
        raw = (cache / spec["cache_name"]).read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            body = json.loads(raw)
            tests = [locate(body, path) == expected for path, expected in spec["fields"]]
        else:
            body = raw.decode()
            tests = [anchor in body for anchor in spec["raw_markers"]]
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))
            tests += [anchor in text for anchor in spec["text_markers"]]
        assert all(tests), (identifier, tests)
        results[identifier] = len(tests)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.06 | 研究虚拟细胞、虚拟器官及生命系统建模 |" in git_text(baseline, "MASTER_PLAN.md")
    prior = {k: json.loads(git_text(baseline, p)) for k, p in evidence["prior_artifacts"].items()}
    for identifier, (name, selector, expected) in evidence["prior_selectors"].items():
        assert locate(prior[name], selector) == expected, identifier
    sources = evidence["new_public_snapshots"]
    for identifier, record in sources.items():
        assert record["status"] == 200 and record["url"].startswith("https://"), identifier
        assert record["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", record["sha256"]), identifier
    for case in evidence["cases"]:
        assert set(case["sources"]) <= sources.keys(), case["id"]
        assert case["potential_clinical_use_verified"] is False
    assert evidence["cases"][0]["reported_group_counts"] == {"simulation_groups": 28, "physical_reference_labs": 3}
    dates = evidence["cases"][1]
    assert all(dates["publisher_online_dates"][kind][:7] != dates["crossref_published_months"][kind]
               for kind in ("article", "correction"))
    scope = evidence["scope_counts"]
    assert scope["public_document_requests"] == len(sources)
    assert all(value == 0 for name, value in scope.items() if name != "public_document_requests")
    assert fixtures["scope"] == "synthetic_metadata_only"
    results = {}
    for case in fixtures["cases"]:
        outcome = assign(case["claim"], fixtures["defaults"] | case["overrides"])
        assert outcome == case["expected"] and case["id"] not in results, case["id"]
        results[case["id"]] = outcome
    byte_checks = replay_bytes(args.source_cache, sources) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "comparisons": len(evidence["cases"]), "prior_fixed_locators": len(evidence["prior_selectors"]),
        "new_public_document_receipts": len(sources), "new_source_byte_checks": byte_checks,
        "retained_date_source_differences": dates["crossref_published_months"],
        "synthetic_cases_passed": len(results), "synthetic_results": results, "scope_counts": scope,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
