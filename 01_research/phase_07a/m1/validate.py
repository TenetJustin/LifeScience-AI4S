"""Validate M1 dataset metadata with the original Phase 07-A bundle checks."""

import argparse
import importlib.util
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from build_schema import HERE, UPSTREAM, VERSION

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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    validator = M1Validator()
    try:
        errors = validator.validate(original.load_json(args.bundle))
    except ValueError as error:
        errors = [{"code": "invalid_json", "message": str(error)}]
    print(original.json_text({"dataset_schema_version": VERSION, "passed": not errors, "errors": errors}), end="")
    raise SystemExit(bool(errors))
