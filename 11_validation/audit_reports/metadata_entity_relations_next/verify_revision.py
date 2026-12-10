#!/usr/bin/env python3
"""Check the revised M1 relation rules and their abstention cases."""

from copy import deepcopy

from verify import HERE, M1Validator, original, point, run_synthetic, synthetic


ASSAY_CONFLICT = ("/records/relationship/1/context/experiment_id", "experiment_reference_conflict")
MODEL_CONFLICT = ("/records/relationship/2/context/model_id", "prediction_model_conflict")


def saved_regression(validator, version, guards):
    replay = run_synthetic(validator, version)
    for row in replay:
        expected = row["expected_current_diagnostics"]
        if guards and row["case"] == "experiment_endpoint_disagrees_with_experiment_context":
            expected = [ASSAY_CONFLICT[1]]
        row["expected_diagnostics_after_revision"] = expected
        row["matches_revision_expectation"] = row["actual_diagnostics"] == expected
    return replay


def explicit_prediction_cases(validator):
    base = synthetic("0.2.0-m1")
    base["records"]["dataset"][1]["content"] = {"origin_types": ["ai_prediction"]}
    results = []

    def run(case, expected=(), mutate=None):
        record = deepcopy(base)
        if mutate:
            mutate(record["records"])
        diagnostics = validator.validate(record)
        new_codes = [issue for issue in diagnostics if issue["code"] in {ASSAY_CONFLICT[1], MODEL_CONFLICT[1]}]
        actual = sorted((issue["location"], issue["code"]) for issue in new_codes)
        results.append({
            "case": case, "expected": expected, "observed": actual, "all_issue_codes": sorted({
                issue["code"] for issue in diagnostics
            }), "passed": list(expected) == actual,
        })

    def model_inputs(records, *models):
        records["provenance"][0]["inputs"] = [point("dataset", "counted-observations")] + [
            point("scientific_entity", model) for model in models
        ]

    def second_generator(records, models):
        activity = deepcopy(records["provenance"][0])
        activity["id"] = "other-prediction-generation"
        activity["inputs"] = [point("scientific_entity", model) for model in models]
        if not activity["inputs"]:
            activity.pop("inputs")
        records["provenance"].append(activity)
        edge = deepcopy(records["relationship"][3])
        edge["id"] = "other-prediction-output-edge"
        edge["object"]["record_id"] = activity["id"]
        records["relationship"].append(edge)

    def mismatching_model(records):
        model_inputs(records, "model-two")

    def same_and_other_model(records):
        model_inputs(records, "model-two", "model-one")

    def second_matching_activity(records):
        mismatching_model(records)
        second_generator(records, ["model-one"])

    def second_undetermined_activity(records):
        mismatching_model(records)
        second_generator(records, [])

    def second_mismatching_activity(records):
        mismatching_model(records)
        second_generator(records, ["model-two"])

    def mixed_asset(records):
        mismatching_model(records)
        records["dataset"][1]["content"]["origin_types"].append("experimental_observation")

    def unknown_asset_origin(records):
        mismatching_model(records)
        records["dataset"][1].pop("content")

    def no_explicit_generation_edge(records):
        mismatching_model(records)
        records["relationship"].pop()

    def activity_not_producing_dataset(records):
        mismatching_model(records)
        records["provenance"][0]["outputs"] = [point("scientific_entity", "model-one")]

    def noncomputational_generator(records):
        mismatching_model(records)
        records["provenance"][0]["activity_kind"] = "curation"

    def generator_input_unresolved(records):
        model_inputs(records, "model-two", "model-not-registered")

    def qualified_experiment_context(records):
        records["relationship"][1]["context"]["sample_id"] = "specimen-one"

    def sample_context_only(records):
        qualified_experiment_context(records)
        records["relationship"][1]["context"].pop("experiment_id")

    def causal_with_other_experiment(records):
        edge = records["relationship"][1]
        edge.update(predicate="causes", epistemic_type="causal_assertion")
        edge["context"]["experiment_id"] = "assay-two"

    run("explicit_prediction_with_matching_model")
    run("explicit_prediction_lists_only_other_model", (MODEL_CONFLICT,), mismatching_model)
    run("explicit_prediction_with_multiple_matching_and_other_inputs", mutate=same_and_other_model)
    run("explicit_prediction_with_second_matching_generator", mutate=second_matching_activity)
    run("explicit_prediction_with_second_undetermined_generator", mutate=second_undetermined_activity)
    run("explicit_prediction_with_all_generators_listing_other_models", (MODEL_CONFLICT,), second_mismatching_activity)
    run("explicit_prediction_without_typed_model_inputs", mutate=lambda records: model_inputs(records))
    run("mixed_asset_does_not_assert_only_prediction_output", mutate=mixed_asset)
    run("unknown_asset_origin_keeps_model_binding_undetermined", mutate=unknown_asset_origin)
    run("no_explicit_generation_edge", mutate=no_explicit_generation_edge)
    run("explicit_generator_must_list_the_dataset_as_output", mutate=activity_not_producing_dataset)
    run("curation_activity_does_not_prove_prediction_production", mutate=noncomputational_generator)
    run("unresolved_input_keeps_model_binding_undetermined", mutate=generator_input_unresolved)
    run("matching_experiment_with_separate_valid_sample_context", mutate=qualified_experiment_context)
    run("sample_context_without_explicit_experiment", mutate=sample_context_only)
    run("causal_claim_can_distinguish_target_and_context", mutate=causal_with_other_experiment)
    existing_codes = {
        "explicit_generator_must_list_the_dataset_as_output": ["generation_link"],
        "unresolved_input_keeps_model_binding_undetermined": ["reference"],
    }
    for row in results:
        expected_all = existing_codes.get(row["case"], [code for _, code in row["expected"]])
        row["passed"] &= row["all_issue_codes"] == expected_all
    return results


def main():
    baseline = original.load_json(HERE / "relation_rules.json")["baseline"]
    validators = {
        "0.1.0": original.BundleValidator(original.ROOT),
        "0.2.0-m1": M1Validator(),
    }
    old_cases = {
        version: saved_regression(validator, version, guards=version != "0.1.0")
        for version, validator in validators.items()
    }
    new_cases = explicit_prediction_cases(validators["0.2.0-m1"])
    scores = {
        version: {"verified": sum(row["matches_revision_expectation"] for row in rows), "total": len(rows)}
        for version, rows in old_cases.items()
    }
    scores["revision_scope"] = {"verified": sum(row["passed"] for row in new_cases), "total": len(new_cases)}
    print(original.json_text({
        "baseline": baseline, "scope": "synthetic_metadata_consistency_only", "scores": scores,
        "historical_replay": old_cases, "revision_cases": new_cases,
        "unresolved": "qualified actual training and evaluation run inputs", "g2": "open", "g3": "open",
    }), end="")
    return 0 if all(result["verified"] == result["total"] for result in scores.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
