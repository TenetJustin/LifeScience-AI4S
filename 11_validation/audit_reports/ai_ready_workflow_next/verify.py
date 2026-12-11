#!/usr/bin/env python3
"""Verify paused and complete design paths with synthetic evidence packets."""

import hashlib
import json
from copy import deepcopy

from workflow import AUDITS, HERE, LABELS, audit, digest, load_check, normalize, read


QUALITY = load_check("quality_reporting_next", "report.py")
RECORDS = load_check("record_quality_design_next")
RELEASE = load_check("release_delta_design_next")


def quality_proof(packet):
    """Build an inherited report for this fixture's own normalized rows and file inventory."""
    source = read(AUDITS / "quality_reporting_next/sample_packet.json")
    policy = read(AUDITS / "quality_reporting_next/report_policy.json")
    normalized = normalize(packet, {}, {})
    selected = [row for row in normalized["normalized"] if row["selected"]]
    numeric_records = [{
        "plot": row["observation_id"], "visit": "fixture-visit", "replicate": "fixture-1",
        "value": row["canonical_value"], "unit": "celsius",
    } for row in selected]
    tabular_policy = {
        "key": ["plot", "visit", "replicate"], "null_keys": [],
        "fields": {"value": {"unit_field": "unit", "unit": "celsius", "null_codes": {}}},
    }
    snapshot = packet["snapshot"]
    target = {"asset_id": snapshot["asset"], "release_id": snapshot["release"], "files": {
        file["id"]: {"bytes": file["observed_bytes"], "sha256": file["observed_sha256"]}
        for file in snapshot["files"]
    }}
    prior = {"asset_id": snapshot["asset"], "release_id": "fixture-previous-r0", "files": {}}
    staged = RELEASE.stage_update(prior, target, {
        "asset_id": snapshot["asset"], "base_release": prior["release_id"], "target_release": snapshot["release"],
        "base_manifest_sha256": RELEASE.manifest_sha256(prior), "target_manifest_sha256": RELEASE.manifest_sha256(target),
        "predecessor_evidence_verified": True,
        "operations": {"add": sorted(target["files"]), "remove": [], "replace": []},
    })
    native = {
        "records": {"expected_rows": len(selected), "inspected_rows": len(selected),
                    "findings": RECORDS.inspect_rows(numeric_records, tabular_policy)},
        "files": {"expected_file_ids": list(target["files"]), "receipts": [{
            "file_id": file["id"], "asset_id": snapshot["asset"], "release_id": snapshot["release"],
            "status": "verified_byte_match", "observed_bytes": file["observed_bytes"], "observed_sha256": file["observed_sha256"],
        } for file in snapshot["files"]]},
        "version": {**staged, "target_file_ids": list(target["files"]),
                    "target_manifest_sha256": RELEASE.manifest_sha256(target)},
    }
    for key, values in native.items():
        source["observations"][key].update(native_result=values, native_sha256=QUALITY.digest(values))
    report = QUALITY.checks(source, policy)
    return {**report, "normalization_sha256": digest(normalized["normalized"]),
            "eligible_observation_ids": normalized["eligible_observation_ids"]}


