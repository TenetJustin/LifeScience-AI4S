#!/usr/bin/env python3
"""Audit and compose the common Phase 07-A and M1 machine-readable artifacts."""

import argparse
import csv
import json
import subprocess
import sys
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE_KEYWORDS = (
    "enum", "const", "format", "pattern", "minItems", "maxItems", "uniqueItems", "minProperties",
    "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "minLength",
)
OVERLAY_KEYWORDS = (*BASE_KEYWORDS, "additionalProperties", "maxProperties", "default")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def local_path(relative):
    path = (ROOT / relative).resolve()
    require(path.is_relative_to(ROOT) and path.is_file(), f"Invalid catalog path {relative}")
    return path


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def field_key(field):
    return field["record_type"], field["pointer_pattern"]


def removed_field(kind, pointer, prefixes):
    return kind == "dataset" and any(pointer == prefix or pointer.startswith(prefix + "/") for prefix in prefixes)


def compose_dictionary(base, overlay, companion_version):
    effective = deepcopy(base)
    prefixes = overlay["replace_dataset_pointer_prefixes"]
    old = [field for field in base["fields"] if not removed_field(*field_key(field), prefixes)]
    new = old + deepcopy(overlay["fields"])
    require(len({field_key(field) for field in new}) == len(new), "Duplicate effective dictionary path")
    effective["fields"] = new
    effective["dictionary_version"] = overlay["dictionary_version"]
    effective["schema_versions_by_record_type"] = {
        kind: overlay["dictionary_version"] if kind == "dataset" else companion_version
        for kind in base["root_rules"]
    }
    effective["classification_overlay_profile_rules"] = overlay["profile_rules"]
    effective["profile_rules"]["schema_version"] = overlay["dictionary_version"]
    effective["field_groups"]["dataset"]["reuse_and_change"] += [
        "/classification_candidates", "/classification_history", "/classification_references",
    ]
    effective["controlled_enumerations"] = {
        f"{field['record_type']}:{field['pointer_pattern']}": field["enum"]
        for field in new if "enum" in field
    }
    return effective


def find_refs(value):
    if isinstance(value, dict):
        if "$ref" in value:
            yield value["$ref"]
        for child in value.values():
            yield from find_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from find_refs(child)


def check_schema_targets(schemas, dialect):
    addresses = {
        path: node.get("$id", local_path(path).as_uri())
        for path, node in schemas.items()
    }
    require(len(set(addresses.values())) == len(schemas), "Duplicate logical schema ID")
    registry = Registry().with_resources(
        (addresses[path], Resource.from_contents(schema)) for path, schema in schemas.items()
    )
    by_path = {}
    for relative, schema in schemas.items():
        require(schema["$schema"] == dialect, f"Unexpected dialect {relative}")
        Draft202012Validator.check_schema(schema)
        refs = list(find_refs(schema))
        resolver = registry.resolver(base_uri=addresses[relative])
        for reference in refs:
            resolver.lookup(reference)
        by_path[relative] = len(refs)
    return registry, by_path


def schema_paths(node, resolver, path="", required=True, branch=None, emit=True):
    if "$ref" in node:
        target = resolver.lookup(node["$ref"])
        resolver = target.resolver
        node = {**target.contents, **{key: value for key, value in node.items() if key != "$ref" and value}}
    if path and emit:
        yield path, (node, required, branch)
    for name, child in node.get("properties", {}).items():
        yield from schema_paths(child, resolver, f"{path}/{name}", name in node.get("required", []), branch)
    if "items" in node:
        yield from schema_paths(node["items"], resolver, f"{path}/*", True, branch)
    for alternative in node.get("oneOf", []):
        kind = alternative["properties"]["kind"]["const"]
        yield from schema_paths(alternative, resolver, path, required, kind, emit=False)


