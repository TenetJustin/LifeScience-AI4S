#!/usr/bin/env python3
"""Validate a candidate label dossier on synthetic records only."""

import importlib.util
import json
from copy import deepcopy
from pathlib import Path


HERE = Path(__file__).resolve().parent
LEAKAGE = HERE.parent / "ai_leakage_research_next/verify.py"
SPEC = importlib.util.spec_from_file_location("phase12_leakage", LEAKAGE)
leakage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(leakage)
CONFIRMED_LEAKAGE = {
    "same_observation_group_across_splits", "identical_observation_content_across_splits",
    "feature_known_only_after_prediction", "fitted_transform_used_non_training_records", "test_reuse_for_selection",
}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def subject_checks(dossier, settings):
    label = dossier["label"]
    wanted = dossier.get("expected_subject")
    labeled = label.get("subject")
    required = settings["subject_keys"]
    if not wanted or not labeled or not all(key in wanted and wanted[key] is not None and key in labeled
                                            and labeled[key] is not None for key in required):
        return "pending_subject_identity"
    if any(wanted[key] != labeled[key] for key in required) or dossier["asset_release"] != label.get("asset_release"):
        return "reject_subject_or_release_mismatch"
    return "matched"


def reviewer_checks(label, dossier):
    protocol = dossier.get("annotator_protocol")
    if not isinstance(protocol, dict) or type(protocol.get("required_distinct_reviewers")) is not int:
        return "pending_reviewer_protocol"
    required = protocol["required_distinct_reviewers"]
    if required < 1:
        return "pending_independence_protocol"
    reviewers = label.get("reviewers", [])
    identities = {item["reviewer_id"] for item in reviewers if item.get("reviewer_id")
                  and item.get("independent") is True and item.get("value") is not None}
    if sum(item.get("reviewer_id") in identities for item in reviewers) != len(identities):
        return "pending_nonunique_first_annotations"
    if len(identities) < required:
        return "pending_distinct_reviewer_evidence"
    votes = {item["value"] for item in reviewers if item.get("reviewer_id") in identities}
    if votes == {label["value"]}:
        return "matched"
    adjudication = label.get("adjudication")
    if (not isinstance(adjudication, dict) or not adjudication.get("source_locator")
            or not adjudication.get("reviewer_id") or adjudication["reviewer_id"] in identities
            or adjudication.get("independent") is not True or adjudication.get("value") != label["value"]):
        return "pending_unresolved_annotation_disagreement"
    return "matched"


def profile_checks(profile, label):
    if profile == "clinical_segmentation":
        algorithm = label.get("algorithm_type")
        if algorithm not in {"MANUAL", "SEMIAUTOMATIC", "AUTOMATIC"}:
            return "pending_dicom_label_origin"
        if algorithm == "AUTOMATIC" and label["role"] in {"adjudicated_reference", "observed_reference"}:
            return "reject_automatic_label_as_reference"
        if algorithm in {"AUTOMATIC", "SEMIAUTOMATIC"} and not label.get("algorithm_version"):
            return "pending_segmentation_software_provenance"
        if label.get("geometry_alignment") != "verified_for_declared_sampling":
            return "pending_segmentation_geometry_alignment"
    if profile == "ecological_map":
        if label.get("map_derived_reference") is True and label["role"] in {"adjudicated_reference", "observed_reference"}:
            return "reject_map_prediction_as_independent_reference"
        if label.get("spatiotemporal_alignment") != "verified":
            return "pending_ecological_alignment"
    if profile == "ecological_station_day":
        if label["value"] == -9999 or label.get("qa_flag") is None:
            return "pending_missing_observation_or_quality_flag"
        if label["qa_flag"] != "":
            return "pending_flagged_observation_review"
        if label.get("unit") != "tenths_celsius":
            return "reject_station_measurement_unit_mismatch"
    if profile == "scientific_item_rubric" and not label.get("rubric_evidence_locator"):
        return "pending_benchmark_rubric_source"
    return "matched"