def fixture(kind, policy):
    scope = {
        "asset": "synthetic-forest-counts", "release": "r1", "component": "count-table",
        "purpose": "synthetic-review", "actor": "synthetic-operator", "environment": "synthetic-work-area",
        "recipient": "synthetic-reviewer-group",
    }
    clock = "2026-12-10T09:00:00+00:00"
    access = read(AUDITS / "compliance_checklist_next/checklist.json")
    profile = policy["profiles"][kind]
    lookup = {
        action: [{
            "check": item, "scope": {**scope, "action": action}, "status": "verified_conditions_met",
            "evidence_id": f"synthetic-{item}", "locator": "fixture/rights",
            "reviewer_id": "synthetic-rights-reviewer", "reviewed_at": "2026-12-09T00:00:00+00:00",
            "validity": "fixed_until", "valid_until": "2026-12-11T00:00:00+00:00",
        } for item in access["checklists"][action]]
        for action in profile["rights_actions"]
    }
    source_bytes = b"2026-01-03,250\n2026-01-10,0\n2026-01-21,100\n2026-01-22,-9999\n"
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    snapshot = {
        "asset": scope["asset"], "release": scope["release"], "lifecycle": "checked_current_scope",
        "evidence_id": "synthetic-source-receipt", "files": [{"id": "synthetic-time-table",
            "expected_sha256": source_sha, "observed_sha256": source_sha,
            "expected_bytes": len(source_bytes), "observed_bytes": len(source_bytes)}],
    }
    labels = LABELS.fixture("ecological_station_day")
    labels["asset_release"] = labels["label"]["asset_release"] = labels["rights"]["asset_release"] = scope["release"]
    task = {
        "release": scope["release"], "label_dossier": labels,
        "pair": {
            "relationship": "aligned_ecological_patch", "versions_resolved": True,
            "native_keys_or_authority_crosswalk": True, "same_scientific_unit": True,
            "time_delta": 1, "time_tolerance": 2, "frame_or_verified_transform": True,
            "same_measure_property": True, "units_match_or_conversion_verified": True,
        },
        "horizon_ticks": 2, "observed_target_verified": True,
        "held_out_answer_in_corpus": False, "document_family_reviewed": True, "citation_support_verified": True,
    }
    values = [250, 0, 100]
    splits = [{"id": f"obs-{index}", "split": part, "subject": f"same-generation-plot-{index}",
               "source_observation": f"native-observation-{index}", "scene_block": f"site-block-{index}",
               "document_family": f"synthetic-doc-{index}", "start_tick": index * 10, "end_tick": index * 10 + 2,
               "target_tick": index * 10, "feature_available_tick": index * 10 - 1,
               "observation_digest": digest({"locator": f"fixture/record/{index}", "raw_value": value})}
              for index, (part, value) in enumerate(zip(("train", "validation", "test"), values), 1)]
    observations = [{
        "observation_id": row["id"], "raw_value": value, "raw_unit": "tenths_celsius",
        "native_file_id": snapshot["files"][0]["id"], "source_locator": f"fixture/record/{index}",
    } for index, (row, value) in enumerate(zip(splits, values), 1)]
    leakage = {"records": [{
        **{key: row[key] for key in ("id", "split", "source_observation", "observation_digest",
                                    "target_tick", "feature_available_tick")},
        "group": row[profile["leakage_group_axis"]],
    } for row in splits], "preprocessing_fit_splits": ["train"],
        "model_training_inventory": "version_and_audited_documents_bound"}
    prepare = {
        "split_sha256": digest(splits), "code_commit": "synthetic-code-version", "config_sha256": digest("fixture config"),
        "environment_lock": "synthetic dependency specification",
        "fitting": "fitted" if kind in {"supervised", "forecast"} else "stateless",
        "fit_record_ids": ["obs-1"] if kind in {"supervised", "forecast"} else [],
    }
    manifest = {
        "source_snapshot_sha256": digest(snapshot), "split_sha256": digest(splits),
        "preparation_definition_sha256": digest(prepare), "embedded_holdout_answers": False,
        "entries": {key: digest(f"synthetic index receipt {key}") for key in
                    ("data_dictionary", "record_manifest", "split_manifest", "quality_report", "readme")},
    }
    packet = {
        "scope_kind": policy["scope"], "scope": scope, "profile": kind, "as_of": clock, "rights_receipts": lookup,
        "additional_rights": {"scope": {**scope, "action": "index_or_embed"},
                              "evidence_id": "synthetic-scope-proof", "verified": True, "as_of": clock},
        "snapshot": snapshot, "normalization": {"needs_fitting": False, "unit_rule": "published_fixture_tenths_celsius"},
        "rows": observations, "task": task,
        "split_rows": splits, "leakage_record": leakage, "preparation_plan": prepare, "package": manifest,
        "review_receipt": {"manifest_sha256": digest(manifest), "reviewer": "synthetic-independent-reviewer",
                           "replay_verified": True, "evidence_id": "synthetic-independent-replay"},
    }
    packet["quality_report"] = quality_proof(packet)
    return packet


