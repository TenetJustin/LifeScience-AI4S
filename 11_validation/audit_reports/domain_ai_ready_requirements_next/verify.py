#!/usr/bin/env python3
"""Exercise representative domain-by-task requirements on synthetic receipts."""

import json
from copy import deepcopy
from math import isfinite
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def has_evidence(record, names):
    return isinstance(record, dict) and all(record.get(name) not in (None, "", []) for name in names)


def domain_checks(domain, observation):
    problems = []
    if domain == "clinical_imaging":
        unit = observation.get("unit_level")
        if unit not in {"study", "image", "series", "frame"}:
            problems.append("pending_imaging_unit_level")
        elif unit in {"image", "series", "frame"} and not observation.get("native_component_key"):
            problems.append("pending_native_imaging_component")
        if observation.get("role") not in {"independent_review", "report_derived", "weak_proxy", "clinical_observation"}:
            problems.append("pending_clinical_label_role")
        if observation.get("unit_level") == "image" and observation.get("label_scope") == "study":
            if observation.get("image_specific_attribution") != "verified":
                problems.append("pending_study_label_to_image_attribution")
        if observation.get("role") == "report_derived" and observation.get("claimed_independent_ground_truth") is True:
            problems.append("block_report_proxy_as_ground_truth")
        if observation.get("label_state") in ("unknown", "uncertain", "not_mentioned", None):
            problems.append("pending_clinical_label_status")
    elif domain == "ecological_observation":
        if observation.get("role") not in {"field_observation", "map_prediction", "independent_review", "weak_proxy"}:
            problems.append("pending_ecological_source_role")
        if observation.get("role") == "map_prediction" and observation.get("claimed_independent_ground_truth") is True:
            problems.append("block_map_prediction_as_ground_truth")
        if observation.get("study_support_alignment") != "verified":
            problems.append("pending_spatial_temporal_or_legend_alignment")
        if observation.get("measurement_qc") != "reviewed_for_task":
            problems.append("pending_ecological_measurement_quality")
    elif domain == "food_nutrition":
        food_record_type = observation.get("food_record_type")
        if food_record_type == "component_value":
            problems.extend(food_component_checks(observation))
        elif food_record_type == "published_survey_aggregate":
            if not has_evidence(observation, ["survey_cycle", "population_scope", "estimand", "aggregation_unit",
                                               "survey_design_evidence", "weight_protocol_evidence"]):
                problems.append("pending_survey_estimand_design_or_scope")
            if observation.get("claimed_individual_observation") is True:
                problems.append("block_aggregate_used_as_individual_observation")
            if observation.get("publication_state") != "reportable_in_release":
                problems.append("pending_suppressed_or_unavailable_estimate")
        else:
            problems.append("pending_food_observation_model")
    elif domain == "scientific_evidence":
        if observation.get("epistemic_role") not in {"source_statement", "direct_observation", "model_inference"}:
            problems.append("pending_evidence_role")
        if observation.get("epistemic_role") == "model_inference" and observation.get("as_source_statement") is True:
            problems.append("block_inference_as_direct_evidence")
        if observation.get("editorial_status") == "retracted" and observation.get("assertion_role") == "positive_support":
            problems.append("block_retraction_as_positive_support")
        if observation.get("editorial_status_review") != "checked_at_snapshot":
            problems.append("pending_editorial_status")
    return problems


def food_component_checks(observation):
    problems = []
    basis = observation.get("mass_basis")
    portion = observation.get("portion_grams")
    if observation.get("data_type") not in {"Foundation", "Experimental", "FNDDS", "Branded", "SR Legacy"}:
        problems.append("pending_nutrition_data_type")
    if basis not in ("per_100g", "per_portion"):
        problems.append("pending_food_mass_basis")
    if basis == "per_portion" and (type(portion) not in (int, float) or not isfinite(portion) or portion <= 0
                                   or not observation.get("portion_definition_evidence")):
        problems.append("pending_portion_mass_or_definition")
    if not has_evidence(observation, ["food_id", "nutrient_id", "nutrient_unit", "value_source", "food_variant"]):
        problems.append("pending_nutrient_unit_and_source_method")
    if observation.get("quantification_state") in ("not_measured", None, "missing"):
        problems.append("pending_nutrient_observation")
    if observation.get("quantification_state") == "below_loq":
        if observation.get("normalized_quantitative_value") == 0:
            problems.append("block_below_loq_replaced_by_numeric_zero")
        else:
            problems.append("pending_censoring_treatment")
    if observation.get("same_analytical_scope") is not True:
        problems.append("pending_food_source_and_analytical_scope")
    return problems


