"""Opt-in exact quantity review for a bounded M1 candidate unit profile."""

from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
import json
import math


# The scope and working authorities are recorded with the independent 14.13 audit.
# Count labels describe project objects and do not implement a unit standard.
COUNT_KINDS = {
    name: f"count:{name}"
    for name in ("files", "records", "events", "samples", "subjects", "observations", "features", "timepoints")
}
METRIC_KINDS = {**COUNT_KINDS, "bytes": "information"}
UNITS = {
    ("SI", "m"): ("length", Fraction(1), Fraction(0)),
    ("SI", "cm"): ("length", Fraction(1, 100), Fraction(0)),
    ("SI", "s"): ("time", Fraction(1), Fraction(0)),
    ("SI", "K"): ("temperature_absolute", Fraction(1), Fraction(0)),
    ("UCUM", "Cel"): ("temperature_absolute", Fraction(1), Fraction("273.15")),
    ("IEC", "B"): ("information", Fraction(1), Fraction(0)),
    ("IEC", "KiB"): ("information", Fraction(1024), Fraction(0)),
    ("IEC", "kB"): ("information", Fraction(1000), Fraction(0)),
    **{("project", name): (kind, Fraction(1), Fraction(0)) for name, kind in COUNT_KINDS.items()},
}
KINDS = {kind for kind, _, _ in UNITS.values()}
QUANTITIES = {"scale": "quantity", "quality": "value", "uncertainty": "value"}


def load_native_and_exact(path):
    """Read one file snapshot, retaining exact JSON decimals for the quantity pass."""
    payload = path.read_text(encoding="utf-8")

    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key {key!r} in {path}")
            result[key] = value
        return result

    def invalid_number(token):
        raise ValueError(f"Invalid JSON number {token!r} in {path}")

    def finite_float(token):
        value = float(token)
        if not math.isfinite(value):
            invalid_number(token)
        return value

    decoder_options = {"object_pairs_hook": unique_pairs, "parse_constant": invalid_number}
    native = json.loads(payload, parse_float=finite_float, **decoder_options)
    exact = json.loads(payload, parse_float=Decimal, **decoder_options)
    return native, exact


def as_fraction(number):
    if type(number) is int:
        return Fraction(number)
    if type(number) is not Decimal or not number.is_finite():
        return None
    # Extreme exponents may be present in syntactically valid JSON but are outside this profile.
    if abs(number.as_tuple().exponent) > 1024:
        return None
    return Fraction(number)


def canonical(value, unit):
    _, scale, offset = unit
    return value * scale + offset


def read_context(context):
    if not isinstance(context, dict) or set(context) - {"quantities", "evidence"}:
        raise ValueError("quantity context must use the quantities and evidence maps")
    quantities = context.get("quantities", {})
    evidence = context.get("evidence", {})
    for table, allowed in (
            (quantities, {"dimension", "interval_unit_system"}),
            (evidence, {"raw_unit_system", "conversion"})):
        if not isinstance(table, dict):
            raise ValueError("quantity context entries must form a map keyed by location or evidence ID")
        for key, entry in table.items():
            if (not isinstance(key, str) or not key or not isinstance(entry, dict) or set(entry) - allowed
                    or any(not isinstance(value, str) or not value for value in entry.values())):
                raise ValueError("invalid quantity context entry")
    if any(entry.get("dimension") not in KINDS for entry in quantities.values() if "dimension" in entry):
        raise ValueError("unknown context dimension")
    if any(entry.get("conversion") != "exact" for entry in evidence.values() if "conversion" in entry):
        raise ValueError("the current candidate profile supports only explicitly exact conversions")
    return quantities, evidence


def unavailable():
    return {"status": "not_checked", "findings": [], "checked_quantities": 0, "checked_intervals": 0,
            "formal_adoption": False}


def audit_quantities(bundle, context):
    quantities, evidence_context = read_context(context)
    findings = []
    seen_quantities = set()
    seen_intervals = set()
    seen_evidence = set()
    evidence_by_target = defaultdict(list)

    def add(severity, code, location, message):
        findings.append({"severity": severity, "code": code, "location": location, "message": message})

    for index, proof in enumerate(bundle["records"]["evidence"]):
        target = proof["target"]
        if target["record_type"] == "dataset":
            evidence_by_target[(target["record_id"], target["pointer"])].append((index, proof))

    for dataset_index, dataset in enumerate(bundle["records"]["dataset"]):
        for group, slot in QUANTITIES.items():
            for item_index, row in enumerate(dataset.get(group, [])):
                row_pointer = f"/{group}/{item_index}"
                row_path = f"/records/dataset/{dataset_index}{row_pointer}"
                value_path = f"{row_path}/{slot}"
                hints = quantities.get(value_path, {}) if slot in row else {}
                kind = resolve_kind(METRIC_KINDS.get(row["metric"]), hints, value_path, add)
                if slot in row:
                    seen_quantities.add(value_path)
                    quantity = row[slot]
                    output, value = check_quantity(quantity, kind, row.get("method"), value_path, add,
                                                   is_scale=group == "scale")
                    target = (dataset["id"], f"{row_pointer}/{slot}/value")
                    for proof_index, proof in evidence_by_target.get(target, ()):
                        proof_id = proof["id"]
                        seen_evidence.add(proof_id)
                        proof_path = f"/records/evidence/{proof_index}"
                        check_normalized_value(proof, value, proof_path, add)
                        if "raw_unit" in proof or "normalized_unit" in proof or proof_id in evidence_context:
                            check_conversion(proof, evidence_context.get(proof_id, {}), quantity, output, value,
                                             proof_path, add)
                if "interval" in row:
                    interval_path = f"{row_path}/interval"
                    seen_intervals.add(interval_path)
                    interval_hints = quantities.get(interval_path, {})
                    interval_kind = resolve_kind(kind, interval_hints, interval_path, add)
                    if (hints.get("interval_unit_system") and interval_hints.get("interval_unit_system")
                            and hints["interval_unit_system"] != interval_hints["interval_unit_system"]):
                        add("blocked", "interval_context_conflict", interval_path, "Conflicting interval namespaces.")
                    check_interval(row["interval"], interval_kind, {**hints, **interval_hints}, interval_path, add)

    for location in sorted(set(quantities) - seen_quantities - seen_intervals):
        add("pending", "quantity_context_target_unresolved", location, "The context does not name an audited quantity.")
    for evidence_id in sorted(set(evidence_context) - seen_evidence):
        add("pending", "conversion_target_unresolved", "/records/evidence",
            f"Context evidence does not bind an audited quantity: {evidence_id}.")
    status = "blocked" if any(issue["severity"] == "blocked" for issue in findings) else (
        "pending" if findings else "bounded_check_passed" if seen_quantities or seen_intervals else "not_applicable"
    )
    return {"status": status, "findings": findings, "checked_quantities": len(seen_quantities),
            "checked_intervals": len(seen_intervals), "formal_adoption": False}


