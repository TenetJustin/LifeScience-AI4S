#!/usr/bin/env python3
"""Replay the prior run-binding fixture suite and exercise the opted-in M1 entry point."""

import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DRAFT = HERE.parent / "run_bindings_next"
M1 = ROOT / "01_research/phase_07a/m1"
sys.path[:0] = [str(M1), str(DRAFT)]
from check_bindings import fixture
from validate import M1Validator, original


def identifier(value):
    return {"scheme": "repository_key", "value": value, "scope": "record", "authority": "Fixture"}


def point(kind, name):
    return {"record_type": kind, "record_id": name}


def samples(stage, roles):
    bindings, previous = fixture(stage, roles)
    run = bindings["run"]
    model = run["model"]
    datasets = []
    for binding in bindings["inputs"]:
        asset = binding["asset"]
        name = asset["asset_id"]
        datasets.append({
            "id": name, "schema_version": "0.2.0-m1", "title": name, "asset_kind": "dataset",
            "identifiers": [identifier(name)], "version": {"label": asset["release_id"]},
            "source": {"name": "Synthetic", "record_url": asset["release_reference"]},
        })
    model_id = model["model_id"]
    model_record = {
        "id": model_id, "schema_version": "0.1.0", "entity_kind": "model", "label": "Fixture",
        "identifiers": [identifier(model_id)], "model_context": {"version": model["model_release_id"]},
    }
    activity = {
        "id": run["activity_id"], "run_id": run["run_id"], "schema_version": "0.1.0",
        "activity_kind": "validation" if stage == "evaluation" else "computation",
        "label": "Fixture", "method": "Synthetic activity",
        "agents": [{"name": "Fixture", "role": "software"}],
        "inputs": [point("dataset", dataset["id"]) for dataset in datasets],
    }
    model_pointer = point("scientific_entity", model_id)
    if stage == "training":
        activity["outputs"] = [model_pointer]
    else:
        activity["inputs"].append(model_pointer)
    bundle = {"profile": "internal", "records": {
        "dataset": datasets, "scientific_entity": [model_record], "provenance": [activity],
        "relationship": [], "access_policy": [], "evidence": [],
    }}
    catalog = {
        "catalog_schema_version": "0.1.0-draft",
        "releases": [{"asset": deepcopy(asset), "release_evidence_id": f"fixture-release-{index}"}
                     for index, asset in enumerate(previous["assets"].values())],
        "observations": [{
            "id": key, "source_evidence_id": f"fixture-source-{key}", "run": deepcopy(run),
            **{field: deepcopy(row[field]) for field in ("binding_id", "asset", "role")},
        } for key, row in previous["observations"].items()],
        "decisions": [{"id": key, **deepcopy(row)} for key, row in previous["decisions"].items()],
    }
    return bundle, bindings, catalog


