"""Opt-in audit of run bindings against M1 records and a separately supplied catalog."""

import json
from datetime import datetime

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from build_schema import HERE


ROOT = HERE.parents[2]
BINDING_SCHEMA = ROOT / "11_validation/audit_reports/run_bindings_next/run_bindings.schema.json"
CATALOG_SCHEMA = HERE / "run_binding_catalog.schema.json"
STAGES = {
    "training": ("trained_output", "outputs", {"computation"}, {"features", "targets", "weights", "context"}),
    "evaluation": ("evaluated_model", "inputs", {"computation", "validation"},
                   {"features", "predictions", "reference", "context"}),
    "inference": ("inference_model", "inputs", {"computation"}, {"features", "context"}),
}


def release_key(asset):
    return asset["asset_id"], asset["release_id"], asset["component_id"], asset.get("split_id")


def issue(code, location, message):
    return {"code": code, "location": location, "message": message}


def timestamp(value):
    return datetime.fromisoformat(value.upper())


def shape_errors(bindings, catalog):
    binding_schema = json.loads(BINDING_SCHEMA.read_text(encoding="utf-8"))
    catalog_schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
    registry = Registry().with_resource(binding_schema["$id"], Resource.from_contents(binding_schema))
    checker = FormatChecker()
    subjects = [("bindings", bindings, binding_schema)]
    if catalog is not None:
        subjects.append(("catalog", catalog, catalog_schema))
    errors = []
    for prefix, document, schema in subjects:
        validator = Draft202012Validator(schema, registry=registry, format_checker=checker)
        for error in validator.iter_errors(document):
            location = "/".join((prefix, *map(str, error.absolute_path)))
            errors.append(issue(f"{prefix}_schema", f"/{location}", error.message))
    return errors


def catalog_index(catalog):
    entries = catalog or {"releases": [], "observations": [], "decisions": []}
    indexes = {
        "releases": {release_key(row["asset"]): row for row in entries["releases"]},
        "observations": {row["id"]: row for row in entries["observations"]},
        "decisions": {row["id"]: row for row in entries["decisions"]},
    }
    errors = [
        issue("duplicate_catalog_identity", f"/catalog/{key}", "Independent catalog identities must be unique.")
        for key, rows in indexes.items() if len(rows) != len(entries[key])
    ]
    return indexes, errors


def core_run_status(records, run):
    record_index = {
        record["id"]: (kind, record)
        for kind in ("dataset", "provenance", "scientific_entity")
        for record in records[kind]
    }
    stage_role, model_direction, allowed_activities, _ = STAGES[run["stage"]]
    model_claim = run["model"]
    if model_claim["participation"] != stage_role:
        return "conflict_model_stage_role", None

    kind, activity = record_index.get(run["activity_id"], (None, None))
    if activity is None:
        return "pending_core_activity", None
    if kind != "provenance" or activity["activity_kind"] not in allowed_activities:
        return "conflict_core_activity_kind", None
    if "run_id" not in activity:
        return "pending_core_run_id", None
    if activity["run_id"] != run["run_id"]:
        return "conflict_core_run_id", None
    occurred = timestamp(run["occurred_at"])
    if (("started_at" in activity and timestamp(activity["started_at"]) > occurred)
            or ("ended_at" in activity and timestamp(activity["ended_at"]) < occurred)):
        return "conflict_core_activity_time", None

    model_id = model_claim["model_id"]
    kind, model = record_index.get(model_id, (None, None))
    if model is None:
        return "pending_core_model", None
    if kind != "scientific_entity" or model["entity_kind"] != "model":
        return "conflict_core_model_kind", None
    if {"record_type": "scientific_entity", "record_id": model_id} not in activity.get(model_direction, []):
        return "pending_core_model_activity_link", None
    version = model.get("model_context", {}).get("version")
    if version is None:
        return "pending_core_model_version", None
    if version != model_claim["model_release_id"]:
        return "conflict_core_model_version", None
    return "matched", activity