def assess(packet, policy):
    if packet.get("scope") != policy["scope"]:
        raise ValueError("Synthetic reference dossiers are required")
    domain, task_id = packet["domain"], packet["task"]
    profile, task = policy["domains"][domain], policy["tasks"][task_id]
    edition, use = packet.get("release"), packet.get("use")
    task_scope_id = use.get("task_id") if isinstance(use, dict) else None
    reasons = []
    if not has_evidence(edition, ["asset_id", "release_id", "component_id", "source_locator"]):
        reasons.append("pending_fixed_release_and_source")
    if not has_evidence(use, ["task_id", "purpose", "principal", "environment", "recipient", "operation"]):
        reasons.append("pending_intended_operation_scope")
    elif use["operation"] != task["rights_action"]:
        reasons.append("pending_exact_operation_scope")
    expected_rights = {"release": edition, "use": use}
    rights = packet.get("rights")
    if not has_evidence(rights, ["evidence_id", "locator"]) or rights.get("scope") != expected_rights:
        reasons.append("pending_exact_edition_and_action_rights")
    elif rights.get("decision") == "denied":
        reasons.append("block_explicitly_denied_operation")
    elif rights.get("decision") != "verified_in_fixture" or rights.get("fresh") is not True:
        reasons.append("pending_fresh_reviewed_rights")

    observation = packet.get("observation")
    expected_group_axis = profile["group_axis"]
    if (domain == "food_nutrition" and isinstance(observation, dict)
            and observation.get("food_record_type") == "published_survey_aggregate"):
        expected_group_axis = profile["group_axis_for_published_survey_aggregate"]
    if task_id == "metadata_discovery":
        if packet.get("catalog_field_allowlist_audited") is not True:
            reasons.append("pending_metadata_allowlist")
    else:
        if not has_evidence(observation, profile["identity_keys"] + ["evidence_id", "source_version"]):
            reasons.append("pending_native_observation_identity")
        else:
            reasons.extend(domain_checks(domain, observation))
            if task_id == "independent_test" and observation.get("role") in ("map_prediction", "report_derived", "weak_proxy"):
                reasons.append("block_proxy_as_independent_reference")
            if (task_id == "supervised_training" and observation.get("role") in ("map_prediction", "report_derived", "weak_proxy")
                    and not packet.get("predeclared_weak_scope")):
                reasons.append("pending_weak_target_policy")
        quality = packet.get("quality")
        if not has_evidence(quality, ["metric_protocol", "evidence_id", "observation_set_id"]):
            reasons.append("pending_quality_protocol_and_evidence")
        elif (quality["observation_set_id"] != packet.get("observation_set_id") or quality.get("release") != edition
              or quality.get("task_id") != task_scope_id):
            reasons.append("pending_quality_observation_set_mismatch")
        elif quality.get("state") == "failed_declared_task_threshold":
            reasons.append("block_failed_quality_threshold")
        elif quality.get("state") != "synthetic_profile_checks_matched" or quality.get("unknown_coverage") is not False:
            reasons.append("pending_quality_and_coverage")

    if task_id in ("supervised_training", "independent_test"):
        split = packet.get("split")
        if not has_evidence(split, ["split_manifest_id", "group_axis", "observation_set_id"]):
            reasons.append("pending_scoped_split")
        elif (split["group_axis"] != expected_group_axis or split["observation_set_id"] != packet.get("observation_set_id")
              or split.get("release") != edition or split.get("task_id") != task_scope_id):
            reasons.append("pending_domain_group_scope")
        elif split.get("known_overlap") is True:
            reasons.append("block_known_split_leakage")
        elif split.get("known_overlap") is not False:
            reasons.append("pending_overlap_audit")
        if task_id == "independent_test":
            if not isinstance(split, dict) or split.get("holdout_frozen") is not True:
                reasons.append("pending_frozen_test")
            if not isinstance(split, dict) or split.get("prior_exposure") != "checked_for_declared_model_scope":
                reasons.append("pending_model_exposure")
            reference = packet.get("reference")
            if not has_evidence(reference, ["evidence_id", "observation_set_id", "reference_source_release_id"]) or (
                    reference.get("observation_set_id") != packet.get("observation_set_id")
                    or reference.get("assessment_release") != edition or reference.get("task_id") != task_scope_id
                    or reference.get("independent") is not True or reference.get("rights_verified") is not True):
                reasons.append("pending_independent_reference")
    elif task_id == "evidence_index":
        if packet.get("contains_heldout_answers") is True:
            reasons.append("block_heldout_answers_in_index")
        elif packet.get("contains_heldout_answers") is not False or not packet.get("index_snapshot"):
            reasons.append("pending_index_snapshot_and_answer_fence")

    status = task["result"]
    if any(reason.startswith("block") for reason in reasons):
        status = "blocked"
    elif reasons:
        status = "pending"
    return {
        "status": status, "reasons": sorted(reasons), "grants_actual_authorization": False,
        "proves_full_classification_coverage": False, "implies_other_task_suitability": False,
    }