def main():
    policy = read(HERE / "workflow_policy.json")
    sources = read(HERE / "source_receipts.json")["sources"]
    assert set(sources) == set(policy["reference_formats"]) and all(source["status"] == 200 for source in sources.values())
    cases = []

    def actual_future_feature(packet):
        packet["split_rows"][2]["feature_available_tick"] = 42
        packet["leakage_record"]["records"][2]["feature_available_tick"] = 42

    def check(case, kind, stage, expected, reason, change=None):
        packet = fixture(kind, policy)
        if change:
            change(packet)
        original = deepcopy(packet)
        result = audit(packet, policy)
        outcome = result["stages"][stage]
        cases.append({
            "case": case, "profile": kind, "stage": stage, "state": outcome["state"],
            "reason": outcome["reason"], "disposition": result["status"],
            "unrun_stages": [name for name, value in result["stages"].items() if value["state"] == "not_run"],
            "passed": (outcome["state"] == expected and outcome["reason"] == reason and packet == original
                       and not result["grants_production_or_study_approval"] and not result["phase_12_13_lineage_validation"]
                       and (expected == "matched" or stage == "review" or result["stages"]["review"]["state"] == "not_run")),
        })

    for profile in policy["profiles"]:
        check(f"{profile}_complete_candidate", profile, "review", "matched", "scoped_synthetic_independent_replay_matched")

    check("missing_evaluation_right", "supervised", "rights", "pending", "action_scope_or_conditions_unresolved",
          lambda packet: packet["rights_receipts"].pop("evaluate"))
    check("explicitly_restricted_use_stops_before_acquisition", "supervised", "rights", "blocked", "action_rights_restricted",
          lambda packet: packet["rights_receipts"]["train"][0].update(status="verified_restriction_prevents_action"))
    check("retrieval_requires_its_own_index_permission", "retrieval", "rights", "pending",
          "purpose_specific_index_or_embedding_decision_unresolved", lambda packet: packet.pop("additional_rights"))
    check("wrong_source_release_stops_intake", "supervised", "snapshot", "blocked", "original_asset_release_mismatch",
          lambda packet: packet["snapshot"].update(release="other-version"))
    check("retired_source_stops_intake", "forecast", "snapshot", "blocked", "original_release_withdrawn",
          lambda packet: packet["snapshot"].update(lifecycle="withdrawn"))
    check("missing_byte_digest_keeps_snapshot_unresolved", "forecast", "snapshot", "pending", "file_digest_unresolved",
          lambda packet: packet["snapshot"]["files"][0].pop("observed_sha256"))
    check("file_digest_mismatch_blocks", "multimodal", "snapshot", "blocked", "file_digest_mismatch",
          lambda packet: packet["snapshot"]["files"][0].update(observed_sha256="0" * 64))
    check("data_dependent_process_does_not_run_before_split", "forecast", "normalize", "blocked",
          "data_dependent_transform_before_split", lambda packet: packet["normalization"].update(needs_fitting=True))
    check("wrong_source_unit_preserves_unresolved_input", "forecast", "normalize", "pending", "source_unit_unresolved",
          lambda packet: packet["rows"][0].update(raw_unit="some-other-unit"))
    check("unknown_label_does_not_produce_supervised_target", "supervised", "task_alignment", "pending",
          "label_quality_unresolved", lambda packet: packet["task"]["label_dossier"]["label"].update(state="unknown"))
    check("paired_observation_lacks_calibrated_transform", "multimodal", "task_alignment", "pending",
          "multimodal_pair_unresolved", lambda packet: packet["task"]["pair"].update(frame_or_verified_transform=False))
    check("heldout_answers_cannot_enter_retrieval_corpus", "retrieval", "task_alignment", "blocked",
          "held_out_answer_in_retrieval_corpus", lambda packet: packet["task"].update(held_out_answer_in_corpus=True))
    check("quality_receipt_requires_fixed_scope", "forecast", "quality", "pending", "quality_report_scope_or_rule_unresolved",
          lambda packet: packet["quality_report"]["target"].update(release_id="early-release"))
    check("partial_quality_coverage_is_not_ready", "multimodal", "quality", "pending", "quality_not_ready",
          lambda packet: packet["quality_report"]["counts"].update(unknown=1))
    check("changed_observation_inventory_requires_new_quality_report", "multimodal", "quality", "pending",
          "quality_report_observation_inventory_stale", lambda packet: packet["rows"][0].update(raw_value=260))
    check("cross_source_family_overlap_blocks_split", "retrieval", "split", "blocked",
          "split_independence_or_time_scope_unresolved",
          lambda packet: packet["split_rows"][2].update(document_family=packet["split_rows"][0]["document_family"]))
    check("future_feature_blocks_forecast_split", "forecast", "split", "blocked",
          "split_independence_or_time_scope_unresolved", actual_future_feature)
    check("same_id_and_split_cannot_swap_unrelated_audit_receipt", "forecast", "split", "pending",
          "leakage_check_observation_scope_does_not_match_frozen_split",
          lambda packet: packet["leakage_record"]["records"][2].update(
              source_observation="unrelated-source", observation_digest="f" * 64, group="unrelated-group"))
    check("audit_time_cutoff_must_match_frozen_observation", "forecast", "split", "pending",
          "leakage_check_observation_scope_does_not_match_frozen_split",
          lambda packet: packet["leakage_record"]["records"][2].update(target_tick=40))
    check("missing_frozen_source_digest_keeps_leakage_unverified", "supervised", "split", "pending",
          "split_observation_digest_group_or_time_unresolved", lambda packet: packet["split_rows"][2].pop("observation_digest"))
    check("unseen_pretraining_inventory_stays_pending", "supervised", "split", "pending",
          "split_independence_or_time_scope_unresolved",
          lambda packet: packet["leakage_record"].update(model_training_inventory="unknown"))
    check("stale_split_invalidates_fitting_checkpoint", "supervised", "prepare", "blocked", "stale_split_checkpoint",
          lambda packet: packet["preparation_plan"].update(split_sha256="0" * 64))
    check("training_fitting_may_not_include_evaluation", "supervised", "prepare", "blocked", "fit_uses_nontraining_records",
          lambda packet: packet["preparation_plan"]["fit_record_ids"].append("obs-3"))
    check("incomplete_package_inventory_keeps_review_paused", "multimodal", "package", "pending",
          "package_inventory_or_checksum_unresolved", lambda packet: packet["package"]["entries"].pop("quality_report"))
    check("stale_packaged_inputs_block_review", "multimodal", "package", "blocked", "package_source_snapshot_stale",
          lambda packet: packet["package"].update(source_snapshot_sha256="0" * 64))
    check("test_answers_must_be_fenced_in_training_package", "supervised", "package", "blocked",
          "public_package_holdout_boundary_unverified", lambda packet: packet["package"].update(embedded_holdout_answers=True))
    check("operator_signature_is_not_independent_replay", "retrieval", "review", "pending", "independent_reviewer_unverified",
          lambda packet: packet["review_receipt"].update(reviewer=packet["scope"]["actor"]))
    check("replay_evidence_must_bind_exact_package", "retrieval", "review", "pending", "independent_review_or_replay_unresolved",
          lambda packet: packet["review_receipt"].update(manifest_sha256="0" * 64))

    missing = fixture("forecast", policy)
    missing["rows"].append({**missing["rows"][0], "observation_id": "withheld-obs", "raw_value": -9999})
    missing["quality_report"] = quality_proof(missing)
    given = audit(missing, policy)
    preserved = given["stages"]["normalize"]["normalized"][-1]
    assert preserved["raw_value"] == -9999 and preserved["canonical_value"] is None and not preserved["selected"]
    assert given["status"] == "candidate_workflow_matched"

    passed = sum(result["passed"] for result in cases)
    sample = audit(fixture("supervised", policy), policy)
    print(json.dumps({
        "base": policy["base"], "scope": policy["scope"], "official_sources_verified": len(sources),
        "passed": passed, "total": len(cases), "cases": cases, "retained_unknown_fixture": preserved,
        "sample_stage_log": sample, "actual_asset_payloads_read": 0, "model_runs": 0, "g2": "open", "g3": "open",
    }, ensure_ascii=False, indent=2))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