def asset_status(datasets, activity, binding, releases):
    asset = binding["asset"]
    dataset = datasets.get(asset["asset_id"])
    if dataset is None:
        return "pending_core_asset"
    if activity is None:
        return "pending_core_activity_link"
    if {"record_type": "dataset", "record_id": dataset["id"]} not in activity.get("inputs", []):
        return "pending_core_asset_input"

    registered = releases.get(release_key(asset))
    dataset_version = dataset.get("version", {})
    explicit_version = dataset_version.get("label") or dataset_version.get("edition")
    expected_label = (registered or {}).get("core_version_label", asset["release_id"])
    if explicit_version is not None and explicit_version != expected_label:
        return "conflict_core_asset_version"
    if registered is None:
        return "pending_independent_release_catalog"
    if registered["asset"] != asset:
        return "conflict_fixed_release_component_or_digest"
    return "matched"


def observation_status(run, binding, observations):
    role = binding.get("role")
    if role is None:
        return "pending_input_role"
    if role not in STAGES[run["stage"]][3]:
        return "conflict_input_stage_role"
    observation = observations.get(binding.get("role_evidence_id"))
    if observation is None:
        return "pending_independent_observation"
    if not (observation["run"] == run and observation["binding_id"] == binding["binding_id"]
            and observation["role"] == role and observation["asset"] == binding["asset"]):
        return "conflict_observation_scope"
    return "matched"


def authorization_status(run, binding, decisions):
    decision = decisions.get(binding.get("authorization_id"))
    if decision is None:
        return "pending_authorization_reference"
    scope = {key: run[key] for key in ("stage", "principal_scope", "environment_region")}
    scope["asset"] = binding["asset"]
    if decision["scope"] != scope:
        return "conflict_authorization_scope"
    if "valid_from" not in decision or "expires_at" not in decision:
        return "pending_authorization_time"
    starts = timestamp(decision["valid_from"])
    ends = timestamp(decision["expires_at"])
    occurred = timestamp(run["occurred_at"])
    if starts >= ends:
        return "conflict_authorization_window"
    if not starts <= occurred < ends:
        return "pending_authorization_time"
    if decision["state"] == "deny":
        return "declared_denied"
    if decision["state"] == "conflict":
        return "conflict_authorization_decision"
    if decision["state"] != "allow" or not decision.get("conditions_verified") or not decision.get("evidence_ids"):
        return "pending_authorization_conditions"
    return "matched"


def audit_run_bindings(records, bindings, catalog=None):
    errors = shape_errors(bindings, catalog)
    report = {"status": "invalid", "scope": "candidate_metadata_review", "issues_actual_authorization": False}
    if errors:
        return {**report, "errors": errors}
    indexes, errors = catalog_index(catalog)
    binding_ids = {binding["binding_id"] for binding in bindings["inputs"]}
    if len(binding_ids) != len(bindings["inputs"]):
        errors.append(issue("duplicate_binding_identity", "/bindings/inputs", "Binding IDs must be unique within a run."))
    if errors:
        return {**report, "errors": errors}

    run = bindings["run"]
    run_status, activity = core_run_status(records, run)
    datasets = {dataset["id"]: dataset for dataset in records["dataset"]}
    inputs = [{
        "binding_id": binding["binding_id"],
        "asset_state": asset_status(datasets, activity, binding, indexes["releases"]),
        "observation_state": observation_status(run, binding, indexes["observations"]),
        "authorization_state": authorization_status(run, binding, indexes["decisions"]),
    } for binding in bindings["inputs"]]
    states = {run_status}
    for row in inputs:
        states.update((row["asset_state"], row["observation_state"], row["authorization_state"]))
    if states == {"matched"}:
        status = "matched_for_review"
    elif any(state == "declared_denied" or state.startswith("conflict") for state in states):
        status = "blocked"
    else:
        status = "pending"
    return {**report, "status": status, "run_state": run_status, "inputs": inputs, "errors": []}