def check_dictionary(fields, active, registry, overlay_keys=()):
    expected = defaultdict(list)
    for kind, schema in active.items():
        resolver = registry.resolver(base_uri=schema["$id"])
        for pointer, declaration in schema_paths(schema, resolver):
            expected[kind, pointer].append(declaration)
    actual = {field_key(field): field for field in fields}
    require(len(actual) == len(fields), "Duplicate dictionary path")
    require(expected.keys() == actual.keys(),
            f"Unmatched dictionary paths: {sorted(expected.keys() ^ actual.keys())}")

    comparisons = defaultdict(int)
    history = expected.get(("dataset", "/classification_history/*"), [])
    history_branches = {part["properties"]["kind"]["const"] for part in history[0][0]["oneOf"]} if history else set()
    for key, declarations in expected.items():
        row = actual[key]
        node, _, branch = declarations[0]
        overlay = key in overlay_keys
        properties = OVERLAY_KEYWORDS if overlay else BASE_KEYWORDS
        metadata = {rule: node[rule] for rule in properties if rule in node}
        inferred_type = node.get("type", "constant" if "const" in node else "object")
        if overlay and "enum" in metadata and "type" not in node:
            inferred_type = "string"
        if len(declarations) > 1 and key[1].endswith("/kind"):
            inferred_type = "string"
            metadata = {"enum": [item["const"] for item, _, _ in declarations]}
        else:
            for alternate, _, _ in declarations[1:]:
                require(node == alternate, f"Ambiguous path constraints at {key}")

        if branch:
            applicable = [condition for _, _, condition in declarations]
            required_when = [condition for _, required, condition in declarations if required]
            if set(applicable) != history_branches:
                metadata["applicable_when"] = {"kind": applicable}
            if required_when and set(required_when) != history_branches:
                metadata["required_when"] = {"kind": required_when}
            required = set(required_when) == history_branches
        else:
            required = all(is_required for _, is_required, _ in declarations)
        for schema_name, dictionary_name in (("oneOf", "one_of"), ("anyOf", "any_of"), ("allOf", "conditional_rules")):
            if schema_name in node:
                metadata[dictionary_name] = node[schema_name]
        require(row["definition"] and row["release_evidence"], f"Missing field description at {key}")
        require(row["type"] == inferred_type, f"Wrong type at {key}: {row['type']!r} != {inferred_type!r}")
        require(row["required_in_parent"] is required, f"Wrong requiredness at {key}")
        restricted_keys = set(properties) | {"applicable_when", "required_when", "one_of", "any_of", "conditional_rules"}
        require({name: row[name] for name in restricted_keys if name in row} == metadata,
                f"Dictionary vocabulary or cardinality drift at {key}")
        for rule in metadata:
            comparisons[rule] += 1
    return {"paths": len(actual), "keywords": dict(sorted(comparisons.items()))}


def check_auxiliary_dictionary(dictionary, active):
    rows = dictionary["fields"]
    enums = {f"{row['record_type']}:{row['pointer_pattern']}": row["enum"] for row in rows if "enum" in row}
    require(enums == dictionary["controlled_enumerations"], "Controlled enumeration index drift")
    root_rules = {
        kind: {key: schema[key] for key in ("required", "anyOf", "allOf") if key in schema}
        for kind, schema in active.items()
    }
    require(dictionary["root_rules"] == root_rules, "Root dictionary rules disagree with active schemas")
    unit_paths = [row for row in rows if row["pointer_pattern"].rsplit("/", 1)[-1] in
                  {"unit", "unit_system", "raw_unit", "normalized_unit"}]
    keys = {field_key(field) for field in rows}
    for kind, groups in dictionary["field_groups"].items():
        require(all((kind, path) in keys for group in groups.values() for path in group),
                f"Unresolved dictionary group in {kind}")
    return {"enum_paths": len(enums), "root_records": len(root_rules), "unit_paths": len(unit_paths)}


def replay(path, *arguments):
    output = subprocess.check_output([sys.executable, "-B", str(local_path(path)), *arguments], cwd=ROOT)
    return json.loads(output)


