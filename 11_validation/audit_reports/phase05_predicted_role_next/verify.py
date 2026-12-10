"""Replay known scientific roles and evidence gaps without opening data payloads."""

import json
import subprocess
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
POLICY = json.loads((DIRECTORY / "requirements.json").read_text(encoding="utf-8"))
BASELINE = POLICY["baseline"]


def require(condition, description):
    if not condition:
        raise ValueError(description)


@cache
def fixed_file(path):
    relative = Path(path)
    require(not relative.is_absolute() and ".." not in relative.parts, path)
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def fixed_json(path):
    return json.loads(fixed_file(path))


def artifact(key):
    return fixed_json(POLICY["artifacts"][key])


def at(document, path):
    for field in path:
        document = document[field]
    return document


def check_locators():
    for identity, (source, path, value) in POLICY["source_locators"].items():
        found = at(artifact(source), path)
        if isinstance(value, str):
            require(isinstance(found, str) and value in found, identity)
        else:
            require(found == value, identity)
    return len(POLICY["source_locators"])


def check_cases():
    roles = set(POLICY["role_requirements"])
    usabilities = POLICY["evidentiary_use"]
    require(set(usabilities) == roles and set(usabilities.values()) == {
        "design_only", "derived_only", "components_require_separate_review",
    }, "predictions and related publications do not supply direct-observation eligibility")
    used_sources = set()
    ids = set()
    for row in POLICY["cases"]:
        key = row["id"]
        require(key not in ids and row["missing"] and row["release_or_publication"], key)
        ids.add(key)
        require(row["role"] in roles and len(row["evidence"]) > 0, key)
        require(set(row["evidence"]) <= set(POLICY["source_locators"]), key)
        used_sources.update(row["evidence"])
        require(row["actual_run_binding"] is None and row["verified_independent_reference"] is None,
                f"{key}: independently verified run or reference unavailable")
    require({row["role"] for row in POLICY["cases"]} == roles and
            used_sources == set(POLICY["source_locators"]), "complete role and witness coverage")

    index = {row["id"]: row for row in POLICY["cases"]}
    cases = artifact("simulation")["findings"]
    require(index["R01"]["time_roles"]["predicted_window"] is None and
            cases[4]["classification_value"] == "conditional_scenario_projection",
            "ScenarioMIP design is not an empirical evaluation")
    stability = cases[3]["author_stability_case"]
    require(stability["stable_throughout"] == 22 and stability["total_runs"] == 37
            and index["R02"]["time_roles"]["documented_duration_years"] == 40,
            "author's experiment and study denominator")
    require(index["R02"]["time_roles"]["evaluation_window"] is None,
            "duration does not establish a calendar period or independent reference")

    inherited = artifact("roles")["cases"][0]["values"]
    require(index["R03"]["time_roles"]["evaluation_window"] == inherited["test_window"][0] == 2019
            and index["R03"]["time_roles"]["predicted_window"] is None,
            "GenCast testing and target window have separate meanings")
    require(inherited["independent_reference_verified"] is None and
            inherited["exact_training_release"] is None, "GenCast family and run identity stay separate")

    geo = artifact("geographic")
    day = geo["noaa_oisst"]["daily_file"]
    require(index["R04"]["time_roles"]["analysis_date"] == day["encoded_date"] == "2021-01-01"
            and day["verified_payload_digest"] is None and day["anonymous_head_status"] == 200
            and index["R04"]["time_roles"]["predicted_window"] is None,
            "OISST analysis-date and HEAD scope")
    salish = geo["salish"]
    require(salish["temperature_input"] == "NOAA CoralTemp v3.1" and
            "CoralTemp v3.1" in index["R05"]["input_or_upstream"] and
            not salish["oisst_used_by_study_verified"] and
            not salish["paired_values_or_causal_recovery_verified"], "Salish physical input and pairing role")

    gedi = artifact("biosphere")["cases"]["GEDI_L4B"]
    windows = [gedi["versions"][key]["observation_period"] for key in ("2", "2.1")]
    require(windows == index["R06"]["time_roles"]["input_observation_windows"] and
            windows[0] != windows[1], "GEDI edition-specific observation periods")
    require(gedi["versions"]["2.1"]["selected_granule_roles"] ==
            ["standard_error", "aboveground_biomass_density"] and
            not gedi["registered_checksum_is_payload_verification"], "GEDI derived scientific components")

    return {
        "cases": len(ids), "role_classes": len(roles), "actual_run_bindings_verified": 0,
        "independent_references_verified": 0, "study_reported_forecast_test_year": 2019,
        "evidentiary_use_by_case": {key: usabilities[row["role"]] for key, row in index.items()},
        "nominal_time_series_stability": {"stable_runs": 22, "reported_runs": 37, "duration_years": 40},
        "oisst_date_role": "analysis", "salish_documented_temperature_input": salish["temperature_input"],
        "gedi_edition_specific_input_windows": windows,
    }


def check_existing_research():
    registry = [json.loads(line) for line in fixed_file(
        "01_research/phase_05/specialist/registry.jsonl").splitlines()]
    candidates = {row["demand_id"]: row for row in registry if
                  row["demand_id"] in POLICY["existing_candidate_requirements"]}
    require(set(candidates) == set(POLICY["existing_candidate_requirements"]) and
            all(row["admission"] == "candidate_only" for row in candidates.values()),
            "existing research DREQ links")
    require(candidates["DREQ-0242"]["type_disposition"] == "split_by_observation_unit_or_evidence" and
            candidates["DREQ-0534"]["type_disposition"] == "linked_composite_if_independently_delivered",
            "preserved DREQ roles")

    old_cases = {row["id"]: row for row in artifact("negative")["fixture_checks"]["cases"]}
    failure = old_cases["N07"]
    require(failure["direct_status"] == "acquisition_failed" and
            failure["derived_status"] == "model_uncertainty" and failure["normalized_value"] is None,
            "prior 05.09 acquisition failure with model estimate")
    censor = old_cases["N09"]
    require(censor["direct_status"] == "left_censored" and censor["original_value"] == 0 and
            censor["normalized_value"] is None, "prior 05.09 original encoding and scientific role")
    return {"dreq_ids": sorted(candidates), "existing_05_09_fixture_ids_consulted": ["N07", "N09"],
            "formal_admissions": 0}


def main():
    tracker = fixed_json("TASK_TRACKER.json")
    current = next(row for row in tracker["tasks"] if row["id"] == POLICY["task"])
    require(current["status"] == "planned" and tracker["gates"]["G2"] == "open",
            "unchanged task and gate at the fixed baseline")
    receipt = {
        "baseline": BASELINE, "task": POLICY["task"], "recommendation": POLICY["recommendation"],
        "prior_evidence_witnesses_replayed": check_locators(),
        "role_verification": check_cases(), "continued_research": check_existing_research(),
        "scope_counts": POLICY["scoped_counts"],
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
