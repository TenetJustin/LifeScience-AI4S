"""Replay fixed project locators and synthetic measurement boundaries; no network."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

ROLE_CHECKS = {
    "source_signal": [("instrument_provenance", "instrument")],
    "corrected_signal": [("same_event", "event_link"), ("instrument_provenance", "instrument"),
                         ("transformation_defined", "transformation")],
    "measurement": [("same_event", "event_link"), ("instrument_provenance", "instrument"),
                     ("measurand_defined", "measurand"), ("units_defined", "units"),
                     ("traceability_defined", "traceability"), ("uncertainty_defined", "uncertainty")],
    "measurement_summary": [("instrument_provenance", "input_scope"), ("measurand_defined", "measurand"),
                            ("units_defined", "units"), ("aggregation_defined", "aggregation")],
    "derived_estimate": [("estimand_defined", "estimand"), ("model_provenance", "model_provenance")],
    "derived_score": [("score_semantics", "score_definition")],
    "population_aggregate": [("population_defined", "population"), ("estimand_defined", "estimand"),
                             ("weighting_defined", "weighting")],
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_text(baseline, path):
    return subprocess.check_output(["git", "show", f"{baseline}:{path}"], cwd=ROOT, encoding="utf-8")


def select(value, selector):
    for segment in selector:
        value = value[segment]
    return value


def matches(actual, expected):
    if isinstance(expected, str):
        return isinstance(actual, str) and expected in actual
    return type(actual) is type(expected) and actual == expected


def assign_role(declared, record):
    if record["release_linked"] is not True:
        return "pending:release", False
    for field, reason in ROLE_CHECKS[declared]:
        if record[field] is not True:
            return f"pending:{reason}", False
    if declared == "measurement":
        return "measurement_candidate", record["documented_experiment"] == "same_event"
    return declared, False


def replay_source_cache(receipts, cache):
    verified = {}
    for receipt in receipts:
        identifier = receipt["id"]
        raw = (cache / receipt["cache_name"]).read_bytes()
        assert len(raw) == receipt["bytes"], identifier
        assert hashlib.sha256(raw).hexdigest() == receipt["sha256"], identifier
        if "article_markers" in receipt:
            document = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw.decode())))
            status = [marker in document for marker in receipt["article_markers"]]
        else:
            document = json.loads(raw)
            status = [matches(select(document, path), expected) for path, expected in receipt["field_checks"]]
        assert all(status), identifier
        verified[identifier] = len(status)
    return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path, help="Directory holding the captured public document bytes")
    args = parser.parse_args()
    evidence = read_json(HERE / "evidence.json")
    fixtures = read_json(HERE / "fixtures.json")
    baseline = evidence["baseline"]
    documents = {}
    for key, path in evidence["artifacts"].items():
        raw = git_text(baseline, path)
        documents[key] = json.loads(raw) if path.endswith(".json") else raw
    locators = evidence["source_locators"]
    for identifier, (artifact, path, expected) in locators.items():
        assert matches(select(documents[artifact], path), expected), identifier
    design = git_text(baseline, "MASTER_PLAN.md")
    assert "| 05.03 | 分析各主题的实验测量数据需求 |" in design
    receipts = evidence["document_receipts"]
    receipt_ids = {receipt["id"] for receipt in receipts}
    for receipt in receipts:
        assert receipt["status"] == 200 and receipt["url"].startswith("https://")
        assert re.fullmatch(r"[0-9a-f]{64}", receipt["sha256"]) and receipt["bytes"] > 0
    for failure in evidence["blocked_attempts"]:
        assert failure["status"] == 403 and failure["saved_response_bytes"] == 0
        assert set(failure["recovery"]) <= receipt_ids
    for case in evidence["cases"]:
        assert case["same_actual_event_or_record_chain_verified"] is None, case["id"]
        assert set(case["evidence"]) <= receipt_ids | locators.keys(), case["id"]
    assert all(value == 0 for value in evidence["scope_counts"].values())
    assert fixtures["scope"] == "synthetic_boolean_metadata_only"
    result_rows = []
    for row in fixtures["cases"]:
        role, eligibility = assign_role(row["declared_role"], fixtures["defaults"] | row["overrides"])
        assert (role, eligibility) == (row["expected_role"], row["expected_experimental_evidence"]), row["id"]
        result_rows.append({"id": row["id"], "role": role, "experimental_evidence": eligibility})
    output = {
        "baseline": baseline,
        "task": evidence["task"],
        "recommendation": evidence["recommendation"],
        "fixed_locators_passed": len(locators),
        "real_metadata_case_count": len(evidence["cases"]),
        "receipts_recorded": len(receipts),
        "access_blockages_logged": len(evidence["blocked_attempts"]),
        "current_source_byte_checks": None,
        "synthetic_cases_passed": len(result_rows),
        "synthetic_experimental_evidence_count": sum(row["experimental_evidence"] for row in result_rows),
        "scope_counts": evidence["scope_counts"],
        "synthetic_results": result_rows,
    }
    if args.source_cache is not None:
        output["current_source_byte_checks"] = replay_source_cache(receipts, args.source_cache)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
