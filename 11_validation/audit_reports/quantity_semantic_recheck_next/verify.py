#!/usr/bin/env python3
"""Compare fixed M1 native validation with the optional quantity CLI on local fixtures."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLI = Path("01_research/phase_07a/m1/validate.py")
M1 = CLI.parent
ORIGINAL = M1.parent / "phase07a_v0.1.0"
COLLECTIONS = ("dataset", "scientific_entity", "relationship", "access_policy", "provenance", "evidence")
BASE_FILES = [M1 / name for name in ("validate.py", "build_schema.py", "run_bindings.py", "dataset.schema.json",
                                     "formal_classification_registry.schema.json")]
BASE_FILES += [ORIGINAL / f"{record}.schema.json" for record in COLLECTIONS]
BASE_FILES += [ORIGINAL / "validate.py", ORIGINAL / "metadata_standards_registry.json",
               Path("04_standards/m1/formal_classification_registry.json"),
               Path("02_taxonomy/phase_03/review/definitions.json"), Path("02_taxonomy/m1/candidate_nodes.json")]
QUANTITY_KINDS = {"fixture-length": "length", "fixture-ambient-temperature": "temperature_absolute"}
REPORTED_CASE_CODES = {
    "metres_mistaken_for_byte_count": "quantity_kind_mismatch",
    "file_count_mistaken_for_record_count": "quantity_kind_mismatch",
    "source_literal_units_retained_but_unresolved": "unit_unknown",
    "fractional_exact_bytes_in_manifest": "exact_cardinality",
    "right_unit_label_with_wrong_factor": "conversion_arithmetic",
    "different_dimensions_even_when_value_matches": "conversion_dimension_mismatch",
    "decimal_vs_binary_prefix": "conversion_arithmetic",
    "absolute_temperature_treated_as_delta": "conversion_arithmetic",
    "confidence_interval_missing_level": "interval_confidence_level",
    "confidence_interval_wrong_dimension": "interval_kind_mismatch",
    "interval_units_without_namespace_evidence": "interval_unit_namespace",
}


def literal_json(value):
    """Encode fixture numbers without the float coercion of a standard JSON round-trip."""
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("The fixtures require finite decimals")
        return str(value)
    if isinstance(value, list):
        return "[" + ",".join(literal_json(item) for item in value) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{literal_json(key)}:{literal_json(item)}" for key, item in value.items()) + "}"
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def leaves(row, parts=()):
    if isinstance(row, dict):
        for key, value in row.items():
            yield from leaves(value, (*parts, key))
    elif isinstance(row, list):
        for index, value in enumerate(row):
            yield from leaves(value, (*parts, index))
    else:
        yield parts, row


def evidence(seq, path, value):
    return {"id": f"fixture-proof-{seq}", "schema_version": "0.1.0",
            "target": {"record_type": "dataset", "record_id": "fixture-ecology-observation", "pointer": path},
            "state": "verified", "basis": "source_statement", "reviewed_at": "2030-01-03T08:05:00+08:00",
            "reviewer": "synthetic test reviewer", "raw": value, "normalized": value,
            "sources": [{"url": "https://example.invalid/synthetic-quantity", "source_kind": "repository_metadata",
                         "version": "fixture-r1", "retrieved_at": "2030-01-03T00:00:00Z", "excerpt": "Synthetic offline fixture only.",
                         "locator": {"kind": "json_pointer", "value": path}}]}


def build_fixture(case, profile):
    record = {"id": "fixture-ecology-observation", "schema_version": "0.2.0-m1", "title": "Synthetic environmental measurements",
              "asset_kind": "dataset", "identifiers": [{"scheme": "repository_key", "value": "synthetic-1", "scope": "record",
                                                          "authority": "Synthetic observatory"}],
              "source": {"name": "Synthetic observatory", "record_url": "https://example.invalid/synthetic-quantity"}}
    quantity_path = add_fixture_measurement(record, case) if not case.get("metadata_only") else None
    context = {"quantities": {}, "evidence": {}}
    dimension = case.get("dimension_override", QUANTITY_KINDS.get(case.get("metric")))
    if quantity_path and not case.get("no_quantity_hints") and (dimension or "interval_system" in case):
        item = {}
        if dimension:
            item["dimension"] = dimension
        if "interval_system" in case:
            item["interval_unit_system"] = case["interval_system"]
        context["quantities"]["/records/dataset/0" + quantity_path] = item
    records = {kind: [] for kind in COLLECTIONS}
    records["dataset"] = [record]
    raw = case.get("raw")
    for seq, (path_parts, value) in enumerate(leaves(record), 1):
        path = "".join(f"/{part}" for part in path_parts)
        is_target_value = quantity_path and path == f"{quantity_path}/value"
        needs_specific_evidence = is_target_value and (raw or "unlabelled_evidence_value" in case)
        if not needs_specific_evidence and (profile != "release" or path in {"/id", "/schema_version"}):
            continue
        proof = evidence(seq, path, value)
        if is_target_value and raw:
            proof.update(raw=raw["value"], raw_unit=raw["unit"], normalized_unit=case["unit"],
                         normalization="Synthetic fixture declaration of exact conversion.")
            if "system" in raw:
                context["evidence"][proof["id"]] = {"raw_unit_system": raw["system"], "conversion": "exact"}
        if is_target_value and "unlabelled_evidence_value" in case:
            proof.update(raw=case["unlabelled_evidence_value"], normalized=case["unlabelled_evidence_value"])
        records["evidence"].append(proof)
    return {"profile": profile, "records": records}, context


def add_fixture_measurement(record, case):
    unit = {"value": case["value"], "unit": case["unit"], "unit_system": case["system"]}
    row = {"metric": case["metric"], "scope": "synthetic documented scope", "method": "representative fixture only"}
    if case["metric"] in {"records", "bytes", "files"}:
        group, quantity_key = "scale", "quantity"
        row["method"] = "manifest_count"
    else:
        group, quantity_key = "quality", "value"
    if "as_of" in case:
        row["as_of"] = case["as_of"]
    if "interval" in case:
        row["interval"] = case["interval"]
    if case.get("interval_only"):
        record[group] = [row]
        return f"/{group}/0/interval"
    record[group] = [{**row, quantity_key: unit}]
    return f"/{group}/0/{quantity_key}"


def freeze_native_tree(directory, baseline, files=BASE_FILES):
    archive = subprocess.run(["git", "archive", baseline, *map(str, files)], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=BytesIO(archive)) as tar:
        tar.extractall(path=directory, filter="data")


def call(directory, args):
    proc = subprocess.run([sys.executable, "-B", str(directory / CLI), *map(str, args)], cwd=directory,
                          capture_output=True, text=True, timeout=15, check=False)
    try:
        output = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return proc.returncode, {"errors": [], "runner_error": (proc.stderr.strip() or proc.stdout.strip())}
    return proc.returncode, output


def error_codes(output):
    return sorted({entry["code"] for entry in output.get("errors", [])})


def observed_status(exit_code, output):
    if "runner_error" in output:
        return "entry_point_error"
    audit = output.get("quantity_audit", {})
    if exit_code and audit.get("status") == "not_checked" and output.get("errors"):
        return "native_reject"
    if not exit_code and audit.get("status") == "bounded_check_passed":
        return "matched"
    if not exit_code and audit.get("status") == "not_applicable":
        return "not_applicable"
    if exit_code and audit.get("status") in {"blocked", "pending"}:
        return audit["status"]
    return f"unexpected:{audit.get('status')}:{exit_code}"


def run_case(job, baseline_dir, fixtures_dir, candidate_dir):
    case, profile = job
    bundle, context = build_fixture(case, profile)
    label = f'{case["id"]}-{profile}'
    fixture = fixtures_dir / f"{label}.json"
    context_path = fixtures_dir / f"{label}-context.json"
    fixture.write_text(literal_json(bundle) + "\n", encoding="utf-8")
    context_path.write_text(literal_json(context) + "\n", encoding="utf-8")
    before_exit, before = call(baseline_dir, [fixture])
    expected_native = case.get("native", [])
    baseline_valid = (before_exit == int(bool(expected_native)) and error_codes(before) == expected_native
                      and before.get("passed") == (not expected_native))
    result = {"case": case["id"], "profile": profile, "original_difference": case.get("difference"),
              "fixture_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
              "context_sha256": hashlib.sha256(context_path.read_bytes()).hexdigest(),
              "baseline_native_exit_code": before_exit, "baseline_native_codes": error_codes(before),
              "baseline_native_as_expected": baseline_valid}
    if candidate_dir is None:
        result["passed"] = baseline_valid
        return result
    default_exit, default = call(candidate_dir, [fixture])
    audit_exit, audited = call(candidate_dir, [fixture, "--quantity-context", context_path])
    quantity_audit = audited.get("quantity_audit", {})
    fields = quantity_audit.get("findings", [])
    codes = sorted({item["code"] for item in fields if isinstance(item, dict) and "code" in item})
    expected = case["expected"]
    observed = observed_status(audit_exit, audited)
    known_code = REPORTED_CASE_CODES.get(case["id"])
    expected_code = known_code or case.get("expected_code")
    matches = observed == expected or expected == "pending_or_blocked" and observed in {"pending", "blocked"}
    default_unchanged = (before_exit, before) == (default_exit, default)
    checked_quantities = quantity_audit.get("checked_quantities")
    checked_intervals = quantity_audit.get("checked_intervals")
    recorded_extent = not case.get("interval_only") or (checked_quantities, checked_intervals) == (0, 1)
    result.update(default_unchanged=default_unchanged, expected_semantic=expected, observed_semantic=observed,
                  optional_exit_code=audit_exit, quantity_finding_codes=codes,
                  quantity_findings=[{key: item[key] for key in ("severity", "code", "location") if key in item}
                                     for item in fields if isinstance(item, dict)],
                  original_gap_diagnosed=(known_code in codes if known_code else None),
                  additional_expected_code=case.get("expected_code"),
                  reported_formal_adoption=quantity_audit.get("formal_adoption"),
                  checked_quantities=checked_quantities, checked_intervals=checked_intervals,
                  passed=bool(baseline_valid and default_unchanged and matches and recorded_extent and (not expected_code or expected_code in codes)
                              and quantity_audit.get("formal_adoption") is False))
    if "runner_error" in audited:
        result["failure_detail"] = audited["runner_error"].replace(str(fixtures_dir), "<fixture-dir>")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--baseline-only", action="store_true", help="Run just the frozen native comparator")
    selection.add_argument("--candidate-ref", help="Replay the optional audit as it existed at this Git revision")
    args = parser.parse_args()
    configuration = json.loads((HERE / "cases.json").read_text(encoding="utf-8"), parse_float=Decimal)
    cases = configuration["cases"]
    jobs = [(case, profile) for case in cases for profile in ("internal", "release")]
    assert {case["id"] for case in cases if case.get("difference")} == set(REPORTED_CASE_CODES)
    candidate_paths = (CLI, M1 / "quantity_semantics.py")
    with TemporaryDirectory(prefix="ai4s-quantity-qa-") as relative:
        base, fixtures = Path(relative) / "baseline", Path(relative) / "fixtures"
        base.mkdir()
        fixtures.mkdir()
        freeze_native_tree(base, configuration["baseline"])
        inputs = {str(path): hashlib.sha256((base / path).read_bytes()).hexdigest() for path in BASE_FILES}
        candidate = None if args.baseline_only else ROOT
        if args.candidate_ref:
            candidate = Path(relative) / "candidate"
            candidate.mkdir()
            freeze_native_tree(candidate, args.candidate_ref, (*BASE_FILES, candidate_paths[1]))
        candidate_hashes = {str(path): hashlib.sha256((candidate / path).read_bytes()).hexdigest()
                            for path in candidate_paths} if candidate else {}
        with ThreadPoolExecutor(max_workers=6) as executor:
            results = list(executor.map(lambda job: run_case(job, base, fixtures, candidate), jobs))
        if any(hashlib.sha256((candidate / path).read_bytes()).hexdigest() != digest
               for path, digest in candidate_hashes.items()):
            raise RuntimeError("Candidate code changed during independent replay")
    total = len(results)
    passed = sum(item["passed"] for item in results)
    result = {"baseline": configuration["baseline"], "scope": configuration["scope"], "baseline_native_inputs_sha256": inputs,
              "candidate_inputs_sha256": candidate_hashes,
              "baseline_only": args.baseline_only, "scenarios": len(cases), "profiles": ["internal", "release"], "assertions": total,
              "passed": passed, "historical_unit_cases": len(REPORTED_CASE_CODES), "real_asset_payloads_read": 0,
              "historical_cases_with_expected_diagnostic": sum(item.get("original_gap_diagnosed") is True for item in results),
              "issues_real_authorization": False, "formal_unit_profile_approved": False, "g2": "open", "cases": results}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