def assess(dossier, policy):
    label = dossier["label"]
    profile = dossier["profile"]
    role = label.get("role")
    phase = dossier["purpose"]
    reasons = []
    if dossier.get("rights") != {"purpose": phase, "asset_release": dossier["asset_release"], "state": "verified_in_fixture"}:
        reasons.append("pending_scoped_rights")
    subject = subject_checks(dossier, policy["groups"][profile])
    if subject != "matched":
        reasons.append(subject)
    if not label.get("source_version") or not label.get("source_locator") or not label.get("label_protocol_version"):
        reasons.append("pending_label_provenance")
    if label.get("noise_review_state") != "documented_for_declared_scope":
        reasons.append("pending_label_noise_review")
    if role not in policy["reference_roles"] + policy["training_only_roles"]:
        reasons.append("pending_label_role")
    if label.get("state") != "resolved" or label.get("value") is None:
        reasons.append("pending_label_value")
    if not reasons:
        profile_status = profile_checks(profile, label)
        if profile_status != "matched":
            reasons.append(profile_status)
        if role == "adjudicated_reference":
            human_status = reviewer_checks(label, dossier)
            if human_status != "matched":
                reasons.append(human_status)
        if role == "observed_reference" and not label.get("observation_method_verified"):
            reasons.append("pending_measurement_method_or_noise")

    flags = []
    if phase == "formal_test":
        if role in policy["training_only_roles"]:
            reasons.append("reject_weak_or_model_label_as_formal_reference")
        if label.get("source_independence") == "known_overlap":
            reasons.append("reject_reference_source_overlap")
        elif label.get("source_independence") != "audited_for_declared_scope" or not label.get("independence_evidence_locator"):
            reasons.append("pending_reference_source_independence")
        if dossier.get("test_protocol_locked") is not True or not dossier.get("test_protocol_release"):
            reasons.append("pending_fixed_test_protocol")
        if not dossier.get("leakage_record"):
            reasons.append("pending_audited_split_lineage")
        else:
            flags = leakage.scan(dossier["leakage_record"])["flags"]
            if CONFIRMED_LEAKAGE.intersection(flags):
                reasons.append("reject_confirmed_split_or_exposure_leakage")
            if set(flags) - CONFIRMED_LEAKAGE:
                reasons.append("pending_unresolved_split_or_exposure_risk")
    elif phase == "training":
        if role in policy["training_only_roles"] and dossier.get("weak_target_strategy_predeclared") is not True:
            reasons.append("pending_explicit_weak_supervision_strategy")
    else:
        raise ValueError("Expected a declared training or formal testing purpose")

    status = "candidate_for_scoped_review"
    if any(reason.startswith("reject") for reason in reasons):
        status = "excluded_for_requested_use"
    elif reasons:
        status = "pending"
    return {
        "status": status, "reasons": sorted(reasons), "upstream_12_09_flags": flags,
        "label_role": role, "full_independence_claimed": False, "grants_actual_training_or_test": False,
    }


def fixture(profile, purpose="formal_test"):
    subjects = {
        "clinical_segmentation": {"image_instance": "synthetic-image", "frame": 1,
                                  "coordinate_reference": "synthetic-frame-space", "segment_id": "region-1"},
        "ecological_map": {"grid_cell": "synthetic-cell", "spatial_support": "synthetic-square",
                           "reference_date": "2021-07", "legend_version": "synthetic-legend-1"},
        "ecological_station_day": {"station_id": "synthetic-station", "date": "2024-02-29",
                                   "phenomenon": "TMAX", "source_edition": "synthetic-weather-release"},
        "scientific_item_rubric": {"item_id": "synthetic-item", "question_version": "q1",
                                  "rubric_version": "r2", "source_family": "synthetic-document-1"},
    }
    subject = subjects[profile]
    station = profile == "ecological_station_day"
    value = 0 if station else "synthetic-class-1"
    train = {"group": "synthetic-train-group", "observation_digest": "synthetic-train-observation",
             "split": "train", "feature_available_tick": 3, "target_tick": 4}
    test = {"group": "synthetic-test-group", "observation_digest": "synthetic-test-observation",
            "split": "test", "feature_available_tick": 6, "target_tick": 7}
    return {
        "profile": profile, "purpose": purpose, "asset_release": "fixture-version",
        "rights": {"purpose": purpose, "asset_release": "fixture-version", "state": "verified_in_fixture"},
        "expected_subject": subject, "test_protocol_locked": True, "test_protocol_release": "synthetic-test-protocol-1",
        "annotator_protocol": {"required_distinct_reviewers": 2},
        "label": {
            "subject": deepcopy(subject), "asset_release": "fixture-version", "state": "resolved", "value": value,
            "role": "observed_reference" if station else "adjudicated_reference",
            "source_version": "fixture-source-release", "source_locator": "fixture/label/1",
            "label_protocol_version": "fixture-protocol-release", "source_independence": "audited_for_declared_scope",
            "noise_review_state": "documented_for_declared_scope", "independence_evidence_locator": "fixture/independence/1",
            "algorithm_type": "MANUAL", "geometry_alignment": "verified_for_declared_sampling",
            "spatiotemporal_alignment": "verified",
            "observation_method_verified": True, "qa_flag": "", "unit": "tenths_celsius",
            "rubric_evidence_locator": "fixture/rubric/1",
            "reviewers": [{"reviewer_id": f"synthetic-{index}", "independent": True, "value": value}
                          for index in (1, 2)],
        },
        "leakage_record": {
            "records": [train, test], "preprocessing_fit_splits": ["train"],
            "model_training_inventory": "version_and_audited_documents_bound",
        },
    }