def fixture(domain, task, policy):
    release = {"asset_id": f"synthetic-{domain}", "release_id": "fixture-r1",
               "component_id": "fixture-metadata", "source_locator": "synthetic/official-source"}
    use = {"task_id": f"fixture-{task}", "purpose": "candidate-review", "principal": "fixture-team",
           "environment": "fixture-environment", "recipient": "fixture-review",
           "operation": policy["tasks"][task]["rights_action"]}
    observations = {
        "clinical_imaging": {"unit_level": "study", "native_study_key": "synthetic-record",
                             "label_scope": "study", "role": "independent_review", "label_state": "resolved"},
        "ecological_observation": {"spatial_or_station_unit": "synthetic-grid-unit",
                                   "observation_window": "fixture-window", "measurement_or_class_definition": "fixture-legend",
                                   "study_support_alignment": "verified", "measurement_qc": "reviewed_for_task",
                                   "role": "field_observation"},
        "food_nutrition": {"food_record_type": "component_value", "food_id": "synthetic-food-id",
                           "nutrient_id": "synthetic-nutrient-id", "data_type": "Foundation",
                           "mass_basis": "per_100g", "nutrient_unit": "mg", "value_source": "documented-analysis",
                           "food_variant": "synthetic-food-variant", "quantification_state": "quantified",
                           "normalized_quantitative_value": 0, "same_analytical_scope": True},
        "scientific_evidence": {"claim_id": "synthetic-claim", "source_work_id": "synthetic-work",
                                "source_locator": "synthetic/primary-table", "epistemic_role": "source_statement",
                                "editorial_status_review": "checked_at_snapshot", "editorial_status": "current_in_fixture",
                                "assertion_role": "positive_support"},
    }
    selected = "synthetic-observations-1"
    return {
        "scope": policy["scope"], "domain": domain, "task": task, "release": release, "use": use,
        "rights": {"scope": {"release": deepcopy(release), "use": deepcopy(use)}, "decision": "verified_in_fixture",
                   "fresh": True, "evidence_id": "synthetic-rights-evidence", "locator": "synthetic/rights"},
        "catalog_field_allowlist_audited": True, "observation_set_id": selected,
        "observation": {**observations[domain], "evidence_id": "synthetic-source-evidence", "source_version": "synthetic-r1"},
        "quality": {"metric_protocol": "synthetic-protocol1", "evidence_id": "synthetic-quality-evidence",
                    "observation_set_id": selected, "state": "synthetic_profile_checks_matched", "unknown_coverage": False,
                    "release": deepcopy(release), "task_id": use["task_id"]},
        "reference": {"evidence_id": "synthetic-reference-evidence", "observation_set_id": selected,
                      "independent": True, "rights_verified": True, "reference_source_release_id": "synthetic-ref-r1",
                      "assessment_release": deepcopy(release), "task_id": use["task_id"]},
        "split": {"split_manifest_id": "synthetic-split-v1", "group_axis": policy["domains"][domain]["group_axis"],
                  "observation_set_id": selected, "known_overlap": False, "holdout_frozen": True,
                  "prior_exposure": "checked_for_declared_model_scope", "release": deepcopy(release),
                  "task_id": use["task_id"]},
        "index_snapshot": "synthetic-index-release", "contains_heldout_answers": False,
    }