def resolve_kind(measured, hints, path, add):
    declared = hints.get("dimension")
    if measured and declared and measured != declared:
        add("blocked", "quantity_context_conflict", path, "Context cannot override the linked quantity kind.")
    return measured or declared


def check_quantity(quantity, kind, method, path, add, *, is_scale):
    output = UNITS.get((quantity.get("unit_system"), quantity.get("unit")))
    value = as_fraction(quantity.get("value"))
    if kind is None:
        add("pending", "quantity_kind_unknown", path, "The measured quantity kind needs scoped evidence.")
    if output is None:
        add("pending", "unit_unknown", path, "The exact unit and namespace are outside the candidate vocabulary.")
    if value is None:
        add("pending", "quantity_exact_numeric", path, "The exact numeric value cannot be processed by this profile.")
    if kind and output and kind != output[0]:
        add("blocked", "quantity_kind_mismatch", path, "Unit dimension does not match the measured quantity.")
    if is_scale and value is not None and value < 0:
        add("blocked", "scale_negative", path, "A scale quantity must be nonnegative in the source JSON.")
    elif (is_scale and value is not None and kind in COUNT_KINDS.values()
          and method != "estimate" and value.denominator != 1):
        add("blocked", "exact_cardinality", path, "An actual scale count must be an integer in the source JSON.")
    elif value is not None and output and output[0] == kind and method == "manifest_count":
        measured = canonical(value, output)
        if (kind == "information" or kind.startswith("count:")) and (measured < 0 or measured.denominator != 1):
            add("blocked", "exact_cardinality", path, "An exact manifest count requires a nonnegative integer.")
    return output, value


def check_interval(interval, kind, hints, path, add):
    namespace = hints.get("interval_unit_system")
    unit = UNITS.get((namespace, interval["unit"]))
    if unit is None:
        add("pending", "interval_unit_namespace", path + "/unit", "Interval unit and namespace need independent evidence.")
    elif kind is None:
        add("pending", "interval_kind_unknown", path, "The interval quantity kind requires a scoped declaration.")
    elif kind and unit[0] != kind:
        add("blocked", "interval_kind_mismatch", path + "/unit", "Interval and quantity dimensions differ.")
    low = as_fraction(interval["lower"])
    high = as_fraction(interval["upper"])
    if low is None or high is None:
        add("pending", "interval_exact_numeric", path, "The exact interval bounds cannot be processed by this profile.")
    elif low > high:
        add("blocked", "interval_order", path, "Exact lower bound exceeds the upper bound.")
    if interval["kind"] in {"confidence", "credible"}:
        level = as_fraction(interval.get("level"))
        if level is None:
            add("pending", "interval_confidence_level", path + "/level", "Confidence or credible level is not established.")
        elif not 0 < level < 1:
            add("blocked", "interval_confidence_level", path + "/level", "The exact level must lie strictly between 0 and 1.")


def check_conversion(proof, hints, quantity, output, target_value, path, add):
    if (proof.get("normalized_unit") is not None
            and proof["normalized_unit"] != quantity.get("unit")):
        add("blocked", "conversion_normalized_unit", path + "/normalized_unit", "Linked target and normalized units differ.")
        return
    source = UNITS.get((hints.get("raw_unit_system"), proof.get("raw_unit")))
    raw_value = as_fraction(proof.get("raw"))
    if (not source or output is None or raw_value is None or target_value is None
            or hints.get("conversion") != "exact" or not proof.get("normalization") or proof["state"] != "verified"):
        add("pending", "conversion_context", path, "Exact conversion requires scoped units, numeric source and recorded evidence.")
        return
    if source[0] != output[0]:
        add("blocked", "conversion_dimension_mismatch", path, "Source and target unit dimensions differ.")
    elif canonical(raw_value, source) != canonical(target_value, output):
        add("blocked", "conversion_arithmetic", path, "Exact source and target quantities do not agree.")


def check_normalized_value(proof, target_value, path, add):
    if proof["state"] != "verified":
        return
    normalized = as_fraction(proof.get("normalized"))
    if normalized is not None and target_value is not None and normalized != target_value:
        add("blocked", "conversion_normalized_value", path + "/normalized", "Exact normalized evidence and target values differ.")
