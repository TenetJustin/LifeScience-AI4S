"""Validate M1 dataset metadata with the original Phase 07-A bundle checks."""

import argparse
import importlib.util
from collections import defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from build_schema import HERE, UPSTREAM, VERSION
from run_bindings import audit_run_bindings

ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("phase07a_original", UPSTREAM / "validate.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)


class M1Validator(original.BundleValidator):
    def __init__(self, formal_registry=None, research_nodes=None):
        super().__init__(UPSTREAM)
        self.schemas["dataset"] = original.load_json(HERE / "dataset.schema.json")
        sources = Registry().with_resources(
            (schema["$id"], Resource.from_contents(schema)) for schema in self.schemas.values()
        )
        base_checker = self.validators["dataset"].format_checker
        Draft202012Validator.check_schema(self.schemas["dataset"])
        self.validators["dataset"] = Draft202012Validator(
            self.schemas["dataset"], registry=sources, format_checker=base_checker
        )
        if formal_registry is None:
            formal_registry = original.load_json(ROOT / "04_standards/m1/formal_classification_registry.json")
        shape = original.load_json(HERE / "formal_classification_registry.schema.json")
        Draft202012Validator(shape, format_checker=FormatChecker()).validate(formal_registry)
        self.publications = {}
        versions = set()
        for publication in formal_registry["publications"]:
            key = publication["registry_id"]
            edition = publication["scheme"], publication["scheme_version"]
            if key in self.publications or edition in versions:
                raise ValueError(f"Duplicate formal registry identity: {key} / {edition}")
            versions.add(edition)
            self.publications[key] = publication
        if research_nodes is None:
            versions = {
                "phase03-v1.0": ROOT / "02_taxonomy/phase_03/review/definitions.json",
                "m1-draft.1": ROOT / "02_taxonomy/m1/candidate_nodes.json",
            }
            research_nodes = {
                version: {n["node_id"]: n["scheme"] for n in original.load_json(path)["nodes"]}
                for version, path in versions.items()
            }
        self.research_nodes = research_nodes

    def validate(self, bundle):
        errors = super().validate(bundle)
        if any(issue["code"] in {"bundle_shape", "schema"} for issue in errors):
            return errors
        for index, dataset in enumerate(bundle["records"]["dataset"]):
            path = f"/records/dataset/{index}"
            errors.extend(self.classification_errors(dataset, path))
            if bundle["profile"] == "release" and dataset.get("classification_candidates"):
                errors.append(dict(
                    code="classification_candidate_release",
                    location=f"{path}/classification_candidates",
                    message="Research candidates may only appear in internal asset records.",
                ))
        errors.extend(self.relation_consistency_errors(bundle["records"]))
        return errors

    def validate_with_run_bindings(self, bundle, bindings, catalog=None):
        errors = self.validate(bundle)
        if errors:
            return {
                "passed": False,
                "bundle_valid": False,
                "errors": errors,
                "run_binding_audit": {
                    "status": "not_checked",
                    "scope": "candidate_metadata_review",
                    "issues_actual_authorization": False,
                },
            }
        audit = audit_run_bindings(bundle["records"], bindings, catalog)
        return {
            "passed": audit["status"] == "matched_for_review",
            "bundle_valid": True,
            "errors": [],
            "run_binding_audit": audit,
        }

    @staticmethod
    def relation_consistency_errors(records):
        datasets = {record["id"]: record for record in records["dataset"]}
        entity_kinds = {record["id"]: record["entity_kind"] for record in records["scientific_entity"]}
        prediction_datasets = {
            key for key, dataset in datasets.items() if dataset.get("content", {}).get("origin_types") == ["ai_prediction"]
        }
        generation_models = prediction_generation_models(records, prediction_datasets, entity_kinds)
        errors = []
        for index, edge in enumerate(records["relationship"]):
            subject = edge["subject"]
            if subject["record_type"] != "dataset" or subject["record_id"] not in datasets:
                continue

            path = f"/records/relationship/{index}/context"
            target = edge["object"]
            context = edge["context"]
            if edge["predicate"] == "measured_in" and target["record_type"] == "scientific_entity":
                experiment = context.get("experiment_id")
                target_id = target["record_id"]
                if (experiment != target_id
                        and entity_kinds.get(experiment) == entity_kinds.get(target_id) == "experiment"):
                    errors.append(dict(
                        code="experiment_reference_conflict",
                        location=f"{path}/experiment_id",
                        message="The direct measurement target and explicit experiment context must agree.",
                    ))
            if edge["predicate"] == "predicts":
                model = context.get("model_id")
                models_by_activity = generation_models.get(subject["record_id"])
                if (entity_kinds.get(model) == "model" and models_by_activity
                        and all(models and model not in models for models in models_by_activity)):
                    errors.append(dict(
                        code="prediction_model_conflict",
                        location=f"{path}/model_id",
                        message="Declared generators of this prediction dataset list other model inputs only.",
                    ))
        return errors

    def classification_errors(self, dataset, path):
        errors = []

        def report(code, location, message):
            errors.append(dict(code=code, location=path + location, message=message))

        def formal(slot, scheme, location, primary):
            edition = self.publications.get(slot["registry_id"])
            if edition is None:
                report("classification_registry", location, "Reference is absent from the formal registry.")
            elif (edition["scheme"], edition["scheme_version"]) != (scheme, slot["scheme_version"]):
                report("classification_version", location, "Scheme and version must match the registry publication.")
            elif primary and edition["state"] != "published":
                report("classification_inactive", location, "A retired edition may only be referenced as history.")
            elif slot["code"] not in edition["codes"]:
                report("classification_code", location, "The code is absent from this exact edition.")

        for scheme, slot in dataset.get("classification", {}).items():
            formal(slot, scheme, f"/classification/{scheme}", True)
        for name in ("classification_candidates", "classification_history", "classification_references"):
            for index, item in enumerate(dataset.get(name, [])):
                location = f"/{name}/{index}"
                if item.get("kind") == "previous_formal":
                    formal(item, item["scheme"], location, False)
                elif self.research_nodes[item["taxonomy_version"]].get(item["node_id"]) != item["scheme"]:
                    report("classification_research_path", location, "Candidate node, track and version must match.")
        return errors


def prediction_generation_models(records, prediction_datasets, entity_kinds):
    activities = {activity["id"]: activity for activity in records["provenance"]}
    input_records = {
        (collection, record["id"])
        for collection in ("dataset", "scientific_entity")
        for record in records[collection]
    }
    by_dataset = defaultdict(list)
    for edge in records["relationship"]:
        subject, target = edge["subject"], edge["object"]
        asset_id = subject["record_id"]
        if (edge["predicate"] != "generated_by" or subject["record_type"] != "dataset"
                or asset_id not in prediction_datasets):
            continue

        activity = activities.get(target["record_id"]) if target["record_type"] == "provenance" else None
        if not activity or activity["activity_kind"] != "computation" or subject not in activity.get("outputs", []):
            by_dataset[asset_id].append(set())
            continue

        inputs = {(item["record_type"], item["record_id"]) for item in activity.get("inputs", [])}
        models = {
            identifier for kind, identifier in inputs
            if kind == "scientific_entity" and entity_kinds.get(identifier) == "model"
        }
        by_dataset[asset_id].append(models if inputs <= input_records else set())
    return by_dataset


def validate_with_quantities(validator, args):
    from quantity_semantics import audit_quantities, load_native_and_exact, unavailable

    bundle, exact = load_native_and_exact(args.bundle)
    if args.run_bindings:
        bindings = original.load_json(args.run_bindings)
        catalog = original.load_json(args.run_binding_catalog) if args.run_binding_catalog else None
        result = validator.validate_with_run_bindings(bundle, bindings, catalog)
    else:
        errors = validator.validate(bundle)
        result = {"passed": not errors, "bundle_valid": not errors, "errors": errors}
    context = original.load_json(args.quantity_context)
    audit = audit_quantities(exact, context) if result["bundle_valid"] else unavailable()
    result["quantity_audit"] = audit
    result["passed"] = result["passed"] and audit["status"] in {"bounded_check_passed", "not_applicable"}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--run-bindings", type=Path, help="Audit a candidate run binding sidecar.")
    parser.add_argument("--run-binding-catalog", type=Path, help="Independently supplied references for the sidecar audit.")
    parser.add_argument("--quantity-context", type=Path, help="Opt into the bounded research quantity audit with this JSON context.")
    args = parser.parse_args()
    if args.run_binding_catalog and not args.run_bindings:
        parser.error("--run-binding-catalog requires --run-bindings")
    validator = M1Validator()
    if args.quantity_context:
        try:
            result = validate_with_quantities(validator, args)
        except (ValueError, OSError) as error:
            from quantity_semantics import unavailable

            result = {"passed": False, "bundle_valid": None,
                      "errors": [{"code": "invalid_quantity_input", "message": str(error)}],
                      "quantity_audit": unavailable()}
        print(original.json_text({"dataset_schema_version": VERSION, **result}), end="")
        raise SystemExit(not result["passed"])
    if args.run_bindings:
        try:
            bundle = original.load_json(args.bundle)
            bindings = original.load_json(args.run_bindings)
            catalog = original.load_json(args.run_binding_catalog) if args.run_binding_catalog else None
            result = validator.validate_with_run_bindings(bundle, bindings, catalog)
        except (ValueError, OSError) as error:
            result = {
                "passed": False,
                "bundle_valid": None,
                "errors": [{"code": "invalid_run_binding_input", "message": str(error)}],
                "run_binding_audit": {
                    "status": "not_checked", "scope": "candidate_metadata_review", "issues_actual_authorization": False,
                },
            }
        print(original.json_text({"dataset_schema_version": VERSION, **result}), end="")
        raise SystemExit(not result["passed"])
    try:
        errors = validator.validate(original.load_json(args.bundle))
    except ValueError as error:
        errors = [{"code": "invalid_json", "message": str(error)}]
    print(original.json_text({"dataset_schema_version": VERSION, "passed": not errors, "errors": errors}), end="")
    raise SystemExit(bool(errors))
