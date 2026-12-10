"""Offline replay of published hydrology evaluation and synthetic independence checks."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE = ["declared_reference_role", "exact_model_configuration", "metric_and_group"]
HOLDOUT = REFERENCE + ["observation_withheld", "reference_run_overlap_known", "same_scope"]
RULES = {
    "author_reference": (REFERENCE, "documented_reference_role"),
    "heldout_observation": (HOLDOUT, "eligible_for_independent_reference_review"),
    "reported_failure": (REFERENCE + ["valid_alternative_baseline"], "specific_failure_documented"),
    "independent_replay": (HOLDOUT + ["claimed_time_bound", "third_party_run_available", "public_artifact_identity"],
                           "eligible_for_reproduction_review"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(base, path):
    return subprocess.check_output(["git", "show", f"{base}:{path}"], cwd=ROOT, encoding="utf-8")


def select(value, path):
    for key in path:
        value = value[key]
    return value


def simplify(value):
    plain = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(plain)).casefold()


def qualify(claim, record):
    fields, status = RULES[claim]
    for field in fields:
        if record[field] is not True:
            return f"pending:{field}"
    return status


def replay_sources(cache, documents):
    outcomes = {}
    json_bodies = {}
    for identifier, spec in documents.items():
        path = cache / spec["cache"]
        raw = path.read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            body = json.loads(raw)
            json_bodies[identifier] = body
            tests = [select(body, field) == expected for field, expected in spec["fields"]]
            if "abstract_markers" in spec:
                abstract = simplify(body["message"]["abstract"])
                tests.extend(marker.casefold() in abstract for marker in spec["abstract_markers"])
        elif spec["format"] == "pdf":
            text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], encoding="utf-8")
            pages = [simplify(re.sub(r"(?m)^\s*\d+\s+", "", page)) for page in text.split("\f")]
            tests = [marker.casefold() in pages[page - 1] for page, marker in spec["page_markers"]]
        else:
            text = re.sub(r"\s+", " ", html.unescape(raw.decode())).casefold()
            tests = [marker.casefold() in text for marker in spec["markers"]]
        assert all(tests), (identifier, tests)
        outcomes[identifier] = len(tests)
    sets = []
    for name in ("ROJAS-CROSSREF", "SEO-CROSSREF"):
        sets.append({row["family"].casefold() for row in json_bodies[name]["message"]["author"]})
    assert sets[0] & sets[1] == {"quintero", "krajewski"}
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in git_text(baseline, "MASTER_PLAN.md")
    captures = evidence["documents"]
    for identifier, record in captures.items():
        assert record["status"] == 200 and record["url"].startswith("https://"), identifier
        assert record["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", record["sha256"]), identifier
    blocked = evidence["blocked_study_routes"]
    for identifier, record in blocked.items():
        assert record["status"] == 403 and record["client_exit_code"] == 22 and record["bytes"] == 0, identifier
        assert set(record["recover_with"]) <= captures.keys(), identifier
    case = evidence["case"]
    assert case["primary_report"]["doi"] != case["related_report"]["doi"]
    assert case["actual_model_build_verified"] is None and case["independent_reference_raw_members_verified"] is None
    assert case["actual_original_metrics_replayed"] is False and case["formal_asset_admission"] is False
    scope = evidence["scope_counts"]
    assert scope["core_public_receipts"] == len(captures) and scope["core_blocked_publisher_routes"] == len(blocked)
    assert all(value == 0 for key, value in scope.items() if not key.startswith("core_"))
    assert fixtures["scope"] == "synthetic_metadata_only"
    synthetic = {}
    for row in fixtures["cases"]:
        result = qualify(row["claim"], fixtures["defaults"] | row["overrides"])
        assert result == row["expected"] and row["id"] not in synthetic, row["id"]
        synthetic[row["id"]] = result
    source_results = replay_sources(args.source_cache, captures) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "primary_model_case_count": 1, "fixed_peer_reviewed_papers": 2,
        "core_document_receipts": len(captures), "core_publisher_blockages": len(blocked),
        "document_byte_checks": source_results,
        "published_author_overlap_check": None if source_results is None else ["Krajewski", "Quintero"],
        "synthetic_cases_passed": len(synthetic), "synthetic_results": synthetic, "scope_counts": scope,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
