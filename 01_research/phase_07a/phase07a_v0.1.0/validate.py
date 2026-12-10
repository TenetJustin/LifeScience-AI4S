#!/usr/bin/env python3
"""Validate Phase 07-A records, evidence, and release bundles offline."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from importlib.metadata import version
import json
import math
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent
RECORD_TYPES = ("dataset", "scientific_entity", "relationship", "access_policy", "provenance")
SCHEMA_TYPES = (*RECORD_TYPES, "evidence")
PUBLISHABLE_BASES = {"source_statement", "direct_observation"}
UNSET = object()


def load_json(path):
    def unique_pairs(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError(f"Duplicate JSON key {key!r} in {path}")
            value[key] = item
        return value

    def invalid_number(token):
        raise ValueError(f"Invalid JSON number {token!r} in {path}")

    def finite_number(token):
        value = float(token)
        if not math.isfinite(value):
            invalid_number(token)
        return value

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=invalid_number, parse_float=finite_number)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def dump_json(path, value):
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(json_text(value))
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def encode_pointer(parts):
    return "".join("/" + str(part).replace("~", "~0").replace("/", "~1") for part in parts)


def resolve_pointer(value, pointer):
    for token in pointer.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and token in value:
            value = value[token]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and len(token) <= len(str(len(value))) and int(token) < len(value):
            value = value[int(token)]
        else:
            return UNSET
    return value


def leaves(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, (*path, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from leaves(item, (*path, index))
    else:
        yield path, value


def same_value(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    return left == right


def time_value(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def valid_timestamp(value):
    if not isinstance(value, str):
        return True
    if not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])",
        value,
    ):
        return False
    time_value(value)
    return True


def valid_uri(value):
    if not isinstance(value, str):
        return True
    if not re.fullmatch(r"[!-~]+", value) or re.search(r'[<>"{}|\\^`]|%(?![0-9a-fA-F]{2})', value):
        return False
    parts = urlsplit(value)
    if not parts.scheme:
        return False
    if parts.scheme in {"http", "https", "ftp", "sftp", "s3", "gs", "az", "globus", "ipfs"}:
        return bool(parts.hostname) and parts.port != 0 and not (parts.username or parts.password)
    return bool(parts.path or parts.netloc)


def graph_cycle(graph):
    incoming = dict.fromkeys(graph, 0)
    for neighbors in graph.values():
        for neighbor in neighbors:
            incoming[neighbor] = incoming.get(neighbor, 0) + 1
    unvisited = [key for key, count in incoming.items() if count == 0]
    removed = 0
    while unvisited:
        key = unvisited.pop()
        removed += 1
        for neighbor in graph.get(key, ()):
            incoming[neighbor] -= 1
            if incoming[neighbor] == 0:
                unvisited.append(neighbor)
    return removed != len(incoming)


def check_artifact_contract(root, runner, suite):
    registry = load_json(root / "metadata_standards_registry.json")
    dictionary = load_json(root / "common_metadata_dictionary.json")
    fields = {(entry["record_type"], entry["pointer_pattern"]) for entry in dictionary["fields"]}
    standards = {entry["id"]: entry for entry in registry["standards"]}
    errors = []
    if len(standards) != len(registry["standards"]):
        errors.append("Duplicate standard ID.")
    if len(fields) != len(dictionary["fields"]):
        errors.append("Duplicate field dictionary pointer.")

    def schema_properties(schema, kind, pointer=""):
        if "$ref" in schema:
            filename, _, fragment = schema["$ref"].partition("#")
            kind = filename.removesuffix(".schema.json") or kind
            schema = resolve_pointer(runner.schemas[kind], fragment)
        for key, child in schema.get("properties", {}).items():
            segment = pointer + encode_pointer((key,))
            yield segment
            yield from schema_properties(child, kind, segment)
        if "items" in schema:
            segment = pointer + "/*"
            yield segment
            yield from schema_properties(schema["items"], kind, segment)

    schema_fields = {(kind, path) for kind, schema in runner.schemas.items() for path in schema_properties(schema, kind)}
    if fields != schema_fields:
        errors.append("Field dictionary and schema property sets differ.")
    with (root / "standard_field_mapping.csv").open(encoding="utf-8-sig", newline="") as stream:
        mappings = list(csv.DictReader(stream))
    definition_pairs = {(kind, definition["field"]) for kind, value in standards.items()
                        for definition in value["field_definitions"]}
    mapping_pairs = set()
    for row in mappings:
        identity = (row["standard_id"], row["external_field"])
        mapping_pairs.add(identity)
        standard = standards.get(identity[0])
        if not standard or row["standard_version"] != standard["applicable_version"]:
            errors.append(f"{identity}: unknown standard or version mismatch.")
        elif row["evidence_url"] not in {record["url"] for record in standard["evidence"]}:
            errors.append(f"{identity}: source is absent from the corresponding registry entry.")
        for pointer in filter(None, row["local_field"].split("|")):
            kind, _, path = pointer.partition(":")
            if (kind, path) not in fields:
                errors.append(f"{identity}: unknown local field {pointer!r}.")
    if mapping_pairs != definition_pairs or len(mapping_pairs) != len(mappings):
        errors.append("Mapping rows and registry field definitions differ.")

    receipts = {(item["url"], item.get("sha256"), item["retrieved_at"])
                for item in suite["fixture_source_receipts"].values()}
    for fixture in suite["fixtures"].values():
        for evidence in fixture["records"]["evidence"]:
            for source in evidence.get("sources", []):
                if (source["url"], source.get("sha256"), source["retrieved_at"]) not in receipts:
                    errors.append(f"{evidence['id']}: fixture evidence source receipt is missing.")
    return {"passed": not errors, "errors": errors, "standards": len(standards),
            "mapped_fields": len(mappings), "dictionary_fields": len(fields),
            "controlled_enum_locations": len(dictionary["controlled_enumerations"]),
            "fixture_source_receipts": len(receipts)}


class BundleValidator:
    def __init__(self, root):
        self.schemas = {kind: load_json(root / f"{kind}.schema.json") for kind in SCHEMA_TYPES}
        registry = Registry().with_resources(
            (schema["$id"], Resource.from_contents(schema)) for schema in self.schemas.values()
        )
        for schema in self.schemas.values():
            Draft202012Validator.check_schema(schema)
            for path, value in leaves(schema):
                if path[-1] == "$ref":
                    target = registry.resolver(schema["$id"]).lookup(value).contents
                    if not isinstance(target, (dict, bool)):
                        raise ValueError(f"Invalid Schema target {value!r}")
        checker = FormatChecker()
        checker.checks("date-time", raises=ValueError)(valid_timestamp)
        checker.checks("uri", raises=ValueError)(valid_uri)
        self.validators = {
            kind: Draft202012Validator(schema, registry=registry, format_checker=checker)
            for kind, schema in self.schemas.items()
        }
        self.standards = {
            entry["id"] for entry in load_json(root / "metadata_standards_registry.json")["standards"]
        }

    def validate(self, bundle):
        errors = []

        def issue(code, location, message):
            errors.append({"code": code, "location": location, "message": message})

        if (not isinstance(bundle, dict) or set(bundle) != {"profile", "records"}
                or bundle["profile"] not in ("internal", "release") or not isinstance(bundle["records"], dict)
                or set(bundle["records"]) != set(SCHEMA_TYPES)):
            issue("bundle_shape", "", "Expected a profile and all six record collections.")
            return errors
        records = bundle["records"]
        index = {}
        for kind, collection in records.items():
            if not isinstance(collection, list):
                issue("bundle_shape", "/records/" + kind, "Record collection must be an array.")
                continue
            for pos, record in enumerate(collection):
                location = f"/records/{kind}/{pos}"
                violations = list(self.validators[kind].iter_errors(record))
                for error in violations:
                    issue("schema", location + encode_pointer(error.absolute_path), error.message)
                if violations:
                    continue
                record_id = record["id"]
                if record_id in index:
                    issue("duplicate_id", location, record_id)
                index[record_id] = (kind, record)
        if errors:
            return errors
        if bundle["profile"] == "release" and not any(records[kind] for kind in RECORD_TYPES):
            issue("empty_release", "/records", "Release needs at least one scientific or asset record.")

        def link(record_id, kind, at, entity_kind=None):
            found_kind, found = index.get(record_id, (None, None))
            if found_kind != kind or (entity_kind and found.get("entity_kind") != entity_kind):
                issue("reference", at, f"{record_id!r} must resolve to {entity_kind or kind}.")
                return {}
            return found

        dataset_graph = defaultdict(set)
        sample_graph = defaultdict(set)
        activities = defaultdict(list)
        for asset in records["dataset"]:
            at = asset["id"]
            seen = set()
            for item in asset["identifiers"]:
                authority = item["authority"].casefold()
                value = item["value"].casefold() if item["scheme"] == "DOI" else item["value"]
                identity = (item["scheme"], authority, value, item["scope"])
                if identity in seen:
                    issue("duplicate_identifier", at, str(identity))
                seen.add(identity)
            for subject in asset.get("research_context", {}).get("objects", []):
                entity_kind = {
                    "organism": "taxon", "tissue": "anatomy", "cell_type": "cell_type",
                    "sample": "sample", "specimen": "sample"
                }.get(subject["role"])
                link(subject["entity_id"], "scientific_entity", at, entity_kind)
            for profile in asset.get("content", {}).get("profiles", []):
                if profile["standard_id"] not in self.standards:
                    issue("unknown_standard", at, profile["standard_id"])
            keys = [dist["key"] for dist in asset.get("distributions", [])]
            if len(set(keys)) != len(keys):
                issue("distribution_key", at, "Distribution keys must be unique per dataset.")
            for policy_id in asset.get("access_policy_ids", []):
                if link(policy_id, "access_policy", at).get("dataset_id") != at:
                    issue("policy_owner", at, policy_id)
            for parent in asset.get("version", {}).get("supersedes", []):
                link(parent, "dataset", at)
                dataset_graph[at].add(parent)
            for scale in asset.get("scale", []):
                number = scale["quantity"]["value"]
                if number < 0 or (scale["metric"] != "bytes" and scale["method"] != "estimate"
                                  and number % 1 != 0):
                    issue("scale_value", at, "Expected a nonnegative size and integral actual counts.")
            if bundle["profile"] == "release":
                for use in asset.get("ai_uses", []):
                    if use["qualification"] == "proposed":
                        issue("proposed_ai_use", at, use["purpose"])

        areas = {"parent_sample_id": "sample", "organism_id": "taxon", "anatomy_id": "anatomy", "cell_type_id": "cell_type"}
        for entity in records["scientific_entity"]:
            at = entity["id"]
            sample = entity.get("sample_context", {})
            for field, expected in areas.items():
                if field in sample:
                    link(sample[field], "scientific_entity", at, expected)
            if "parent_sample_id" in sample:
                sample_graph[at].add(sample["parent_sample_id"])

        for policy in records["access_policy"]:
            at = policy["id"]
            asset = link(policy["dataset_id"], "dataset", at)
            scope = policy["scope"]
            if bundle["profile"] == "release" and not set(policy) & {
                "access_mode", "observations", "licenses", "agreements", "restrictions"
            }:
                issue("empty_release_policy", at, "Release policy needs at least one supported access or rights statement.")
            if asset and at not in asset.get("access_policy_ids", []):
                issue("policy_owner", at, "Dataset must link to its policy.")
            if scope["kind"] == "distribution":
                choices = {entry["key"] for entry in asset.get("distributions", [])}
                if scope["distribution_key"] not in choices:
                    issue("policy_distribution", at, scope["distribution_key"])
            if policy.get("effective_from", "") > policy.get("effective_until", "9999"):
                issue("time_order", at, "Policy starts after its end.")
            for check in policy.get("observations", []):
                http_status = check.get("http_status")
                if check["method"] in ("http_get", "http_head") and urlsplit(check["target"]).scheme not in ("http", "https"):
                    issue("access_observation", at, "HTTP probe needs an HTTP(S) target.")
                if check["method"] in ("http_get", "http_head") and http_status is None and check["status"] != "error":
                    issue("access_observation", at, "HTTP observation needs its response status.")
                if check["status"] == "accessible" and http_status is not None and not 200 <= http_status <= 299:
                    issue("access_observation", at, "Successful HTTP accessibility requires 2xx.")
            determinations = defaultdict(set)
            for restriction in policy.get("restrictions", []):
                if not restriction.get("conditions"):
                    determinations[restriction["action"]].add(restriction["determination"])
            if bundle["profile"] == "release":
                for action, entries in determinations.items():
                    if {"permitted", "prohibited"} <= entries:
                        issue("policy_conflict", at, f"Competing unconditional declarations for {action}.")

        for activity in records["provenance"]:
            at = activity["id"]
            if "started_at" in activity and "ended_at" in activity and time_value(activity["started_at"]) > time_value(activity["ended_at"]):
                issue("time_order", at, "Activity starts after its end.")
            inputs = {p["record_id"] for p in activity.get("inputs", [])}
            outputs = {p["record_id"] for p in activity.get("outputs", [])}
            if inputs & outputs:
                issue("provenance_version", at, "Inputs and outputs must be distinct versioned records.")
            for point in (*activity.get("inputs", []), *activity.get("outputs", [])):
                if point["record_type"] not in ("dataset", "scientific_entity"):
                    issue("endpoint_kind", at, "Provenance inputs and outputs must be datasets or entities.")
                link(point["record_id"], point["record_type"], at)
            for output in outputs:
                activities[output].append(activity)
            for output in outputs & set(index):
                if index[output][0] == "dataset":
                    dataset_graph[output].update(i for i in inputs if i in index and index[i][0] == "dataset")

        expected_endpoints = {
            "cites": (None, "scientific_entity", "literature"),
            "about_entity": ("dataset", "scientific_entity", None),
            "has_sample": (None, "scientific_entity", "sample"),
            "observed_in": ("scientific_entity", "scientific_entity", "sampling_event"),
            "derived_from": ("dataset", "dataset", None),
            "packaged_in": ("dataset", "dataset", None),
            "version_of": ("dataset", "dataset", None),
            "generated_by": (None, "provenance", None),
        }
        for relation in records["relationship"]:
            at = relation["id"]
            left, right = relation["subject"], relation["object"]
            link(left["record_id"], left["record_type"], at)
            link(right["record_id"], right["record_type"], at)
            for field, required_kind in {
                "experiment_id": "experiment", "sample_id": "sample", "model_id": "model",
                "sampling_event_id": "sampling_event",
            }.items():
                if field in relation["context"]:
                    link(relation["context"][field], "scientific_entity", at, required_kind)
            pred = relation["predicate"]
            if "occurrence_status" in relation["context"] and (
                pred != "observed_in" or relation["context"]["sampling_event_id"] != right["record_id"]
            ):
                issue("occurrence_scope", at, "Occurrence status belongs to the identified observation event.")
            if pred in expected_endpoints:
                left_kind, right_kind, entity_kind = expected_endpoints[pred]
                if (left_kind and left_kind != left["record_type"]) or right_kind != right["record_type"]:
                    issue("endpoint_kind", at, pred)
                if entity_kind:
                    link(right["record_id"], right_kind, at, entity_kind)
            if pred in ("derived_from", "version_of"):
                dataset_graph[left["record_id"]].add(right["record_id"])
            if pred == "packaged_in" and left["record_id"] == right["record_id"]:
                issue("endpoint_kind", at, "A package cannot contain itself.")
            if pred == "generated_by" and not any(a["id"] == right["record_id"] for a in activities[left["record_id"]]):
                issue("generation_link", at, "The activity must list the subject as an output.")
        if graph_cycle(dataset_graph):
            issue("derivation_cycle", "/records/dataset", "Dataset version or derivation graph has a cycle.")
        if graph_cycle(sample_graph):
            issue("sample_cycle", "/records/scientific_entity", "Sample parent graph has a cycle.")

        for kind in RECORD_TYPES:
            for record in records[kind]:
                for path, value in leaves(record):
                    if path[-1] == "lower":
                        obj = resolve_pointer(record, encode_pointer(path[:-1]))
                        if isinstance(obj, dict) and "upper" in obj and value > obj["upper"]:
                            issue("interval_order", record["id"] + encode_pointer(path[:-1]), "Lower bound exceeds upper bound.")

        self.validate_evidence(bundle, index, issue)
        return errors

    @staticmethod
    def validate_evidence(bundle, index, issue):
        records = bundle["records"]
        internal = bundle["profile"] == "internal"
        by_target = defaultdict(list)
        for evidence in records["evidence"]:
            at = evidence["id"]
            target = evidence["target"]
            record = index.get(target["record_id"])
            if not record or record[0] != target["record_type"]:
                issue("evidence_target", at, "Target record and collection must exist.")
                continue
            pointer = target["pointer"]
            by_target[(target["record_id"], pointer)].append(evidence)
            actual = resolve_pointer(record[1], pointer)
            if evidence["state"] == "verified":
                if actual is UNSET or isinstance(actual, (dict, list)) or not same_value(actual, evidence["normalized"]):
                    issue("evidence_value", at, "Verified evidence must match the target scalar.")
                if "normalized_unit" in evidence:
                    quantity = resolve_pointer(record[1], pointer.rsplit("/", 1)[0])
                    if not pointer.endswith("/value") or not isinstance(quantity, dict) or quantity.get("unit") != evidence["normalized_unit"]:
                        issue("evidence_unit", at, "Normalized unit does not match the associated quantity.")
                if not same_value(evidence["raw"], evidence["normalized"]) and not evidence.get("normalization"):
                    issue("normalization", at, "A changed raw value needs a normalization rule.")
                if evidence.get("raw_unit") != evidence.get("normalized_unit") and not evidence.get("normalization"):
                    issue("normalization", at, "A changed unit needs a normalization rule.")

            for source in evidence.get("sources", []):
                if time_value(source["retrieved_at"]) > time_value(evidence["reviewed_at"]):
                    issue("time_order", at, "Evidence reviewed before the source was retrieved.")
            resolution = evidence.get("resolution", {})
            predecessors = resolution.get("prev_evidence_ids", [])
            successor = resolution.get("superseded_by_id")
            if resolution.get("decision") == "selected_primary" and evidence["state"] == "verified":
                if internal and not predecessors:
                    issue("conflict_resolution", at, "Selection must cite the older conflict evidence.")
                if not internal and (not resolution.get("audit_reference") or len(evidence["sources"]) < 2):
                    issue("conflict_resolution", at, "Release selection needs an audit reference and competing source locators.")
            for other_id in [*predecessors, *([successor] if successor else [])]:
                other = index.get(other_id)
                if other_id == at or not other or other[0] != "evidence" or other[1]["target"] != target:
                    issue("conflict_resolution", at, f"{other_id!r} must be other evidence for the same field.")
                    continue
                other_evidence = other[1]
                other_resolution = other_evidence.get("resolution", {})
                if other_id == successor and (
                    other_evidence["state"] != "verified" or other_resolution.get("decision") != "selected_primary"
                    or at not in other_resolution.get("prev_evidence_ids", [])
                    or time_value(evidence["reviewed_at"]) >= time_value(other_evidence["reviewed_at"])
                ):
                    issue("conflict_resolution", at, "Successor lacks reciprocal selection or a later review time.")
                if other_id in predecessors and (other_evidence["state"] != "conflict" or
                                                  other_resolution.get("superseded_by_id") != at):
                    issue("conflict_resolution", at, "Previous conflict lacks reciprocal reference.")
            if not internal:
                if evidence["state"] != "verified" or evidence["basis"] not in PUBLISHABLE_BASES:
                    issue("release_evidence", at, "Release evidence must be verified and source-backed or observed.")
                if any(s["source_kind"] == "project_attachment" for s in evidence.get("sources", [])):
                    issue("release_evidence", at, "Phase 05 design input cannot substantiate a release field.")

        if internal:
            return
        for kind in RECORD_TYPES:
            for record in records[kind]:
                for path, _ in leaves(record):
                    if path in (("id",), ("schema_version",)):
                        continue
                    pointer = encode_pointer(path)
                    at = f"{record['id']}{pointer}"
                    matching = by_target[(record["id"], pointer)]
                    if not any(e["state"] == "verified" and e["basis"] in PUBLISHABLE_BASES for e in matching):
                        issue("missing_evidence", at, "Each released scalar field needs source-backed evidence.")
                    for parts in range(1, len(path) + 1):
                        for evidence in by_target[(record["id"], encode_pointer(path[:parts]))]:
                            if evidence["state"] == "conflict":
                                issue("unresolved_conflict", at, evidence["id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, help="Validate one bundle instead of the included fixture suite.")
    parser.add_argument("--release-output", type=Path, help="Write a validated release bundle supplied via --bundle.")
    parser.add_argument("--report", type=Path, help="Write the result JSON to a path.")
    args = parser.parse_args()
    if args.release_output and not args.bundle:
        parser.error("--release-output requires --bundle")
    if args.release_output and (args.release_output.resolve() in {args.bundle.resolve(), (args.report or args.bundle).resolve()}):
        parser.error("--release-output must be distinct from input and report")
    if args.bundle and args.report and args.bundle.resolve() == args.report.resolve():
        parser.error("--report must be distinct from the input")
    runner = BundleValidator(ROOT)
    if args.bundle:
        bundle = load_json(args.bundle)
        errors = runner.validate(bundle)
        if args.release_output and not errors:
            if bundle["profile"] != "release":
                errors.append({"code": "release_profile", "location": "/profile", "message": "Export requires release profile."})
            else:
                dump_json(args.release_output, bundle)
        result = {"passed": not errors, "errors": errors}
    else:
        cases_file = ROOT / "validation_cases.json"
        data = load_json(cases_file)
        result = run_cases(runner, data)
        contract = check_artifact_contract(ROOT, runner, data)
        result["artifact_contract"] = contract
        result["passed"] = result["passed"] and contract["passed"]
        result.update({
            "validator": {"jsonschema": version("jsonschema"), "referencing": version("referencing")},
            "execution": datetime.now().astimezone().isoformat(timespec="seconds"),
            "input_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in
                             (cases_file, ROOT / "metadata_standards_registry.json", Path(__file__),
                              ROOT / "common_metadata_dictionary.json", ROOT / "standard_field_mapping.csv",
                              *(ROOT / f"{kind}.schema.json" for kind in SCHEMA_TYPES))}
        })
    if args.report:
        dump_json(args.report, result)
    elif args.bundle:
        print(json_text(result), end="")
    else:
        print(json_text({k: v for k, v in result.items() if k != "cases"}), end="")
    return 0 if result["passed"] else 1


def run_cases(runner, data):
    from copy import deepcopy

    outcomes = []
    for case in data["cases"]:
        bundle = deepcopy(data["fixtures"][case["fixture"]])
        for operation in case.get("changes", []):
            path = operation["pointer"]
            parent = resolve_pointer(bundle, path.rsplit("/", 1)[0])
            token = path.rsplit("/", 1)[1].replace("~1", "/").replace("~0", "~")
            if isinstance(parent, list) and token != "-":
                token = int(token)
            action = operation["operation"]
            if action == "remove":
                del parent[token]
            elif action == "append":
                parent.append(operation["value"])
            elif action == "set":
                parent[token] = operation["value"]
            else:
                raise ValueError(f"Unknown fixture operation {action!r}")
        errors = runner.validate(bundle)
        expected = case.get("expected_codes", [])
        actual = Counter(error["code"] for error in errors)
        outcomes.append({
            "case_id": case["id"], "fixture": case["fixture"],
            "asset_ids": [a["id"] for a in bundle["records"]["dataset"]],
            "passed": set(expected) == set(actual), "expected_codes": expected,
            "actual_codes": dict(actual), "diagnostics": errors,
        })
    return {
        "passed": all(o["passed"] for o in outcomes),
        "summary": {"cases": len(outcomes), "passed": sum(o["passed"] for o in outcomes),
                    "positive": sum(not o["expected_codes"] for o in outcomes),
                    "negative": sum(bool(o["expected_codes"]) for o in outcomes)},
        "cases": outcomes,
    }


if __name__ == "__main__":
    raise SystemExit(main())