def replay_integration():
    validator = M1Validator()
    results = []

    def check(case, stage, roles, status, expected_state, mutate=None):
        bundle, bindings, catalog = samples(stage, roles)
        if mutate:
            bundle, bindings, catalog = mutate(bundle, bindings, catalog)
        old_errors = validator.validate(bundle)
        result = validator.validate_with_run_bindings(bundle, bindings, catalog)
        audit = result["run_binding_audit"]
        observed = {
            audit.get("run_state"), *(state for row in audit.get("inputs", [])
                                      for field, state in row.items() if field.endswith("_state")),
            *(error["code"] for error in audit.get("errors", [])),
            *(error["code"] for error in result["errors"]),
        }
        passed = (
            status == audit["status"] and expected_state in observed and not audit["issues_actual_authorization"]
            and result["bundle_valid"] == (not old_errors) and result["errors"] == old_errors
            and result["passed"] == (status == "matched_for_review")
        )
        results.append({"case": case, "status": audit["status"], "expected_state": expected_state,
                        "result": result, "passed": passed})

    def modify(target, mutation):
        def apply(bundle, bindings, catalog):
            mutation((bundle, bindings, catalog)[target])
            return bundle, bindings, catalog
        return apply

    def core_dataset_not_run_input(bundle):
        bundle["records"]["provenance"][0]["inputs"].pop(0)

    def unrelated_model_input(bundle):
        bundle["records"]["provenance"][0]["inputs"].pop()

    def no_provenance(bundle):
        bundle["records"]["provenance"].clear()

    def remove_or_change_model_version(bundle, version=None):
        model = bundle["records"]["scientific_entity"][0]
        if version is None:
            model.pop("model_context")
        else:
            model["model_context"]["version"] = version

    def different_release(bindings):
        asset = bindings["inputs"][0]["asset"]
        asset["release_id"] = "v2"
        asset["release_reference"] = asset["release_reference"].removesuffix("v1") + "v2"

    def alias_release(bundle, bindings, catalog):
        bundle["records"]["dataset"][0]["version"]["label"] = "source-edition-1"
        catalog["releases"][0]["core_version_label"] = "source-edition-1"
        return bundle, bindings, catalog

    def alter_authorization(catalog, **change):
        catalog["decisions"][0].update(change)

    def asset_unknown_to_core(bundle, bindings, catalog):
        asset = bindings["inputs"][0]["asset"]
        asset["asset_id"] = "unknown-asset"
        catalog["releases"][0]["asset"] = deepcopy(asset)
        catalog["observations"][0]["asset"] = deepcopy(asset)
        catalog["decisions"][0]["scope"]["asset"] = deepcopy(asset)
        return bundle, bindings, catalog

    check("training_model_output_and_two_asset_inputs", "training", ["features", "targets"],
          "matched_for_review", "matched")
    check("evaluation_model_input_and_independent_reference", "evaluation", ["predictions", "reference"],
          "matched_for_review", "matched")
    check("inference_model_input", "inference", ["features"], "matched_for_review", "matched")
    check("independent_catalog_absent", "training", ["features"], "pending", "pending_independent_release_catalog",
          lambda bundle, bindings, _: (bundle, bindings, None))
    check("activity_absent", "training", ["features"], "pending", "pending_core_activity", modify(0, no_provenance))
    check("activity_run_id_disagrees", "training", ["features"], "blocked", "conflict_core_run_id",
          modify(1, lambda bindings: bindings["run"].update(run_id="other-fixture-run")))
    check("model_input_not_established", "inference", ["features"], "pending", "pending_core_model_activity_link",
          modify(0, unrelated_model_input))
    check("input_asset_absent_from_valid_activity", "evaluation", ["predictions", "reference"],
          "pending", "pending_core_asset_input", modify(0, core_dataset_not_run_input))
    check("unknown_asset_id_in_sidecar", "training", ["features"], "pending", "pending_core_asset",
          asset_unknown_to_core)
    check("missing_model_version_pending", "inference", ["features"], "pending", "pending_core_model_version",
          modify(0, remove_or_change_model_version))
    check("model_release_conflict", "inference", ["features"], "blocked", "conflict_core_model_version",
          modify(0, lambda bundle: remove_or_change_model_version(bundle, "v3")))
    check("core_asset_edition_conflict", "training", ["features"], "blocked", "conflict_core_asset_version",
          modify(1, different_release))
    check("independent_core_edition_alias", "training", ["features"], "matched_for_review", "matched", alias_release)
    check("wrong_hash_for_registered_component", "training", ["features"], "blocked",
          "conflict_fixed_release_component_or_digest",
          modify(1, lambda bindings: bindings["inputs"][0]["asset"].update(sha256="0" * 64)))
    check("unknown_sidecar_field", "training", ["features"], "invalid", "bindings_schema",
          modify(1, lambda bindings: bindings["inputs"][0].update(unrecognized=True)))
    check("unknown_catalog_field", "training", ["features"], "invalid", "catalog_schema",
          modify(2, lambda catalog: catalog["decisions"][0].update(invented=True)))
    check("role_knowledge_absent", "training", ["features"], "pending", "pending_input_role",
          modify(1, lambda bindings: bindings["inputs"][0].pop("role")))
    check("authorization_absent", "evaluation", ["reference"], "pending", "pending_authorization_reference",
          modify(1, lambda bindings: bindings["inputs"][0].pop("authorization_id")))
    check("authorization_denied", "evaluation", ["reference"], "blocked", "declared_denied",
          modify(2, lambda catalog: alter_authorization(catalog, state="deny")))
    check("authorization_conditions_unverified", "evaluation", ["reference"], "pending",
          "pending_authorization_conditions", modify(2, lambda catalog: alter_authorization(catalog, conditions_verified=False)))
    check("authorization_scope_conflict", "inference", ["features"], "blocked", "conflict_authorization_scope",
          modify(2, lambda catalog: catalog["decisions"][0]["scope"].update(stage="training")))
    check("catalog_duplicate_ids_rejected", "training", ["features"], "invalid", "duplicate_catalog_identity",
          modify(2, lambda catalog: catalog["decisions"].append(deepcopy(catalog["decisions"][0]))))
    check("existing_bundle_errors_keep_priority", "training", ["features"], "not_checked", "schema",
          modify(0, lambda bundle: bundle["records"]["dataset"][0].pop("title")))
    return results