def main():
    policy = read("requirements.json")
    receipts = read("source_receipts.json")["sources"]
    assert {ref for domain in policy["domains"].values() for ref in domain["evidence"]} == set(receipts)
    assert all(row["status"] == 200 and row["sha256"] for row in receipts.values())
    results = []

    def test(name, domain, task, status, reason=None, change=None):
        packet = fixture(domain, task, policy)
        if change:
            change(packet)
        frozen = deepcopy(packet)
        result = assess(packet, policy)
        results.append({"case": name, "result": result, "passed": (
            result["status"] == status and (reason is None or reason in result["reasons"])
            and not result["grants_actual_authorization"] and not result["proves_full_classification_coverage"]
            and packet == frozen
        )})

    for domain in policy["domains"]:
        for task, metadata in policy["tasks"].items():
            test(f"{domain}_{task}_matched_synthetic_contract", domain, task, metadata["result"])

    def observation(**values):
        return lambda packet: packet["observation"].update(values)

    def survey_aggregate(**values):
        def change(packet):
            base_observation = packet["observation"]
            packet["observation"] = {
                "evidence_id": base_observation["evidence_id"], "source_version": base_observation["source_version"],
                "food_record_type": "published_survey_aggregate", "survey_cycle": "synthetic-cycle",
                "population_scope": "synthetic-survey-population", "estimand": "synthetic-estimand",
                "aggregation_unit": "synthetic-population-stratum", "survey_design_evidence": "synthetic/design",
                "weight_protocol_evidence": "synthetic/weights", "publication_state": "reportable_in_release", **values,
            }
            packet["split"]["group_axis"] = policy["domains"]["food_nutrition"]["group_axis_for_published_survey_aggregate"]
        return change

    med, eco, food, sci = policy["domains"]
    training, testing, index = "supervised_training", "independent_test", "evidence_index"
    ready = "candidate_for_scientific_and_rights_review"
    test("clinical_catalog_missing_patient_level_evidence_can_still_be_catalogued", med, "metadata_discovery",
         "candidate_catalog_metadata", change=lambda packet: packet.pop("observation"))
    test("study_level_report_cannot_label_every_image", med, training, "pending",
         "pending_study_label_to_image_attribution", observation(unit_level="image", native_component_key="synthetic-image"))
    test("image_level_target_requires_own_identity", med, training, "pending", "pending_native_imaging_component",
         observation(unit_level="image", label_scope="image"))
    test("report_derived_label_not_independent_diagnostic_truth", med, testing, "blocked",
         "block_proxy_as_independent_reference", observation(role="report_derived"))
    test("public_listing_rights_do_not_transfer_to_train", med, training, "pending",
         "pending_exact_edition_and_action_rights", lambda packet: packet["rights"]["scope"]["use"].update(operation="publish_metadata"))
    test("earth_observation_unknown_coverage_kept_pending", eco, training, "pending",
         "pending_quality_and_coverage", lambda packet: packet["quality"].update(unknown_coverage=True))
    test("worldcover_model_output_does_not_supply_independent_test_truth", eco, testing, "blocked",
         "block_proxy_as_independent_reference", observation(role="map_prediction"))
    test("earth_observation_release_support_or_time_unverified", eco, testing, "pending",
         "pending_spatial_temporal_or_legend_alignment", observation(study_support_alignment="unknown"))
    test("same_source_across_partition_blocks", eco, testing, "blocked", "block_known_split_leakage",
         lambda packet: packet["split"].update(known_overlap=True))
    test("rights_for_different_release_do_not_cover_reference", eco, testing, "pending",
         "pending_exact_edition_and_action_rights",
         lambda packet: packet["rights"]["scope"]["release"].update(release_id="other-release"))
    test("nutrition_portion_requires_a_gram_basis_and_definition", food, training, "pending",
         "pending_portion_mass_or_definition", observation(mass_basis="per_portion"))
    test("nutrition_zero_grams_cannot_define_a_portion", food, training, "pending",
         "pending_portion_mass_or_definition", observation(mass_basis="per_portion", portion_grams=0,
                                                           portion_definition_evidence="synthetic/portion-table"))
    test("nutrition_portion_documented_in_scope", food, training, ready,
         change=observation(mass_basis="per_portion", portion_grams=65, portion_definition_evidence="synthetic/portion-table"))
    test("nutrition_below_loq_is_not_numeric_zero", food, training, "blocked",
         "block_below_loq_replaced_by_numeric_zero", observation(quantification_state="below_loq", raw_component_value=0,
                                                                  loq_value=0.03))
    test("nutrition_preserved_raw_zero_and_loq_do_not_get_false_normalized_zero", food, training, "pending",
         "pending_censoring_treatment", observation(quantification_state="below_loq", raw_component_value=0,
                                                   loq_value=0.03, normalized_quantitative_value=None))
    test("different_food_analysis_profiles_not_merged_without_check", food, testing, "pending",
         "pending_food_source_and_analytical_scope", observation(same_analytical_scope=False))
    test("food_unreviewed_test_group_policy_does_not_borrow_medical_split", food, testing, "pending",
         "pending_domain_group_scope", lambda packet: packet["split"].update(group_axis="case_or_subject"))
    test("nutrition_survey_aggregate_preserves_estimand_and_scope", food, testing, ready, change=survey_aggregate())
    test("nutrition_survey_aggregate_not_individual_observation", food, testing, "blocked",
         "block_aggregate_used_as_individual_observation", survey_aggregate(claimed_individual_observation=True))
    test("nutrition_survey_weight_policy_not_verified", food, training, "pending",
         "pending_survey_estimand_design_or_scope", survey_aggregate(weight_protocol_evidence=None))
    test("nutrition_suppressed_survey_cell_stays_pending", food, training, "pending",
         "pending_suppressed_or_unavailable_estimate", survey_aggregate(publication_state="suppressed"))
    test("scientific_inference_cannot_be_relabelled_as_primary_fact", sci, index, "blocked",
         "block_inference_as_direct_evidence", observation(epistemic_role="model_inference", as_source_statement=True))
    test("withdrawn_article_not_positive_evidence", sci, index, "blocked",
         "block_retraction_as_positive_support", observation(editorial_status="retracted"))
    test("scientific_index_must_hold_answers_out", sci, index, "blocked", "block_heldout_answers_in_index",
         lambda packet: packet.update(contains_heldout_answers=True))
    test("scientific_prior_model_exposure_still_unknown", sci, testing, "pending", "pending_model_exposure",
         lambda packet: packet["split"].update(prior_exposure="unknown"))
    test("same_observation_set_id_does_not_reuse_other_edition_quality", eco, testing, "pending",
         "pending_quality_observation_set_mismatch",
         lambda packet: packet["quality"]["release"].update(release_id="synthetic-older"))
    test("independent_label_proof_cannot_be_borrowed_from_other_task", med, testing, "pending",
         "pending_independent_reference", lambda packet: packet["reference"].update(task_id="another-fixed-task"))
    test("scientific_evidence_without_epistemic_role_stays_pending", sci, index, "pending",
         "pending_evidence_role", observation(epistemic_role=None))
    test("scientific_metadata_rights_do_not_transfer_to_index", sci, index, "pending",
         "pending_exact_edition_and_action_rights", lambda packet: packet["rights"]["scope"]["use"].update(operation="publish_metadata"))
    test("missing_use_scope_remains_pending", med, testing, "pending", "pending_intended_operation_scope",
         lambda packet: packet.pop("use"))
    passed = sum(row["passed"] for row in results)
    print(json.dumps({
        "base": policy["base"], "scope": policy["scope"], "official_sources_verified": len(receipts),
        "representative_domains": len(policy["domains"]), "declared_task_profiles": len(policy["tasks"]),
        "passed": passed, "total": len(results), "cases": results,
        "real_scientific_assets_read": 0, "real_data_processing_or_model_runs": 0, "g2": "open", "g3": "open",
    }, ensure_ascii=False, indent=2))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
