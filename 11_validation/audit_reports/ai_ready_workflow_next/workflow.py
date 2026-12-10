#!/usr/bin/env python3
"""Replay an AI-ready workflow contract on local synthetic metadata receipts."""

import hashlib
import importlib.util
import json
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path


HERE = Path(__file__).resolve().parent
AUDITS = HERE.parent
DIGEST = re.compile(r"[0-9a-f]{64}")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_check(folder, filename="verify.py"):
    path = AUDITS / folder / filename
    spec = importlib.util.spec_from_file_location(folder, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMPLIANCE = load_check("compliance_checklist_next")
LABELS = load_check("supervised_label_quality_next")
MULTIMODAL = load_check("multimodal_alignment_next", "check_examples.py")
SPLIT = load_check("split_design_next")
LEAKAGE = load_check("ai_leakage_research_next")


def digest(document):
    text = json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def stage_result(state, reason, **facts):
    return {"state": state, "reason": reason, **facts}


def rights(packet, profile, _stages):
    policy = read(AUDITS / "compliance_checklist_next/checklist.json")
    observed = packet["rights_receipts"]
    results = {}
    for action in profile["rights_actions"]:
        request = {**packet["scope"], "action": action}
        result = COMPLIANCE.evaluate(request, observed.get(action, []), policy, datetime.fromisoformat(packet["as_of"]))
        results[action] = result["status"]
    if "blocked" in results.values():
        return stage_result("blocked", "action_rights_restricted", actions=results)
    if set(results.values()) != {"ready_for_review"}:
        return stage_result("pending", "action_scope_or_conditions_unresolved", actions=results)
    if profile.get("additional_action"):
        separate = packet.get("additional_rights", {})
        expected = {**packet["scope"], "action": profile["additional_action"]}
        if (separate.get("scope") != expected or not separate.get("evidence_id")
                or separate.get("verified") is not True or separate.get("as_of") != packet["as_of"]):
            return stage_result("pending", "purpose_specific_index_or_embedding_decision_unresolved", actions=results)
    return stage_result("matched", "prescribed_actions_matched_in_synthetic_receipts", actions=results)


def snapshot(packet, _profile, _stages):
    source = packet["snapshot"]
    if source.get("release") != packet["scope"]["release"] or source.get("asset") != packet["scope"]["asset"]:
        return stage_result("blocked", "original_asset_release_mismatch")
    if source.get("lifecycle") == "withdrawn":
        return stage_result("blocked", "original_release_withdrawn")
    if source.get("lifecycle") != "checked_current_scope" or not source.get("evidence_id") or not source.get("files"):
        return stage_result("pending", "snapshot_or_lifecycle_unverified")
    seen = set()
    for file in source["files"]:
        if not file.get("id") or file["id"] in seen:
            return stage_result("pending", "snapshot_file_identity_unresolved")
        seen.add(file["id"])
        if not all(DIGEST.fullmatch(file.get(key) or "") for key in ("expected_sha256", "observed_sha256")):
            return stage_result("pending", "file_digest_unresolved")
        if not all(type(file.get(key)) is int and file[key] >= 0 for key in ("expected_bytes", "observed_bytes")):
            return stage_result("pending", "file_length_unresolved")
        if file["expected_bytes"] != file["observed_bytes"]:
            return stage_result("blocked", "file_length_mismatch")
        if file["expected_sha256"] != file["observed_sha256"]:
            return stage_result("blocked", "file_digest_mismatch")
    return stage_result("matched", "fixed_source_manifest_matched", input_snapshot_sha256=digest(source))


def normalize(packet, _profile, _stages):
    normalizer = packet["normalization"]
    if normalizer.get("needs_fitting") is not False:
        return stage_result("blocked", "data_dependent_transform_before_split")
    if normalizer.get("unit_rule") != "published_fixture_tenths_celsius":
        return stage_result("pending", "unit_normalization_rule_unverified")
    records = packet["rows"]
    file_ids = {item["id"] for item in packet["snapshot"]["files"]}
    normalized = []
    ids = set()
    for row in records:
        identifier, native_file = row.get("observation_id"), row.get("native_file_id")
        if not identifier or identifier in ids or native_file not in file_ids or not row.get("source_locator"):
            return stage_result("pending", "observation_identity_or_native_address_unresolved")
        ids.add(identifier)
        if row.get("raw_unit") != "tenths_celsius":
            return stage_result("pending", "source_unit_unresolved")
        raw = row.get("raw_value")
        if raw is None or raw == -9999:
            normalized.append({**row, "canonical_value": None, "canonical_unit": "celsius", "state": "unknown", "selected": False})
        elif type(raw) is int:
            canonical = str(Decimal(raw) / Decimal(10))
            normalized.append({**row, "canonical_value": canonical, "canonical_unit": "celsius",
                               "state": "observed", "selected": True})
        else:
            return stage_result("pending", "raw_value_type_unresolved")
    allowed_ids = [row["observation_id"] for row in normalized if row["selected"]]
    if not allowed_ids:
        return stage_result("pending", "no_resolved_observations", normalized=normalized)
    return stage_result("matched", "fixed_transform_preserves_raw_values", normalized=normalized,
                        eligible_observation_ids=allowed_ids)


def task_alignment(packet, _profile, _stages):
    detail = packet["task"]
    kind = packet["profile"]
    if detail.get("release") != packet["scope"]["release"]:
        return stage_result("pending", "task_and_input_release_unmatched")
    if kind == "supervised":
        label_policy = read(AUDITS / "supervised_label_quality_next/label_policy.json")
        label = detail["label_dossier"]
        result = LABELS.assess(label, label_policy)
        if label["asset_release"] != detail["release"]:
            return stage_result("pending", "label_release_unmatched")
        if result["status"] != "candidate_for_scoped_review":
            return stage_result("blocked" if result["status"] == "excluded_for_requested_use" else "pending",
                                "label_quality_unresolved", reasons=result["reasons"])
    elif kind == "multimodal":
        pairing = MULTIMODAL.review_pair(detail["pair"])
        if pairing != "bounded_spatiotemporal_pair":
            return stage_result("pending", "multimodal_pair_unresolved", pairing=pairing)
    elif kind == "forecast":
        horizon = detail.get("horizon_ticks")
        if type(horizon) is not int or horizon <= 0 or detail.get("observed_target_verified") is not True:
            return stage_result("pending", "forecast_horizon_or_target_unresolved")
    elif kind == "retrieval":
        if detail.get("held_out_answer_in_corpus") is True:
            return stage_result("blocked", "held_out_answer_in_retrieval_corpus")
        if detail.get("document_family_reviewed") is not True or detail.get("citation_support_verified") is not True:
            return stage_result("pending", "corpus_claim_or_source_family_unresolved")
    return stage_result("matched", "declared_task_contract_matched")


def quality(packet, _profile, stages):
    receipt = packet["quality_report"]
    expected = {key + "_id": packet["scope"][key] for key in ("asset", "release", "component")}
    expected["purpose"] = packet["scope"]["purpose"]
    if receipt.get("target") != expected or not receipt.get("policy_version"):
        return stage_result("pending", "quality_report_scope_or_rule_unresolved")
    normalized = stages["normalize"]
    if (receipt.get("normalization_sha256") != digest(normalized["normalized"])
            or receipt.get("eligible_observation_ids") != normalized["eligible_observation_ids"]):
        return stage_result("pending", "quality_report_observation_inventory_stale")
    counts = receipt.get("counts", {})
    required = receipt.get("required_check_count")
    if (receipt.get("status") != "pass" or counts.get("unknown") != 0 or counts.get("fail") != 0
            or type(required) is not int or required <= 0 or counts.get("pass") != required):
        return stage_result("blocked" if receipt.get("status") == "fail" else "pending", "quality_not_ready")
    return stage_result("matched", "scoped_quality_receipt_matched")


def split(packet, profile, stages):
    rows = packet["split_rows"]
    if {row.get("id") for row in rows} != set(stages["normalize"]["eligible_observation_ids"]):
        return stage_result("pending", "split_and_eligible_observation_inventory_unmatched")
    policies = read(AUDITS / "split_design_next/split_profiles.json")
    split_result = SPLIT.audit(rows, policies[profile["split_profile"]])
    split_flags = split_result["flags"]
    if any(flag.startswith(("cross_partition:", "insufficient_time_gap:")) for flag in split_flags):
        return stage_result("blocked", "split_independence_or_time_scope_unresolved", flags=split_flags)
    leak_record = packet["leakage_record"]
    group_axis = profile["leakage_group_axis"]
    times = ("target_tick", "feature_available_tick")
    shared = ("split", "source_observation", "observation_digest", *times)
    if not all(row.get(group_axis) and row.get("source_observation")
               and DIGEST.fullmatch(row.get("observation_digest") or "")
               and all(type(row.get(key)) is int for key in times) for row in rows):
        return stage_result("pending", "split_observation_digest_group_or_time_unresolved")
    expected = {row["id"]: tuple(row[key] for key in shared) + (row[group_axis],) for row in rows}
    reported = {row.get("id"): tuple(row.get(key) for key in shared) + (row.get("group"),)
                for row in leak_record["records"]}
    if len(reported) != len(leak_record["records"]) or reported != expected:
        return stage_result("pending", "leakage_check_observation_scope_does_not_match_frozen_split")
    leakage = LEAKAGE.scan(leak_record)
    flags = sorted(set(split_flags) | set(leakage["flags"]))
    known_conflicts = LABELS.CONFIRMED_LEAKAGE
    if flags:
        blocked = any(flag in known_conflicts for flag in flags)
        return stage_result("blocked" if blocked else "pending", "split_independence_or_time_scope_unresolved", flags=flags)
    return stage_result("matched", "synthetic_split_and_leakage_checks_matched", split_sha256=digest(rows))


def prepare(packet, _profile, stages):
    plan = packet["preparation_plan"]
    if plan.get("split_sha256") != stages["split"]["split_sha256"]:
        return stage_result("blocked", "stale_split_checkpoint")
    for key in ("code_commit", "config_sha256", "environment_lock"):
        if not plan.get(key):
            return stage_result("pending", "preparation_reproducibility_input_missing")
    training = {row["id"] for row in packet["split_rows"] if row["split"] == "train"}
    fit = plan.get("fit_record_ids")
    if ((plan.get("fitting") == "stateless" and fit == [])
            or (plan.get("fitting") == "fitted" and fit and set(fit) <= training)):
        return stage_result("matched", "fitting_scope_matches_declared_split", definition_sha256=digest(plan))
    if fit and not set(fit) <= training:
        return stage_result("blocked", "fit_uses_nontraining_records")
    return stage_result("pending", "fitting_scope_unresolved")


def package(packet, _profile, stages):
    manifest = packet["package"]
    if manifest.get("source_snapshot_sha256") != stages["snapshot"]["input_snapshot_sha256"]:
        return stage_result("blocked", "package_source_snapshot_stale")
    if manifest.get("split_sha256") != stages["split"]["split_sha256"]:
        return stage_result("blocked", "package_split_stale")
    if manifest.get("embedded_holdout_answers") is not False:
        return stage_result("blocked", "public_package_holdout_boundary_unverified")
    required = {"data_dictionary", "record_manifest", "split_manifest", "quality_report", "readme"}
    entries = manifest.get("entries", {})
    if not required <= entries.keys() or any(not DIGEST.fullmatch(value or "") for value in entries.values()):
        return stage_result("pending", "package_inventory_or_checksum_unresolved")
    if manifest.get("preparation_definition_sha256") != stages["prepare"]["definition_sha256"]:
        return stage_result("blocked", "package_preparation_definition_stale")
    return stage_result("matched", "internal_candidate_manifest_matched", manifest_sha256=digest(manifest))


def review(packet, _profile, stages):
    result = packet["review_receipt"]
    if not result.get("reviewer") or result["reviewer"] == packet["scope"]["actor"]:
        return stage_result("pending", "independent_reviewer_unverified")
    if (result.get("manifest_sha256") != stages["package"]["manifest_sha256"]
            or result.get("replay_verified") is not True or not result.get("evidence_id")):
        return stage_result("pending", "independent_review_or_replay_unresolved")
    return stage_result("matched", "scoped_synthetic_independent_replay_matched")


FUNCTIONS = {
    "rights": rights, "snapshot": snapshot, "normalize": normalize, "task_alignment": task_alignment, "quality": quality,
    "split": split, "prepare": prepare, "package": package, "review": review,
}


def audit(packet, policy):
    if packet.get("scope_kind") != policy["scope"]:
        raise ValueError("This entry point accepts synthetic metadata fixtures only")
    profile = policy["profiles"][packet["profile"]]
    stages = {}
    for step in policy["stages"]:
        dependency = [name for name in step["needs"] if stages[name]["state"] != "matched"]
        identifier = step["id"]
        if dependency:
            stages[identifier] = stage_result("not_run", "dependency_not_matched", dependencies=dependency)
        else:
            stages[identifier] = FUNCTIONS[identifier](packet, profile, stages)
    states = {stage["state"] for stage in stages.values()}
    disposition = "blocked" if "blocked" in states else "pending" if states != {"matched"} else "candidate_workflow_matched"
    return {"status": disposition, "profile": packet["profile"], "stages": stages,
            "grants_production_or_study_approval": False, "phase_12_13_lineage_validation": False}