def check_version_defaults(base_path, candidate):
    m1_directory = local_path(candidate["validator"]).parent
    sys.path.insert(0, str(m1_directory))
    from validate import M1Validator, original

    legacy = original.load_json(base_path / "validation_cases.json")["fixtures"]["neon_release"]
    migrated = deepcopy(legacy)
    for dataset in migrated["records"]["dataset"]:
        dataset["schema_version"] = "0.2.0-m1"
    old = original.BundleValidator(base_path)
    new = M1Validator()
    checks = {
        "original_accepts_original": not old.validate(legacy),
        "m1_accepts_migrated_without_optional_sidecar": not new.validate(migrated),
        "m1_rejects_wrong_dataset_schema_version": {item["code"] for item in new.validate(legacy)} == {"schema"},
        "original_rejects_wrong_dataset_schema_version": {item["code"] for item in old.validate(migrated)} == {"schema"},
    }
    require(all(checks.values()), "Default version compatibility drift")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--effective-dictionary", action="store_true",
                        help="Emit the audited effective M1 dictionary instead of the full replay report.")
    args = parser.parse_args()
    catalog = load(HERE / "catalog.json")
    base, candidate = (catalog["editions"][version] for version in ("0.1.0", "0.2.0-m1"))
    original_paths = {kind: f"{base['schema_root']}/{kind}.schema.json" for kind in base["records"]}
    optional = candidate["optional_run_input_audit"]
    schema_paths_to_load = list(original_paths.values()) + [
        candidate["dataset_schema"], candidate["formal_registry_schema"],
        optional["binding_schema"], optional["independent_catalog_schema"],
    ]
    schemas = {relative: load(local_path(relative)) for relative in schema_paths_to_load}
    registry, references = check_schema_targets(schemas, catalog["schema_dialect"])
    active_base = {kind: schemas[path] for kind, path in original_paths.items()}
    active_m1 = {**active_base, "dataset": schemas[candidate["dataset_schema"]]}
    base_dictionary_path = local_path(base["dictionary"])
    base_dictionary = load(base_dictionary_path)
    overlay = load(local_path(candidate["dictionary_overlay"]))
    require(overlay["base_dictionary_sha256"] == digest(base_dictionary_path), "Preserved dictionary hash drift")
    require(overlay["schema_sha256"] == digest(local_path(candidate["dataset_schema"])), "M1 dictionary input schema drift")
    effective = compose_dictionary(base_dictionary, overlay, candidate["companion_record_edition"])
    contracts = {}
    for version, dictionary, active, overlay_keys in (
        ("0.1.0", base_dictionary, active_base, ()),
        ("0.2.0-m1", effective, active_m1, {field_key(field) for field in overlay["fields"]}),
    ):
        contracts[version] = {
            **check_dictionary(dictionary["fields"], active, registry, overlay_keys),
            **check_auxiliary_dictionary(dictionary, active),
        }
    if args.effective_dictionary:
        print(json_text(effective), end="")
        return

    provenance = load(local_path(catalog["historical_provenance"]))
    versions = load(local_path(candidate["candidate_version_record"]))
    require(
        (provenance["original_research_version"], provenance["historical_archive_version"],
         provenance["public_repository_edition"])
        == (versions["original_study"], base["historical_archive_edition"], base["public_repository_edition"]),
        "Archive or publication edition label drift",
    )
    require(versions["candidate_dataset_schema"] == effective["dictionary_version"], "M1 candidate edition drift")
    require(versions["release_status"] == "research_candidate", "M1 must be tracked as candidate here")
    formal = load(local_path(candidate["formal_registry"]))
    Draft202012Validator(schemas[candidate["formal_registry_schema"]], registry=registry).validate(formal)

    with local_path(base["standard_field_mapping"]).open(encoding="utf-8-sig", newline="") as stream:
        mappings = list(csv.DictReader(stream))
    current_fields = {f"{kind}:{pointer}" for kind, pointer in map(field_key, effective["fields"])}
    require(all(set(filter(None, row["local_field"].split("|"))) <= current_fields for row in mappings),
            "A source standards mapping lacks an address in the effective general dictionary")
    base_path = local_path(base["validator"]).parent
    compatibility = check_version_defaults(base_path, candidate)
    public = replay(base["public_recheck"])
    m1 = replay(candidate["recheck"])
    run = replay(optional["recheck"])
    require(public["passed"] and m1["passed"] and run["cli"]["passed"], "A version replay failed")
    compiled = json_text(effective).encode("utf-8")
    print(json_text({
        "baseline": catalog["baseline"], "task_id": catalog["task_id"],
        "dictionary_contracts": contracts, "effective_dictionary_sha256": sha256(compiled).hexdigest(),
        "artifact_sha256": {path: digest(local_path(path)) for path in (
            *schema_paths_to_load, base["dictionary"], candidate["dictionary_overlay"],
            base["standard_field_mapping"], candidate["formal_registry"],
        )},
        "schema_documents": len(schemas), "schema_reference_occurrences": sum(references.values()),
        "reference_occurrences_by_schema": references, "standards_mapping_rows_resolved": len(mappings),
        "default_version_checks": compatibility, "formal_registry_publications": len(formal["publications"]),
        "historical_cases": public["validator_report"]["summary"],
        "m1_inherited_cases": m1["migrated_cases"],
        "m1_classification_cases": {"passed": sum(row["passed"] for row in m1["classification_cases"]),
                                    "total": len(m1["classification_cases"])},
        "run_binding_draft_cases": run["draft_replay"],
        "optional_run_binding_cases": {key: run["synthetic_integration"][key] for key in ("passed", "total")},
        "g2": "open", "g3": "open", "passed": True,
    }), end="")


if __name__ == "__main__":
    main()
