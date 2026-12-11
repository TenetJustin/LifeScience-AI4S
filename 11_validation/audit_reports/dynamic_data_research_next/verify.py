"""Replay temporal and scientific-role checks on non-operational synthetic records."""

import csv
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROLES = {"observation", "prediction", "simulation", "reanalysis", "transition_estimate"}
TICK_UNITS = {"fixture_day", "fixture_hour"}


def classify(record):
    role = record.get("role")
    if role not in ROLES:
        return "role_unresolved"
    if (record.get("calendar") not in {"gregorian", "360_day"} or record.get("tick_unit") not in TICK_UNITS
            or not all(record.get(key) for key in ("origin", "quantity", "unit", "entity", "scientific_support"))):
        return "clock_or_observation_scope_unresolved"
    start, end = record.get("window_start"), record.get("window_end")
    if type(start) is not int or type(end) is not int or end < start:
        return "time_window_unresolved"
    aggregation = record.get("aggregation")
    if aggregation not in {"point", "mean", "sum", "maximum", "minimum"}:
        return "aggregation_unresolved"
    if (aggregation == "point") != (start == end):
        return "window_and_aggregation_mismatch"
    available = record.get("known_at")
    if type(available) is not int:
        return "data_availability_unresolved"
    if role == "observation":
        if not record.get("observation_id") or available < end:
            return "observation_identity_or_availability_unresolved"
        return "documented_observation"
    if role == "transition_estimate":
        states = record.get("state_order", [])
        if (not isinstance(states, list) or len(states) < 2
                or not all(isinstance(state, str) and state for state in states)
                or len(states) != len(set(states))
                or not record.get("transition_basis") or not record.get("estimation_source")):
            return "transition_definition_unresolved"
        return "documented_transition_estimate"
    if not all(record.get(key) for key in ("run_id", "method_version", "initial_state_source", "boundary_conditions")):
        return "run_context_unresolved"
    if role == "prediction":
        start_run, lead = record.get("forecast_origin"), record.get("lead_ticks")
        if (type(start_run) is not int or type(lead) is not int or lead < 0
                or start_run + lead != end or available < start_run):
            return "forecast_clock_conflict"
        return "documented_prediction"
    if role == "reanalysis" and not record.get("assimilation_source"):
        return "assimilation_provenance_unresolved"
    return f"documented_{role}"


def compare(subject, reference):
    if not classify(subject).startswith("documented_") or not classify(reference).startswith("documented_"):
        return "hold_structure_incomplete"
    keys = (
        "calendar", "tick_unit", "origin", "quantity", "unit", "entity",
        "scientific_support", "window_start", "window_end", "aggregation",
    )
    if any(subject[key] != reference[key] for key in keys):
        return "hold_incomparable_temporal_or_scientific_support"
    if reference.get("independence") != "verified_for_target":
        return "hold_reference_independence_unresolved"
    if reference["role"] != "observation":
        return "bounded_product_comparison_only"
    return "candidate_scoped_observation_comparison"