def replay_cli():
    bundle, bindings, catalog = samples("training", ["features", "targets"])
    with TemporaryDirectory(prefix="m1-bindings-integration-") as folder:
        root = Path(folder)
        bundle_path, binding_path, catalog_path = [root / f"{name}.json" for name in ("bundle", "bindings", "catalog")]
        for path, document in ((bundle_path, bundle), (binding_path, bindings), (catalog_path, catalog)):
            path.write_text(original.json_text(document), encoding="utf-8")
        command = [sys.executable, "-B", str(M1 / "validate.py"), str(bundle_path)]
        old = subprocess.run(command, capture_output=True, text=True, check=False)
        sidecar = ["--run-bindings", str(binding_path)]
        reviewed = subprocess.run(command + sidecar + ["--run-binding-catalog", str(catalog_path)],
                                  capture_output=True, text=True, check=False)
        pending = subprocess.run(command + sidecar, capture_output=True, text=True, check=False)
    legacy = json.loads(old.stdout)
    found = json.loads(reviewed.stdout)
    unresolved = json.loads(pending.stdout)
    return {
        "legacy_exit_code": old.returncode, "legacy": legacy,
        "opt_in_exit_code": reviewed.returncode, "opt_in_status": found["run_binding_audit"]["status"],
        "without_catalog_exit_code": pending.returncode, "without_catalog_status": unresolved["run_binding_audit"]["status"],
        "passed": (old.returncode == reviewed.returncode == 0 and pending.returncode == 1
                   and legacy == {"dataset_schema_version": "0.2.0-m1", "passed": True, "errors": []}
                   and found["run_binding_audit"]["status"] == "matched_for_review"
                   and unresolved["bundle_valid"] and unresolved["run_binding_audit"]["status"] == "pending"),
    }


def main():
    previous = subprocess.check_output([sys.executable, "-B", str(DRAFT / "check_bindings.py")])
    draft = json.loads(previous)
    cases = replay_integration()
    cli = replay_cli()
    fresh = sum(case["passed"] for case in cases)
    summary = {
        "baseline": "631d8306ee64780125f63ae0546843b194df472c",
        "draft_replay": {"passed": draft["passed"], "total": draft["total"],
                         "matches_frozen_receipt": previous == (DRAFT / "verification.json").read_bytes()},
        "synthetic_integration": {"passed": fresh, "total": len(cases), "cases": cases},
        "cli": cli, "real_authorizations": 0, "g2": "open", "g3": "open",
    }
    print(original.json_text(summary), end="")
    return 0 if fresh == len(cases) and cli["passed"] and summary["draft_replay"]["matches_frozen_receipt"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
