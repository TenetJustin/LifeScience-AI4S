"""Verify separation of measurement, derived computation, and predicted outputs."""

import json
from pathlib import Path


REQUIRED = {
    "measurement": ("measurand", "observation_unit", "observed_at", "method", "unit", "uncertainty_note"),
    "measurement_summary": ("measurand", "observation_unit", "observed_at", "method", "unit", "uncertainty_note",
                            "source_measurements", "aggregation"),
    "computed_estimate": ("observation_unit", "target", "algorithm", "input_releases", "method_limitations"),
    "ai_prediction": ("observation_unit", "target", "model_version", "input_releases", "prediction_interval_or_limit"),
}


def audit(record, usage):
    origin = record.get("origin")
    if origin not in REQUIRED:
        return "hold_unknown_origin"
    if not all(record.get(key) for key in REQUIRED[origin]):
        return "hold_missing_origin_evidence"
    if usage == "document_production":
        return f"{origin}_documented"
    if usage == "use_as_direct_observation":
        if origin == "measurement":
            return "candidate_measurement_reference"
        if origin == "measurement_summary":
            return "candidate_summary_only"
        return "direct_observation_role_unsupported"
    if usage != "compare_to_reference":
        raise ValueError("unknown evidence use")
    independence = record.get("comparison_independence")
    if independence == "target_contaminated_or_reused":
        return "hold_target_reuse"
    if independence != "established_for_target":
        return "hold_independence_pending"
    if record.get("comparison_reference_role") == "reanalysis_or_proxy":
        return "independent_for_protocol_product_agreement_only"
    if record.get("comparison_reference_role") != "observational_reference":
        return "hold_reference_role_pending"
    return "candidate_observational_validation"


def run_checks():
    direct = {
        "origin": "measurement", "measurand": "air temperature",
        "observation_unit": "synthetic station interval", "observed_at": "fixture day 1",
        "method": "fixture controlled ground sensor", "unit": "Cel", "uncertainty_note": "fixture traceable",
    }
    summary = {**direct, "origin": "measurement_summary", "source_measurements": ["station-hour-fixture"],
               "aggregation": "maximum over fixed daily interval"}
    computed = {
        "origin": "computed_estimate", "observation_unit": "synthetic grid interval",
        "target": "air temperature", "algorithm": "synthetic assimilation recipe",
        "input_releases": ["fixture-observations"], "method_limitations": "not station data",
    }
    predicted = {
        "origin": "ai_prediction", "observation_unit": "synthetic forecast grid and lead time",
        "target": "air temperature", "model_version": "fixture-v1", "input_releases": ["fixture-initial-condition"],
        "prediction_interval_or_limit": "fixture interval",
    }
    fixture = [
        ("direct", direct, "use_as_direct_observation", "candidate_measurement_reference"),
        ("aggregated_hourly_readings", summary, "use_as_direct_observation", "candidate_summary_only"),
        ("no_method", {**direct, "method": None}, "use_as_direct_observation", "hold_missing_origin_evidence"),
        ("no_aggregation", {**summary, "aggregation": None}, "document_production", "hold_missing_origin_evidence"),
        ("reanalysis_as_instrument", computed, "use_as_direct_observation", "direct_observation_role_unsupported"),
        ("generated_output_as_instrument", predicted, "use_as_direct_observation", "direct_observation_role_unsupported"),
        ("measurement_claim_no_origin", {**predicted, "origin": None}, "document_production", "hold_unknown_origin"),
        ("inferred_product_missing_inputs", {**computed, "input_releases": []}, "document_production",
         "hold_missing_origin_evidence"),
        ("test_target_reused", {**predicted, "comparison_independence": "target_contaminated_or_reused"},
         "compare_to_reference", "hold_target_reuse"),
        ("different_publisher_only", predicted, "compare_to_reference", "hold_independence_pending"),
        ("heldout_reanalysis_product_agreement", {**predicted, "comparison_independence": "established_for_target",
          "comparison_reference_role": "reanalysis_or_proxy"}, "compare_to_reference",
         "independent_for_protocol_product_agreement_only"),
        ("independent_instrument_reference", {**predicted, "comparison_independence": "established_for_target",
          "comparison_reference_role": "observational_reference"}, "compare_to_reference",
         "candidate_observational_validation"),
    ]
    results = {}
    for name, case, usage, expected in fixture:
        results[name] = audit(case, usage)
        if results[name] != expected:
            raise ValueError(f"{name}: {results[name]}")
    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    bound = {r["id"]: r["observed"] for r in receipts if r["http_status"] == 200}
    if not (bound["GHCN-NCEI"]["readme_version"] == "3.35"
            and bound["ERA5-CDS"]["production_category"] == "reanalysis"
            and bound["GRAPHCAST-V2"]["evaluation_reference"] == "ERA5"
            and bound["GRAPHCAST-V2"]["development_years"] == [1979, 2017]
            and bound["GRAPHCAST-V2"]["holdout_start"] == 2018):
        raise ValueError("public case locators do not preserve source-role separation")
    return {
        "source_receipts": len(bound), "synthetic_checks": len(results),
        "results": results, "real_data_payloads_used": 0, "model_runs": 0, "formal_admissions": 0,
    }


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