def run_checks():
    base = {
        "calendar": "gregorian", "tick_unit": "fixture_hour", "origin": "synthetic clock 0",
        "quantity": "air temperature", "unit": "Cel", "entity": "synthetic station",
        "scientific_support": "synthetic one-station window", "window_start": 5, "window_end": 6,
        "aggregation": "mean", "known_at": 7,
    }
    observation = {**base, "role": "observation", "observation_id": "fixture reading",
                   "independence": "verified_for_target"}
    model = {**base, "run_id": "fixture run", "method_version": "fixture model 1",
             "initial_state_source": "fixture state at time 4", "boundary_conditions": "fixture fixed wall"}
    prediction = {**model, "role": "prediction", "forecast_origin": 4, "lead_ticks": 2, "known_at": 4}
    reanalysis = {**model, "role": "reanalysis", "assimilation_source": "fixture observation inventory",
                  "independence": "verified_for_target"}
    cases = [
        ("direct_observation", observation, "documented_observation"),
        ("publication_time_does_not_supply_observation_window", {**observation, "window_end": None},
         "time_window_unresolved"),
        ("support_conflict_point_and_mean", {**observation, "aggregation": "point"},
         "window_and_aggregation_mismatch"),
        ("result_before_observation_complete", {**observation, "known_at": 5},
         "observation_identity_or_availability_unresolved"),
        ("prediction_origin_plus_lead", prediction, "documented_prediction"),
        ("wrong_forecast_origin", {**prediction, "forecast_origin": 3}, "forecast_clock_conflict"),
        ("result_before_forecast_origin", {**prediction, "known_at": 3}, "forecast_clock_conflict"),
        ("simulation_no_boundary_conditions", {**model, "role": "simulation", "boundary_conditions": None},
         "run_context_unresolved"),
        ("simulation_fixed_run_context", {**model, "role": "simulation"}, "documented_simulation"),
        ("reanalysis_unknown_assimilation", {**reanalysis, "assimilation_source": None}, "assimilation_provenance_unresolved"),
        ("transition_matrix_no_phase_order", {**base, "role": "transition_estimate"}, "transition_definition_unresolved"),
        ("documented_transition_scope",
         {**base, "role": "transition_estimate", "state_order": ["state1", "state2"],
          "transition_basis": "fixture interval", "estimation_source": "fixture matrix source"},
         "documented_transition_estimate"),
    ]
    compared = [
        ("comparability_same_window", prediction, observation, "candidate_scoped_observation_comparison"),
        ("different_calendar_same_number", prediction, {**observation, "calendar": "360_day"},
         "hold_incomparable_temporal_or_scientific_support"),
        ("different_epoch_same_number", prediction, {**observation, "origin": "different synthetic epoch"},
         "hold_incomparable_temporal_or_scientific_support"),
        ("different_aggregation_same_window", prediction, {**observation, "aggregation": "maximum"},
         "hold_incomparable_temporal_or_scientific_support"),
        ("unknown_reference_independence", prediction, {**observation, "independence": "unknown"},
         "hold_reference_independence_unresolved"),
        ("model_product_reference", prediction, reanalysis, "bounded_product_comparison_only"),
    ]
    results = {}
    for name, case, expected in cases:
        result = classify(case)
        if result != expected:
            raise ValueError(f"{name}: {result}")
        results[name] = result
    for name, subject, reference, expected in compared:
        result = compare(subject, reference)
        if result != expected:
            raise ValueError(f"{name}: {result}")
        results[name] = result

    phase = ROOT / "01_research/phase_05"
    indexed = {
        row["demand_id"]: row for row in map(json.loads, (phase / "specialist/registry.jsonl").read_text().splitlines())
    }
    read_review = json.loads((HERE / "dreq_context_review.json").read_text(encoding="utf-8"))
    receipts = json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
    ids = {row["id"] for row in receipts if row["http_status"] == 200}
    if len(ids) != 6 or len(read_review["observations"]) != len({r["demand_id"] for r in read_review["observations"]}):
        raise ValueError("source coverage or DREQ review IDs invalid")
    for review in read_review["observations"]:
        with (phase / f"specialist_batch{review['source_batch']}" / "adjudications.psv").open(encoding="utf-8",newline="") as file:
            original = {r["demand_id"]:r for r in csv.DictReader(file, delimiter="|")}[review["demand_id"]]
        if (review["demand_id"] not in indexed or original["evidence_state"] != review["inherited_evidence_state"]
                or not review["evidence_ids"]
                or not set(review["evidence_ids"]) <= ids):
            raise ValueError("DREQ context review changed the evidence scope")
    return {"official_receipts": len(ids), "synthetic_checks": len(results), "cases": results,
            "dreq_context_reviews": len(read_review["observations"]), "new_type_admissions": 0,
            "real_asset_payloads_read": 0, "model_runs": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
