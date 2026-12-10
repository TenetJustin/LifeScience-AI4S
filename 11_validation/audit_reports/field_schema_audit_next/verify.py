#!/usr/bin/env python3
"""Replay the frozen metadata contracts and audit a bounded set of unit examples."""

import argparse
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M1 = ROOT / "01_research" / "phase_07a" / "m1"
ORIGINAL = M1.parent / "phase07a_v0.1.0"
sys.path.insert(0, str(M1))
from validate import M1Validator, original  # noqa: E402


LEGACY = "0.1.0"
CANDIDATE = "0.2.0-m1"
COLLECTIONS = ("dataset", "scientific_entity", "relationship", "access_policy", "provenance", "evidence")


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def run_report(path):
    proc = subprocess.run([sys.executable, "-B", str(ROOT / path)], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def identity(value):
    return {"scheme": "repository_key", "value": value, "scope": "record", "authority": "synthetic weather catalogue"}


def dataset(version):
    return {"id": "fixture-weather", "schema_version": version, "title": "Synthetic environmental reference dataset",
            "asset_kind": "dataset", "identifiers": [identity("fixture-w-1")],
            "source": {"name": "Synthetic publication fixture", "record_url": "https://example.invalid/synthetic-reference"}}


def proof(seq, pointer, value):
    return {"id": f"fixture-evidence-{seq}", "schema_version": LEGACY,
            "target": {"record_type": "dataset", "record_id": "fixture-weather", "pointer": pointer},
            "state": "verified", "basis": "source_statement", "reviewed_at": "2030-01-02T00:00:00Z", "reviewer": "fixture-review",
            "sources": [{"url": "https://example.invalid/synthetic-reference", "source_kind": "repository_metadata",
                         "version": "fixture-r1", "retrieved_at": "2030-01-01T00:00:00Z", "locator": {"kind": "json_pointer", "value": pointer},
                         "excerpt": "Purely synthetic example from the local test suite."}], "raw": value, "normalized": value}


def shape_fixtures(version):
    return {"dataset": dataset(version),
            "scientific_entity": {"id": "fixture-study-note", "schema_version": LEGACY, "entity_kind": "literature",
                                  "label": "Synthetic environmental methods note", "identifiers": [identity("fixture-note")]},
            "relationship": {"id": "fixture-citation", "schema_version": LEGACY, "predicate": "cites", "epistemic_type": "provenance_statement",
                             "context": {"scope": "synthetic study", "method": "fixture reference recovery"},
                             "subject": {"record_type": "dataset", "record_id": "fixture-weather"},
                             "object": {"record_type": "scientific_entity", "record_id": "fixture-study-note"}},
            "access_policy": {"id": "fixture-policy", "schema_version": LEGACY, "dataset_id": "fixture-weather",
                              "scope": {"kind": "metadata", "description": "synthetic field coverage only"}},
            "provenance": {"id": "fixture-process", "schema_version": LEGACY, "activity_kind": "normalization",
                           "label": "Fixture length normalization", "method": "SI length conversion",
                           "agents": [{"name": "fixture maintainer", "role": "curator"}],
                           "outputs": [{"record_type": "dataset", "record_id": "fixture-weather"}]},
            "evidence": proof(1, "/title", dataset(version)["title"])}


def quantity_record(metric, number, system, unit):
    if metric.startswith("fixture-"):
        path = "/quality/0/value"
        row = {"metric": metric, "method": "illustrative physical quantity", "scope": "synthetic environmental check",
               "value": {"value": number, "unit": unit, "unit_system": system}}
        return "quality", row, path
    path = "/scale/0/quantity"
    row = {"metric": metric, "scope": "synthetic published manifest scope", "method": "manifest_count",
           "quantity": {"value": number, "unit": unit, "unit_system": system}}
    return "scale", row, path


def bundle_for(version, profile, group, row, value_pointer, evidence_override=None):
    item = dataset(version)
    item[group] = [deepcopy(row)]
    records = {kind: [] for kind in COLLECTIONS}
    records["dataset"] = [item]
    if profile == "release":
        leaves = [(original.encode_pointer(path), value) for path, value in original.leaves(item) if path not in (("id",), ("schema_version",))]
    else:
        leaves = [(value_pointer, original.resolve_pointer(item, value_pointer))] if evidence_override else []
    for seq, (pointer, value) in enumerate(leaves, 1):
        entry = proof(seq, pointer, value)
        if pointer == value_pointer:
            entry.update(evidence_override or {})
        records["evidence"].append(entry)
    return {"profile": profile, "records": records}


def decimal(value):
    if type(value) not in (int, float):
        return None
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def canonical(number, unit):
    return number * Decimal(unit["scale"]) + Decimal(unit["offset"])


def audit_science(row, registry, dimensions, evidence, source_system, interval_system):
    quantity = row.get("quantity") or row.get("value")
    dim = dimensions.get(row["metric"])
    output = registry.get(f"{quantity.get('unit_system')}:{quantity.get('unit')}")
    value = decimal(quantity.get("value"))
    if value is None:
        return "blocked_non_numeric_quantity"
    if not dim or not output:
        return "pending_expert_unit_or_quantity_kind"
    if output["dimension"] != dim:
        return "blocked_unit_quantity_kind_mismatch"
    result = canonical(value, output)
    if dim == "information" and row.get("method") == "manifest_count" and result != result.to_integral_value():
        return "blocked_fractional_exact_byte_count"
    if dim.startswith("count:") and row.get("method") == "manifest_count" and (value < 0 or value != value.to_integral_value()):
        return "blocked_non_integral_actual_count"
    if "interval" in row:
        interval = row["interval"]
        unit = registry.get(f"{interval_system}:{interval.get('unit')}")
        lo, hi = decimal(interval.get("lower")), decimal(interval.get("upper"))
        if not unit:
            return "pending_interval_unit_authority"
        if unit["dimension"] != dim:
            return "blocked_interval_dimension_mismatch"
        if lo is None or hi is None or lo > hi:
            return "blocked_interval_order_or_numeric_type"
        if interval.get("kind") in {"confidence", "credible"} and "level" not in interval:
            return "pending_inference_interval_level"
    if "raw_unit" not in evidence and "normalized_unit" not in evidence:
        return "satisfies_minimum_in_fixture" if not source_system else "pending_source_unit"
    if evidence.get("normalized_unit") != quantity.get("unit"):
        return "blocked_normalized_label_mismatch"
    raw_value = decimal(evidence.get("raw"))
    raw_definition = registry.get(f"{source_system}:{evidence.get('raw_unit')}")
    if raw_value is None or not raw_definition:
        return "pending_raw_value_or_unit"
    if raw_definition["dimension"] != dim:
        return "blocked_conversion_dimensions"
    if (evidence.get("raw_unit") != quantity["unit"] or raw_value != value) and not evidence.get("normalization"):
        return "pending_documented_conversion"
    if canonical(raw_value, raw_definition) != result:
        return "blocked_conversion_arithmetic"
    return "satisfies_minimum_in_fixture"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    policy = load("audit_policy.json")
    provenance = load("source_receipts.json")
    assert set(policy["sources"]) == set(provenance["sources"])
    assert all(row["status"] == 200 and row["sha256"] and row["anchors"] for row in provenance["sources"].values())
    paths_match = []
    for item in provenance["fixed_repository_artifacts"]:
        payload = subprocess.check_output(["git", "show", f"{policy['baseline']}:{item['path']}"], cwd=ROOT)
        digest = hashlib.sha256(payload).hexdigest()
        paths_match.append(digest == item["sha256"])
    checkers = {LEGACY: original.BundleValidator(ORIGINAL), CANDIDATE: M1Validator()}
    shape_cases = []

    def shape(name, kind, expectations=(), change=None, versions=(LEGACY, CANDIDATE)):
        actual = {}
        for version in versions:
            item = shape_fixtures(version)[kind]
            if change:
                change(item)
            diagnostics = checkers[version].validators[kind].iter_errors(item)
            actual[version] = sorted({f"{error.validator}:{original.encode_pointer(error.absolute_path)}" for error in diagnostics})
        expected = sorted(expectations)
        shape_cases.append({"case": name, "kind": kind, "expected": expected, "actual": actual,
                            "passed": all(row == expected for row in actual.values())})

    for kind in COLLECTIONS:
        shape("positive_minimal_" + kind, kind)
    shape("dataset_requires_title", "dataset", ("required:",), lambda d: d.pop("title"))
    shape("dataset_kind_enum_is_closed", "dataset", ("enum:/asset_kind",), lambda d: d.update(asset_kind="untyped-placeholder"))
    shape("identifier_collection_type", "dataset", ("type:/identifiers",), lambda d: d.update(identifiers={}))
    shape("dataset_requires_nested_source_url", "dataset", ("required:/source",), lambda d: d["source"].pop("record_url"))
    shape("identifier_array_nonempty", "dataset", ("minItems:/identifiers",), lambda d: d.update(identifiers=[]))
    shape("entity_label_string", "scientific_entity", ("type:/label",), lambda d: d.update(label=123))
    shape("entity_kind_enum_shared", "scientific_entity", ("enum:/entity_kind",), lambda d: d.update(entity_kind="unclassified-kind"))
    shape("citation_epistemic_type_condition", "relationship", ("const:/epistemic_type",),
          lambda d: d.update(epistemic_type="causal_assertion"))
    shape("required_relationship_context_method", "relationship", ("required:/context",), lambda d: d["context"].pop("method"))
    shape("distribution_policy_requires_distribution_key", "access_policy", ("required:/scope",),
          lambda d: d["scope"].update(kind="distribution"))
    shape("metadata_policy_scope_key_must_stay_absent", "access_policy", ("not:/scope",),
          lambda d: d["scope"].update(distribution_key="fixture-file"))
    shape("provenance_agent_role_enum", "provenance", ("enum:/agents/0/role",), lambda d: d["agents"][0].update(role="unspecified"))
    shape("provenance_activity_kind_missing", "provenance", ("required:",), lambda d: d.pop("activity_kind"))
    shape("verified_evidence_needs_sources", "evidence", ("required:",), lambda d: d.pop("sources"))
    shape("evidence_timestamp_has_timezone", "evidence", ("format:/reviewed_at",), lambda d: d.update(reviewed_at="2030-01-01T00:00:00"))
    shape("m1_primary_requires_exact_registry_fields", "dataset", ("required:/classification/A",),
          lambda d: d.update(classification={"A": {"scheme_version": "fixture-v1", "code": "FIXTURE-A"}}), (CANDIDATE,))
    shape("m1_history_branch_requires_disjoint_representation", "dataset", ("oneOf:/classification_history/0",),
          lambda d: d.update(classification_history=[{"kind": "previous_formal", "scheme": "A", "reason": "fixture review",
                                                     "scheme_version": "fixture-v1", "code": "FIXTURE-A", "node_id": "fixture-node"}]), (CANDIDATE,))

    unit_cases = []

    def unit(name, metric, value, system, label, expected_review, *, native=(), raw=None, raw_label=None,
             raw_system=None, normalization=None, normalized_label=None, override=None, interval=None, interval_system=None, difference=None):
        group, row, base_path = quantity_record(metric, value, system, label)
        quantity = row.get("quantity") or row.get("value")
        evidence = {}
        if raw_label is not None or normalized_label is not None:
            evidence = {"raw": raw, "raw_unit": raw_label, "normalized_unit": normalized_label or label}
            if normalization:
                evidence["normalization"] = normalization
        if override:
            override(quantity)
        if interval:
            row["interval"] = interval
        actual = {}
        for version, checker in checkers.items():
            for profile in ("internal", "release"):
                b = bundle_for(version, profile, group, row, f"{base_path}/value", evidence)
                actual[version + "/" + profile] = sorted({issue["code"] for issue in checker.validate(b)})
        review = audit_science(row, policy["unit_fixture_registry"], policy["representative_dimensions"], evidence, raw_system, interval_system)
        unit_cases.append({"case": name, "dataset_group": group, "case_quantity": {"metric": metric, "value": value,
                           "unit": quantity.get("unit"), "unit_system": quantity.get("unit_system"), "raw_value": raw,
                           "raw_unit": raw_label, "raw_unit_system": raw_system, "interval": interval, "interval_unit_system": interval_system},
                           "expected_native_diagnostics": sorted(native), "native_diagnostics": actual,
                           "expected_bounded_science": expected_review, "bounded_science": review, "open_difference": difference,
                           "passed": review == expected_review and all(result == sorted(native) for result in actual.values())})

    okay = "satisfies_minimum_in_fixture"
    length = "fixture-length"
    temperature = "fixture-ambient-temperature"
    unit("known_exact_record_count", "records", 9, "project", "records", okay)
    unit("schema_requires_unit_system", "records", 9, "project", "records", "pending_expert_unit_or_quantity_kind", native=("schema",),
         override=lambda q: q.pop("unit_system"))
    unit("unknown_unit_system_enum_rejected", "records", 9, "typo-system", "records", "pending_expert_unit_or_quantity_kind", native=("schema",))
    unit("quantity_string_instead_of_number_rejected", "records", "9", "project", "records", "blocked_non_numeric_quantity", native=("schema",))
    unit("actual_fractional_record_count_rejected", "records", 1.5, "project", "records", "blocked_non_integral_actual_count", native=("scale_value",))
    unit("metres_mistaken_for_byte_count", "bytes", 20, "SI", "m", "blocked_unit_quantity_kind_mismatch", difference="U01_metric_quantity_kind")
    unit("file_count_mistaken_for_record_count", "records", 20, "project", "files", "blocked_unit_quantity_kind_mismatch", difference="U01_metric_quantity_kind")
    unit("source_literal_units_retained_but_unresolved", "bytes", 20, "source", "native-storage-unit", "pending_expert_unit_or_quantity_kind",
         difference="U04_unknown_symbols_and_exact_cardinality")
    unit("fractional_exact_bytes_in_manifest", "bytes", 1.5, "IEC", "B", "blocked_fractional_exact_byte_count", difference="U04_unknown_symbols_and_exact_cardinality")
    unit("fractional_scaled_unit_with_integer_bytes", "bytes", 0.5, "IEC", "KiB", okay)
    unit("centimetre_to_metre", length, 1, "SI", "m", okay, raw=100, raw_label="cm", raw_system="SI", normalization="fixture scale")
    unit("right_unit_label_with_wrong_factor", length, 100, "SI", "m", "blocked_conversion_arithmetic", raw=100, raw_label="cm",
         raw_system="SI", normalization="fixture claims a direct rewrite", difference="U02_conversion_dimension_and_arithmetic")
    unit("different_dimensions_even_when_value_matches", length, 20, "SI", "m", "blocked_conversion_dimensions", raw=20, raw_label="s",
         raw_system="SI", normalization="fixture claims equivalence", difference="U02_conversion_dimension_and_arithmetic")
    unit("changed_unit_without_explanation_rejected", length, 1, "SI", "m", "pending_documented_conversion", native=("normalization",),
         raw=100, raw_label="cm", raw_system="SI")
    unit("normalized_label_in_evidence_must_match", length, 1, "SI", "m", "blocked_normalized_label_mismatch", native=("evidence_unit",),
         raw=100, raw_label="cm", raw_system="SI", normalization="fixture scale", normalized_label="cm")
    unit("binary_kibibyte_exact_conversion", "bytes", 1024, "IEC", "B", okay, raw=1, raw_label="KiB", raw_system="IEC", normalization="fixture binary prefix")
    unit("decimal_vs_binary_prefix", "bytes", 1000, "IEC", "B", "blocked_conversion_arithmetic", raw=1, raw_label="KiB", raw_system="IEC",
         normalization="fixture applies decimal prefix", difference="U02_conversion_dimension_and_arithmetic")
    unit("absolute_celsius_offset_to_kelvin", temperature, 293.15, "SI", "K", okay, raw=20, raw_label="Cel", raw_system="UCUM",
         normalization="fixture absolute offset")
    unit("absolute_temperature_treated_as_delta", temperature, 20, "SI", "K", "blocked_conversion_arithmetic", raw=20, raw_label="Cel",
         raw_system="UCUM", normalization="fixture uses a change in temperature", difference="U02_conversion_dimension_and_arithmetic")
    bounds = {"lower": 0.9, "upper": 1.1, "kind": "confidence", "level": 0.95, "unit": "m"}
    unit("confidence_interval_with_scoped_unit_and_level", length, 1, "SI", "m", okay, interval=bounds, interval_system="SI")
    unit("confidence_interval_missing_level", length, 1, "SI", "m", "pending_inference_interval_level",
         interval={key: item for key, item in bounds.items() if key != "level"}, interval_system="SI", difference="U03_intervals_and_confidence_context")
    unit("confidence_interval_wrong_dimension", length, 1, "SI", "m", "blocked_interval_dimension_mismatch",
         interval={**bounds, "unit": "s"}, interval_system="SI", difference="U03_intervals_and_confidence_context")
    unit("interval_units_without_namespace_evidence", length, 1, "SI", "m", "pending_interval_unit_authority",
         interval=bounds, difference="U03_intervals_and_confidence_context")
    unit("interval_order_rejected_natively", length, 1, "SI", "m", "blocked_interval_order_or_numeric_type", native=("interval_order",),
         interval={**bounds, "lower": 1.2}, interval_system="SI")

    legacy_schema, candidate_schema = (checker.schemas["dataset"] for checker in checkers.values())
    changed = sorted(k for k in legacy_schema["properties"].keys() | candidate_schema["properties"].keys()
                     if legacy_schema["properties"].get(k) != candidate_schema["properties"].get(k))
    versions = {"dataset_property_changes": changed, "dataset_root_required_unchanged": legacy_schema["required"] == candidate_schema["required"],
                "core_quantity_definition_unchanged": legacy_schema["$defs"]["quantity"] == candidate_schema["$defs"]["quantity"],
                "same_companion_docs": all(checkers[LEGACY].schemas[k] == checkers[CANDIDATE].schemas[k] for k in COLLECTIONS if k != "dataset")}
    versions["passed"] = all(versions[key] for key in ("dataset_root_required_unchanged", "core_quantity_definition_unchanged", "same_companion_docs")) and changed == [
        "classification", "classification_candidates", "classification_history", "classification_references", "schema_version"]
    legacy_summary = run_report("01_research/phase_07a/phase07a_v0.1.0/validate.py")
    migration = run_report("01_research/phase_07a/m1/test_classification.py")
    dictionary = run_report("11_validation/audit_reports/machine_dictionary_release_next/verify.py")
    replay = {"old_release": legacy_summary["summary"], "migrated": migration["migrated_cases"],
              "m1_classification_cases": {"passed": sum(row["passed"] for row in migration["classification_cases"]),
                                          "total": len(migration["classification_cases"])},
              "dictionary_contracts": dictionary["dictionary_contracts"], "schema_documents": dictionary["schema_documents"],
              "schema_references": dictionary["schema_reference_occurrences"], "version_boundary": dictionary["default_version_checks"],
              "passed": legacy_summary["passed"] and migration["passed"] and dictionary["passed"]}
    seen = {item["open_difference"] for item in unit_cases if item["open_difference"]}
    no_native_block = [row["case"] for row in unit_cases if row["open_difference"] and all(not value for value in row["native_diagnostics"].values())]
    tests = shape_cases + unit_cases
    result = {"baseline": policy["baseline"], "scope": policy["scope"], "shape_cases": shape_cases, "unit_cases": unit_cases,
              "formal_disposition": policy["formal_disposition"], "fixed_repository_artifacts_verified": sum(paths_match),
              "official_sources": len(provenance["sources"]), "original_and_migrated_replays": replay, "version_comparison": versions,
              "observed_native_unit_gaps": no_native_block, "open_differences": sorted(seen),
              "accepted_real_assets": 0, "actual_operations_or_deployments": 0,
              "passed": sum(case["passed"] for case in tests), "total": len(tests)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if (result["passed"] == result["total"] and all(paths_match) and versions["passed"] and replay["passed"]
                 and seen == set(policy["open_differences"])) else 1


if __name__ == "__main__":
    raise SystemExit(main())
