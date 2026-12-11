"""Replay fixed cloud-mask sources and synthetic model, metric, and rights boundaries."""

import argparse
import hashlib
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODEL = ["stable_paper_and_task", "variant_level_matches"]
METRIC = ["same_metric", "same_label_definition", "same_scoring_denominator", "separate_reference_provenance"]
RULES = {
    "nominal_variant": (MODEL, "published_nominal_variant"),
    "exact_variant": (MODEL + ["checkpoint_bound"], "same_checkpoint_candidate"),
    "comparable_score": (METRIC, "score_ready_for_comparison"),
    "run_replay": (MODEL + ["checkpoint_bound"] + METRIC + ["run_manifest_available"], "run_ready_for_review"),
    "rights": (["article_rights_scope_known", "dataset_rights_scope_known", "planned_use_within_terms",
                "upstream_components_allowed"], "candidate_for_scoped_rights_review"),
}


def git_text(base, path):
    return subprocess.check_output(["git", "show", f"{base}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def select(value, path):
    for key in path:
        value = value[key]
    return value


def classify(claim, inputs):
    conditions, result = RULES[claim]
    for field in conditions:
        if inputs[field] is not True:
            return f"pending:{field}"
    return result


def author_names(data):
    names = set()
    for author in data["message"]["author"]:
        name = author.get("given", "") + " " + author["family"]
        canonical = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().casefold()
        names.add(re.sub(r"[^a-z0-9]", "", canonical))
    return names


def replay_sources(cache, specs):
    counts = {}
    author_sets = {}
    for identifier, row in specs.items():
        raw = (cache / row["cache"]).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == (row["bytes"], row["sha256"]), identifier
        if row["format"] == "json":
            document = json.loads(raw)
            checks = [select(document, path) == expected for path, expected in row["fields"]]
            if "message" in document:
                author_sets[identifier] = author_names(document)
        else:
            text = raw.decode()
            normal = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()
            checks = [needle in normal or needle in text for needle in row["markers"]]
        assert all(checks), (identifier, checks)
        counts[identifier] = len(checks)
    assert not author_sets["KAPPA-DOI"] & author_sets["CLOUDSEN-DOI"]
    return counts, {name: len(authors) for name, authors in author_sets.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in git_text(baseline, "MASTER_PLAN.md")
    sources = evidence["snapshots"]
    for identifier, spec in sources.items():
        assert spec["status"] == 200 and spec["url"].startswith("https://"), identifier
        assert spec["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), identifier
    failed = evidence["unavailable_route"]
    assert failed["status"] == 404 and failed["saved_bytes"] == 0 and failed["client_exit_code"] == 22
    assert failed["standalone_fixed_model_card_verified"] is False and set(failed["alternative"]) <= sources.keys()
    case = evidence["case"]
    assert case["primary_report"]["nominal_variant"] == case["external_comparison"]["nominal_variant"]
    assert case["same_checkpoint_as_primary_verified"] is None and case["project_reran_benchmark"] is False
    assert case["licensed_model_use_verified"] is False
    assert case["external_comparison"]["test_ips_authors_declared"] == 975
    counts = evidence["scope_counts"]
    assert counts["public_documents_acquired"] == len(sources) and counts["failed_public_routes"] == 1
    assert all(count == 0 for key, count in counts.items() if key not in {"public_documents_acquired", "failed_public_routes"})
    assert fixtures["scope"] == "synthetic_metadata_only"
    fixture_checks = {}
    for fixture in fixtures["cases"]:
        status = classify(fixture["claim"], fixtures["defaults"] | fixture["overrides"])
        assert status == fixture["expected"] and fixture["id"] not in fixture_checks, fixture["id"]
        fixture_checks[fixture["id"]] = status
    source_checks, author_counts = replay_sources(args.source_cache, sources) if args.source_cache else (None, None)
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "case_count": 1, "public_receipts": len(sources), "blocked_producer_page": failed["status"],
        "public_source_byte_checks": source_checks, "paper_author_counts": author_counts,
        "paper_author_overlap": None if author_counts is None else 0, "synthetic_cases_passed": len(fixture_checks),
        "synthetic_results": fixture_checks, "scope_counts": counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
