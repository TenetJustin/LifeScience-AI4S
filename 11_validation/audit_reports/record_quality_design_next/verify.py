"""Annotate representative tabular quality issues without editing source observations."""

from collections import defaultdict
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


def inspect_rows(rows, policy):
    by_key = defaultdict(list)
    findings = []

    def add(row, field, code):
        findings.append({"row": row, "field": field, "code": code})

    for index, row in enumerate(rows, 1):
        key = tuple(row.get(field) for field in policy["key"])
        if not all(isinstance(value, str) and value.strip() and value not in policy["null_keys"] for value in key):
            add(index, "observational_key", "key_incomplete")
        else:
            by_key[key].append((index, row))
        for field, rules in policy["fields"].items():
            value = row.get(field)
            if field not in row:
                add(index, field, "missing_field")
                continue
            if value is None or isinstance(value, str) and value in rules["null_codes"]:
                code = "null_explicit" if value is None else rules["null_codes"][value]
                add(index, field, code)
                continue
            try:
                number = Decimal(str(value))
            except InvalidOperation:
                add(index, field, "invalid_numeric")
                continue
            if not number.is_finite():
                add(index, field, "nonfinite_numeric")
            elif row.get(rules["unit_field"]) != rules["unit"]:
                add(index, field, "unit_missing_or_mismatch")
            elif "bounds" in rules:
                low, high = map(Decimal, rules["bounds"])
                if number < low or number > high:
                    add(index, field, "outside_declared_review_range")

    for observations in by_key.values():
        if len(observations) < 2:
            continue
        forms = {json.dumps(content, sort_keys=True, ensure_ascii=False) for _, content in observations}
        same = len(forms) == 1
        code = "same_row_repeated_in_key_scope" if same else "same_key_conflicting_rows"
        for index, _ in observations:
            add(index, "observational_key", code)
    return sorted(findings, key=lambda entry: (entry["row"], entry["field"], entry["code"]))


def run_checks():
    policy = {
        "key": ["plot", "visit", "replicate"],
        "null_keys": ["UNKNOWN", "NA-SURVEY"],
        "fields": {"cover": {
            "unit_field": "unit", "unit": "%",
            "null_codes": {"UNKNOWN": "unknown_value", "NA-SURVEY": "not_applicable", "": "empty_token"},
            "bounds": ["0", "100"],
        }},
    }
    row = {"plot": "T1", "visit": "v1", "replicate": "r1", "cover": "24", "unit": "%"}
    cases = [
        ("missing_field", [{k: v for k, v in row.items() if k != "cover"}], [(1, "missing_field")]),
        ("zero_is_valid", [{**row, "cover": 0}], []),
        ("explicit_null", [{**row, "cover": None}], [(1, "null_explicit")]),
        ("unknown_and_inapplicable", [{**row, "cover": "UNKNOWN"},
          {**row, "cover": "NA-SURVEY", "replicate": "r2"}], [(1, "unknown_value"), (2, "not_applicable")]),
        ("empty_token", [{**row, "cover": ""}], [(1, "empty_token")]),
        ("unknown_free_text", [{**row, "cover": "NA"}], [(1, "invalid_numeric")]),
        ("nonfinite_literal", [{**row, "cover": "Infinity"}], [(1, "nonfinite_numeric")]),
        ("missing_unit", [{**row, "unit": None}], [(1, "unit_missing_or_mismatch")]),
        ("wrong_unit_no_range_inference", [{**row, "cover": "110", "unit": "mm"}],
         [(1, "unit_missing_or_mismatch")]),
        ("range_outlier_for_review", [{**row, "cover": "110"}], [(1, "outside_declared_review_range")]),
        ("range_inclusive_endpoints", [{**row, "cover": "100"}, {**row, "cover": "0", "plot": "T2"}], []),
        ("duplicate_rows", [row, dict(row)],
         [(1, "same_row_repeated_in_key_scope"), (2, "same_row_repeated_in_key_scope")]),
        ("duplicate_key_conflict", [row, {**row, "cover": "21"}],
         [(1, "same_key_conflicting_rows"), (2, "same_key_conflicting_rows")]),
        ("same_measured_value_new_replicate", [row, {**row, "replicate": "r2"}], []),
        ("same_measured_value_new_visit", [row, {**row, "visit": "v2"}], []),
        ("missing_keys_do_not_alias", [{**row, "replicate": None}, {**row, "replicate": None}],
         [(1, "key_incomplete"), (2, "key_incomplete")]),
        ("declared_unknown_key_does_not_alias", [{**row, "replicate": "UNKNOWN"}] * 2,
         [(1, "key_incomplete"), (2, "key_incomplete")]),
    ]
    results = {}
    for name, rows, expected in cases:
        saved = deepcopy(rows)
        findings = inspect_rows(rows, policy)
        observed = [(item["row"], item["code"]) for item in findings]
        if observed != expected or rows != saved:
            raise ValueError(f"{name}: observed {observed}, expected {expected}")
        results[name] = findings
    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    if len(receipts) != 3 or not all(s["status"] == 200 and len(bytes.fromhex(s["sha256"])) == 32 for s in receipts):
        raise ValueError("source receipt count, status or digest format is invalid")
    return {"source_receipts": len(receipts), "synthetic_checks": len(cases), "results": results,
            "source_rows_edited": 0, "real_assets_read": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