def agreement_summary(planned_pair_labels):
    pairs = [pair for pair in planned_pair_labels if len(pair) == 2 and None not in pair]
    matched = sum(left == right for left, right in pairs)
    return {"planned_units": len(planned_pair_labels), "observed_distinct_reviewer_pairs": len(pairs),
            "exact_agreements": matched, "unresolved_units": len(planned_pair_labels) - len(pairs),
            "synthetic_observed_agreement_proportion": matched / len(pairs) if pairs else None}


def main():
    policy = read("label_policy.json")
    sources = read("source_receipts.json")["sources"]
    assert {key for item in policy["groups"].values() for key in item["evidence"]} <= set(sources)
    assert all(source["status"] == 200 and source["sha256"] for source in sources.values())
    cases = []

    def run(case, profile, status, reason=None, change=None, purpose="formal_test"):
        dossier = fixture(profile, purpose)
        if change:
            change(dossier)
        found = assess(dossier, policy)
        cases.append({"case": case, "result": found, "passed": found["status"] == status
                      and (reason is None or reason in found["reasons"])
                      and not found["full_independence_claimed"] and not found["grants_actual_training_or_test"]})

    def update_label(**values):
        return lambda dossier: dossier["label"].update(values)

    def weak(dossier):
        dossier["label"].update(role="weak_proxy")
        dossier["weak_target_strategy_predeclared"] = True

    def inconsistent(dossier):
        dossier["label"]["reviewers"][1]["value"] = "synthetic-class-2"

    def adjudicated(dossier):
        inconsistent(dossier)
        dossier["label"]["adjudication"] = {
            "reviewer_id": "synthetic-third-reviewer", "independent": True,
            "value": dossier["label"]["value"], "source_locator": "fixture/adjudication",
        }

    def overlap(dossier):
        records = dossier["leakage_record"]["records"]
        records[1]["group"] = records[0]["group"]

    def mislabeled_scope(dossier, key, value):
        dossier["label"]["subject"][key] = value

    clinical = "clinical_segmentation"
    geo = "ecological_map"
    station = "ecological_station_day"
    scientific = "scientific_item_rubric"
    candidate = "candidate_for_scoped_review"
    excluded = "excluded_for_requested_use"
    run("clinical_manual_reference_scoped", clinical, candidate)
    run("image_frame_mismatch", clinical, excluded, "reject_subject_or_release_mismatch",
        lambda dossier: mislabeled_scope(dossier, "frame", 2))
    run("coordinate_frame_mismatch", clinical, excluded, "reject_subject_or_release_mismatch",
        lambda dossier: mislabeled_scope(dossier, "coordinate_reference", "different-frame"))
    run("same_coordinate_id_does_not_establish_sampling_alignment", clinical, "pending",
        "pending_segmentation_geometry_alignment", update_label(geometry_alignment="unknown"))
    run("auto_mask_cannot_be_gold_reference", clinical, excluded, "reject_automatic_label_as_reference",
        update_label(algorithm_type="AUTOMATIC"))
    run("assisted_annotations_need_software_provenance", clinical, "pending",
        "pending_segmentation_software_provenance", update_label(algorithm_type="SEMIAUTOMATIC"))
    run("same_person_does_not_supply_another_first_annotation", clinical, "pending",
        "pending_nonunique_first_annotations",
        lambda dossier: dossier["label"]["reviewers"].append(deepcopy(dossier["label"]["reviewers"][0])))
    run("rater_disagreement_needs_adjudication", clinical, "pending", "pending_unresolved_annotation_disagreement", inconsistent)
    run("distinct_source_supported_adjudication_retains_label", clinical, candidate, change=adjudicated)
    run("missing_label_stays_pending", clinical, "pending", "pending_label_value", update_label(state="unknown", value=None))
    run("map_reference_scoped", geo, candidate)
    run("same_map_cannot_generate_its_own_gold_label", geo, excluded, "reject_map_prediction_as_independent_reference",
        update_label(map_derived_reference=True))
    run("map_time_or_alignment_unverified", geo, "pending", "pending_ecological_alignment",
        update_label(spatiotemporal_alignment="unknown"))
    run("ecological_legend_mismatch", geo, excluded, "reject_subject_or_release_mismatch",
        lambda dossier: mislabeled_scope(dossier, "legend_version", "other-legend"))
    run("training_only_weak_label_needs_explicit_plan", geo, "pending", "pending_explicit_weak_supervision_strategy",
        update_label(role="weak_proxy"), purpose="training")
    run("predeclared_weak_label_candidate_for_training_only", geo, candidate, change=weak, purpose="training")
    run("training_strategy_does_not_make_weak_label_formal_gold", geo, excluded, "reject_weak_or_model_label_as_formal_reference", weak)
    run("valid_zero_station_label", station, candidate)
    run("station_sentinel_not_a_truth_value", station, "pending", "pending_missing_observation_or_quality_flag",
        update_label(value=-9999))
    run("station_qa_flag_held_for_review", station, "pending", "pending_flagged_observation_review", update_label(qa_flag="K"))
    run("unstudied_label_noise_remains_pending", station, "pending", "pending_label_noise_review",
        update_label(noise_review_state=None))
    run("benchmark_rubric_scoped", scientific, candidate)
    run("rubric_version_change_is_rejected", scientific, excluded, "reject_subject_or_release_mismatch",
        lambda dossier: mislabeled_scope(dossier, "rubric_version", "fixture-other"))
    run("source_family_spans_splits", scientific, excluded, "reject_confirmed_split_or_exposure_leakage", overlap)
    run("unknown_prior_model_exposure_is_pending", scientific, "pending", "pending_unresolved_split_or_exposure_risk",
        lambda dossier: dossier["leakage_record"].update(model_training_inventory="unknown"))
    run("known_label_reference_source_overlap_is_rejected", scientific, excluded, "reject_reference_source_overlap",
        update_label(source_independence="known_overlap"))
    run("unlocated_independence_proof_stays_pending", scientific, "pending", "pending_reference_source_independence",
        update_label(independence_evidence_locator=None))
    run("test_reused_for_selection_is_excluded", scientific, excluded, "reject_confirmed_split_or_exposure_leakage",
        lambda dossier: dossier["leakage_record"].update(test_used_for_model_selection=True))
    run("benchmark_rubric_lacks_raw_locator", scientific, "pending", "pending_benchmark_rubric_source",
        update_label(rubric_evidence_locator=None))
    run("training_authorization_does_not_cover_testing", scientific, "pending", "pending_scoped_rights",
        lambda dossier: dossier["rights"].update(purpose="training"))
    agreement = agreement_summary([("A", "A"), ("A", "B"), ("B", None)])
    assert agreement == {"planned_units": 3, "observed_distinct_reviewer_pairs": 2, "exact_agreements": 1,
                         "unresolved_units": 1, "synthetic_observed_agreement_proportion": 0.5}
    inherited = leakage.run_checks()
    passed = sum(item["passed"] for item in cases)
    print(json.dumps({
        "base": policy["base"], "scope": policy["scope"], "official_sources_verified": len(sources),
        "passed": passed, "total": len(cases), "cases": cases, "synthetic_reviewer_agreement": agreement,
        "inherited_12_09_synthetic_cases": inherited["synthetic_checks"],
        "real_payloads_read": 0, "actual_training_or_evaluation_runs": 0, "g2": "open", "g3": "open",
    }, indent=2))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
