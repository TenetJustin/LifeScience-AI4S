"""Replay exact Aurora source documents and synthetic attribution guards offline."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CARD = ["pinned_publisher_registry", "publication_linked"]
METRIC = ["reference_kind_bound", "target_denominator_defined"]
OBSERVATION = METRIC + ["physical_observation_identified", "initial_conditions_comparable", "overlap_independence_evidenced"]
CHECKS = {
    "family_card": (CARD, "publisher_family_card"),
    "paper_checkpoint": (CARD + ["same_checkpoint_bound"], "same_model_build_ready_for_review"),
    "split": (["same_training_stage", "window_in_source"], "author_reported_data_split"),
    "reported_score": (METRIC, "author_score_ready_for_attribution"),
    "external_station": (OBSERVATION, "observation_based_validation_candidate"),
    "independent_reproduction": (OBSERVATION + ["third_party_scoring_actual"], "reproduction_ready_for_review"),
}


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def select(document, path):
    for field in path:
        document = document[field]
    return document


def whitespace(value):
    return re.sub(r"\s+", " ", value)


def result_for(claim, record):
    conditions, result = CHECKS[claim]
    for field in conditions:
        if record[field] is not True:
            return f"pending:{field}"
    return result


def replay_sources(cache, records):
    results = {}
    author_data = None
    weatherreal_meta = None
    for identifier, spec in records.items():
        file = cache / spec["cache"]
        raw = file.read_bytes()
        assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"], identifier
        if spec["format"] == "json":
            data = json.loads(raw)
            checks = [select(data, path) == expected for path, expected in spec["fields"]]
            if identifier == "AURORA-REGISTRATION":
                author_data = data["message"]["author"]
        elif spec["format"] == "pdf":
            pages = subprocess.check_output(["pdftotext", "-layout", str(file), "-"], encoding="utf-8").split("\f")
            checks = [marker in whitespace(pages[page - 1]) for page, marker in spec["page_markers"]]
        else:
            body = raw.decode()
            if identifier == "WEATHERREAL-V1":
                weatherreal_meta = re.findall(r'<meta name="citation_author" content="([^\"]+)', body)
            if spec["format"] == "html":
                body = html.unescape(re.sub(r"<[^>]+>", " ", body))
            checks = [marker in whitespace(body) for marker in spec["markers"]]
        assert all(checks), (identifier, checks)
        results[identifier] = len(checks)
    aurora_names = {f"{row['given'].split()[0].casefold()} {row['family'].casefold()}" for row in author_data}
    weatherreal_names = set()
    for name in weatherreal_meta:
        family, given = html.unescape(name).split(", ", maxsplit=1)
        weatherreal_names.add(f"{given.split()[0].casefold()} {family.casefold()}")
    assert aurora_names & weatherreal_names == {"jonathan weyn", "haiyu dong", "kit thambiratnam"}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    assert "| 04.12 | 搜集代表性模型的论文、模型卡及训练数据说明 |" in git_text(baseline, "MASTER_PLAN.md")
    documents = evidence["documents"]
    for name, spec in documents.items():
        assert spec["status"] == 200 and spec["url"].startswith("https://"), name
        assert spec["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), name
    case = evidence["research_case"]
    assert case["pretraining_validation"]["year"] == 2020
    assert case["high_resolution_fine_tuning"]["years_inclusive"] == [2016, 2022]
    assert case["high_resolution_test_split"]["year"] == 2023
    assert all(value is None for value in case["remaining"].values())
    counts = evidence["scope_counts"]
    assert counts["public_document_requests"] == len(documents)
    assert all(value == 0 for name, value in counts.items() if name != "public_document_requests")
    synthetic = {}
    assert fixtures["scope"] == "synthetic_metadata_only"
    for row in fixtures["cases"]:
        result = result_for(row["claim"], fixtures["defaults"] | row["overrides"])
        assert result == row["expected"] and row["id"] not in synthetic, row["id"]
        synthetic[row["id"]] = result
    capture_checks = replay_sources(args.source_cache, documents) if args.source_cache else None
    print(json.dumps({
        "baseline": baseline, "task": evidence["task"], "recommendation": evidence["recommendation"],
        "model_case_count": 1, "public_document_receipts": len(documents), "document_byte_checks": capture_checks,
        "author_overlap_replayed": capture_checks is not None, "synthetic_cases_passed": len(synthetic),
        "synthetic_results": synthetic, "scope_counts": counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
