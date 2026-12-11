#!/usr/bin/env python3
"""Replay a research-only companion schema for qualified model run inputs."""

import json
import sys
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGES = {
    "training": ("trained_output", {"features", "targets", "weights", "context"}),
    "evaluation": ("evaluated_model", {"features", "predictions", "reference", "context"}),
    "inference": ("inference_model", {"features", "context"}),
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def release_key(asset):
    return asset["asset_id"], asset["release_id"], asset["component_id"], asset.get("split_id")


def supported_binding(run, binding, catalog):
    asset = binding["asset"]
    registered = catalog["assets"].get(release_key(asset))
    if registered is None:
        return "pending_unregistered_release"
    if asset != registered:
        return "conflict_release_reference_or_digest"
    model = run["model"]
    if (model["model_id"], model["model_release_id"]) not in catalog["models"]:
        return "pending_unregistered_model"
    expected_participation, roles = STAGES[run["stage"]]
    if model["participation"] != expected_participation:
        return "conflict_model_role"
    role = binding.get("role")
    if role is None:
        return "pending_role"
    if role not in roles:
        return "conflict_input_role"
    evidence = catalog["observations"].get(binding.get("role_evidence_id"))
    if evidence is None:
        return "pending_observation_evidence"
    expected = {
        "activity_id": run["activity_id"], "run_id": run["run_id"], "stage": run["stage"],
        "model": model, "binding_id": binding["binding_id"], "asset": asset, "role": role,
    }
    return "supported" if evidence == expected else "conflict_observation_scope"


def authorization(run, binding, catalog):
    decision = catalog["decisions"].get(binding.get("authorization_id"))
    if decision is None:
        return "pending_decision"
    scope = {
        "asset": binding["asset"], "stage": run["stage"],
        "principal_scope": run["principal_scope"], "environment_region": run["environment_region"],
    }
    if decision["scope"] != scope:
        return "conflict_decision_scope"
    occurred = datetime.fromisoformat(run["occurred_at"])
    if not datetime.fromisoformat(decision["valid_from"]) <= occurred < datetime.fromisoformat(decision["expires_at"]):
        return "pending_decision_time_window"
    if decision["state"] == "deny":
        return "denied"
    if decision["state"] != "allow" or not decision.get("conditions_verified") or not decision.get("evidence_ids"):
        return "pending_conditions_or_evidence"
    return "supported"


def audit(manifest, catalog, validator):
    invalid = sorted({"/".join(map(str, error.absolute_path)) for error in validator.iter_errors(manifest)})
    if invalid:
        return {"invalid": invalid}
    identifiers = [binding["binding_id"] for binding in manifest["inputs"]]
    if len(set(identifiers)) != len(identifiers):
        return {"invalid": ["duplicate_binding_id"]}
    run = manifest["run"]
    rows = [{
        "binding_id": binding["binding_id"],
        "observation": supported_binding(run, binding, catalog),
        "authorization": authorization(run, binding, catalog),
    } for binding in manifest["inputs"]]
    return {
        "inputs": rows,
        "all_inputs_supported_for_stated_action": all(
            row["observation"] == row["authorization"] == "supported" for row in rows
        ),
    }


def asset_scope(name, version, split_id=None):
    scope = {
        "asset_id": name, "release_id": version, "component_id": "table",
        "release_reference": f"https://example.invalid/releases/{name}/{version}",
        "sha256": sha256(f"{name},{version}\n".encode("utf-8")).hexdigest(),
    }
    if split_id is not None:
        scope["split_id"] = split_id
    return scope


def fixture(stage, roles):
    run = {
        "activity_id": f"fixture-{stage}-activity", "run_id": f"fixture-{stage}-run",
        "stage": stage, "occurred_at": "2026-12-10T00:00:00Z",
        "principal_scope": "fixture-team", "environment_region": "fixture-region",
        "model": {"model_id": "fixture-model", "model_release_id": "v2", "participation": STAGES[stage][0]},
    }
    catalog = {"assets": {}, "models": {("fixture-model", "v2")}, "observations": {}, "decisions": {}}
    bindings = []
    for index, role in enumerate(roles):
        name = f"fixture-forest-{index}"
        asset = asset_scope(name, "v1", f"{stage}-fold")
        other_release = asset_scope(name, "v2", f"{stage}-fold")
        binding_id = f"input-{index}"
        evidence_id = f"observation-{index}"
        authorization_id = f"decision-{index}"
        catalog["assets"][release_key(asset)] = asset
        catalog["assets"][release_key(other_release)] = other_release
        catalog["observations"][evidence_id] = {
            "activity_id": run["activity_id"], "run_id": run["run_id"], "stage": stage, "model": run["model"],
            "binding_id": binding_id, "asset": asset, "role": role,
        }
        catalog["decisions"][authorization_id] = {
            "state": "allow", "conditions_verified": True, "evidence_ids": [f"synthetic-approval-{index}"],
            "valid_from": "2026-12-01T00:00:00Z", "expires_at": "2026-12-11T00:00:00Z",
            "scope": {"asset": asset, "stage": stage, "principal_scope": run["principal_scope"],
                      "environment_region": run["environment_region"]},
        }
        bindings.append({"asset": deepcopy(asset), "binding_id": binding_id, "role": role,
                         "role_evidence_id": evidence_id, "authorization_id": authorization_id})
    return {"binding_schema_version": "0.1.0-draft", "run": deepcopy(run), "inputs": bindings}, catalog


def legacy_compatibility():
    m1 = ROOT / "01_research/phase_07a/m1"
    sys.path.insert(0, str(m1))
    from validate import M1Validator, original

    suite = original.load_json(original.ROOT / "validation_cases.json")
    legacy = suite["fixtures"]["neon_release"]
    old = original.BundleValidator(original.ROOT).validate(legacy)
    migrated = deepcopy(legacy)
    for asset in migrated["records"]["dataset"]:
        asset["schema_version"] = "0.2.0-m1"
    current = M1Validator().validate(migrated)
    return {"original_errors": old, "m1_errors": current, "companion_required": False, "passed": not old and not current}


def run_cases(validator):
    results = []

    def run(name, stage, roles, expected, change=None, invalid=None):
        manifest, catalog = fixture(stage, roles)
        if change:
            change(manifest, catalog)
        observed = audit(manifest, catalog, validator)
        if invalid:
            passed = observed.get("invalid") == invalid
        else:
            states = [(row["observation"], row["authorization"]) for row in observed.get("inputs", [])]
            passed = states == expected and observed["all_inputs_supported_for_stated_action"] == all(
                lineage == permission == "supported" for lineage, permission in expected
            )
        results.append({"case": name, "expected_states": expected, "expected_invalid": invalid,
                        "observed": observed, "passed": passed})

    def use_other_version(manifest, catalog):
        binding = manifest["inputs"][0]
        other = dict(binding["asset"], release_id="v2")
        binding["asset"] = deepcopy(catalog["assets"][release_key(other)])

    def mismatching_decision_stage(manifest, catalog):
        catalog["decisions"]["decision-0"]["scope"]["stage"] = "training"

    def nonreusable_decision(manifest, catalog):
        catalog["decisions"]["decision-0"]["state"] = "deny"

    def expired_decision(manifest, catalog):
        catalog["decisions"]["decision-0"]["expires_at"] = manifest["run"]["occurred_at"]

    def missing_conditions(manifest, catalog):
        catalog["decisions"]["decision-0"]["conditions_verified"] = False

    def one_unresolved_input(manifest, catalog):
        manifest["inputs"][1].pop("authorization_id")

    def shared_release_with_separate_roles(manifest, catalog):
        asset = manifest["inputs"][0]["asset"]
        manifest["inputs"][1]["asset"] = deepcopy(asset)
        catalog["observations"]["observation-1"]["asset"] = deepcopy(asset)
        catalog["decisions"]["decision-1"]["scope"]["asset"] = deepcopy(asset)

    ok = ("supported", "supported")
    run("training_with_features_targets_and_weights", "training", ["features", "targets", "weights"], [ok] * 3)
    run("same_release_may_have_two_evidenced_input_roles", "training", ["features", "targets"], [ok] * 2,
        shared_release_with_separate_roles)
    run("evaluation_distinguishes_predictions_and_reference", "evaluation", ["predictions", "reference"], [ok] * 2)
    run("inference_inputs_use_inference_authorization", "inference", ["features", "context"], [ok] * 2)
    run("another_edition_cannot_reuse_observation_or_decision", "evaluation", ["predictions"],
        [("conflict_observation_scope", "conflict_decision_scope")], use_other_version)
    run("concept_url_cannot_replace_known_release_reference", "training", ["features"],
        [("conflict_release_reference_or_digest", "conflict_decision_scope")],
        lambda manifest, _: manifest["inputs"][0]["asset"].update(release_reference="https://example.invalid/concept"))
    run("mismatching_component_hash_cannot_reuse_release_reference", "training", ["features"],
        [("conflict_release_reference_or_digest", "conflict_decision_scope")],
        lambda manifest, _: manifest["inputs"][0]["asset"].update(sha256="0" * 64))
    run("role_absent_keeps_the_use_unverified", "training", ["targets"], [("pending_role", "supported")],
        lambda manifest, _: manifest["inputs"][0].pop("role"))
    run("use_descriptor_does_not_replace_run_evidence", "training", ["features"],
        [("pending_observation_evidence", "supported")], lambda manifest, _: manifest["inputs"][0].pop("role_evidence_id"))
    run("no_decision_keeps_permission_pending_not_the_observation", "training", ["features"],
        [("supported", "pending_decision")], lambda manifest, _: manifest["inputs"][0].pop("authorization_id"))
    run("one_unresolved_input_blocks_aggregate_readiness", "evaluation", ["predictions", "reference"],
        [ok, ("supported", "pending_decision")], one_unresolved_input)
    run("training_decision_does_not_cover_evaluation", "evaluation", ["reference"],
        [("supported", "conflict_decision_scope")], mismatching_decision_stage)
    run("inference_cannot_claim_reference_ground_truth_input", "inference", ["reference"],
        [("conflict_input_role", "supported")])
    run("evidence_cannot_assert_wrong_model_participation", "evaluation", ["reference"],
        [("conflict_model_role", "supported")],
        lambda manifest, _: manifest["run"]["model"].update(participation="trained_output"))
    run("evidence_cannot_reuse_other_run_identity", "evaluation", ["reference"],
        [("conflict_observation_scope", "supported")],
        lambda manifest, _: manifest["run"].update(run_id="other-fixture-evaluation-run"))
    run("explicit_denial_preserves_the_technical_observation", "training", ["features"],
        [("supported", "denied")], nonreusable_decision)
    run("expired_decision_at_execution_time", "inference", ["features"],
        [("supported", "pending_decision_time_window")], expired_decision)
    run("unverified_conditions_do_not_grant_authorization", "evaluation", ["reference"],
        [("supported", "pending_conditions_or_evidence")], missing_conditions)
    run("duplicate_binding_id", "training", ["features", "targets"], [],
        lambda manifest, _: manifest["inputs"][1].update(binding_id="input-0"), ["duplicate_binding_id"])
    return results


def main():
    schema = load(HERE / "run_bindings.schema.json")
    receipts = load(HERE / "source_receipts.json")
    published_example = receipts["WC-V200"]["observed"]
    reference_consistent = (
        all(source["status"] == 200 and source["bytes"] > 0 for source in receipts.values())
        and published_example["version"] == "v200"
        and published_example["version_doi"] != published_example["is_version_of"]
    )
    Draft202012Validator.check_schema(schema)
    cases = run_cases(Draft202012Validator(schema, format_checker=FormatChecker()))
    backward = legacy_compatibility()
    result = {
        "baseline": "397589817c8200f403ae444841b4043424b30d31",
        "schema_version": "0.1.0-draft", "evidence_scope": "synthetic_bindings_and_legacy_metadata_replay",
        "official_sources": len(receipts), "frozen_reference_example_verified": reference_consistent,
        "passed": sum(row["passed"] for row in cases), "total": len(cases), "legacy_compatibility": backward,
        "cases": cases, "g2": "open", "g3": "open",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] == result["total"] and backward["passed"] and reference_consistent else 1


if __name__ == "__main__":
    raise SystemExit(main())
