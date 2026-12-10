#!/usr/bin/env python3
"""Replay supported entity relations and demonstrate M1's remaining role-binding gaps."""

import sys
from copy import deepcopy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M1 = ROOT / "01_research/phase_07a/m1"
sys.path.insert(0, str(M1))
from validate import M1Validator, original


def point(kind, identifier):
    return {"record_type": kind, "record_id": identifier}


def identifier(value):
    return {"scheme": "repository_key", "value": value, "scope": "record", "authority": "Fixture"}


def synthetic(version):
    names = {"obs": "counted-observations", "pred": "predicted-counts"}
    assets = [{
        "id": name, "schema_version": version, "title": name, "asset_kind": "dataset",
        "identifiers": [identifier(name)],
        "source": {"name": "Synthetic", "record_url": f"https://example.invalid/{name}"},
    } for name in names.values()]
    assets[0]["research_context"] = {"objects": [{"entity_id": "specimen-one", "role": "sample"}]}
    entities = [{
        "id": name, "schema_version": "0.1.0", "label": name, "entity_kind": kind,
        "identifiers": [identifier(name)],
    } for name, kind in (
        ("specimen-one", "sample"), ("assay-one", "experiment"),
        ("assay-two", "experiment"), ("model-one", "model"), ("model-two", "model"),
    )]
    activity = {
        "id": "make-predictions", "schema_version": "0.1.0", "activity_kind": "computation",
        "label": "Mock computation", "method": "Fixture only",
        "agents": [{"name": "Fixture", "role": "software"}],
        "inputs": [point("dataset", names["obs"]), point("scientific_entity", "model-one")],
        "outputs": [point("dataset", names["pred"])],
    }

    def relation(name, subject, predicate, target, epistemic, **specific):
        return {
            "id": name, "schema_version": "0.1.0", "subject": subject, "predicate": predicate,
            "object": target, "epistemic_type": epistemic,
            "context": {"scope": "Synthetic fixture", "method": "Fixture only", **specific},
        }

    relations = [
        relation("entity-edge", point("dataset", names["obs"]), "about_entity",
                 point("scientific_entity", "specimen-one"), "human_curation"),
        relation("assay-edge", point("dataset", names["obs"]), "measured_in",
                 point("scientific_entity", "assay-one"), "experimental_measurement", experiment_id="assay-one"),
        relation("prediction-edge", point("dataset", names["pred"]), "predicts",
                 point("scientific_entity", "specimen-one"), "model_prediction", model_id="model-one"),
        relation("output-edge", point("dataset", names["pred"]), "generated_by",
                 point("provenance", activity["id"]), "provenance_statement"),
    ]
    return {"profile": "internal", "records": {
        "dataset": assets, "scientific_entity": entities, "relationship": relations,
        "provenance": [activity], "access_policy": [], "evidence": [],
    }}


def run_synthetic(validator, version):
    base = synthetic(version)
    cases = []

    def run(name, scope, expected, mutate=None):
        sample = deepcopy(base)
        if mutate is not None:
            mutate(sample["records"])
        found = sorted({error["code"] for error in validator.validate(sample)})
        cases.append({
            "case": name, "scope": scope, "expected_current_diagnostics": expected,
            "actual_diagnostics": found, "matches_recorded_behavior": expected == found,
        })

    def reverse_entity(records):
        edge = records["relationship"][0]
        edge["subject"], edge["object"] = edge["object"], edge["subject"]

    def sample_role_to_model(records):
        records["dataset"][0]["research_context"]["objects"][0]["entity_id"] = "model-one"

    def assay_context_missing(records):
        records["relationship"][1]["context"].pop("experiment_id")

    def assay_context_to_model(records):
        records["relationship"][1]["context"]["experiment_id"] = "model-one"

    def stale_assay_context(records):
        records["relationship"][1]["context"]["experiment_id"] = "assay-two"

    def use_model_as_measurement(records):
        records["relationship"][2]["epistemic_type"] = "experimental_measurement"

    def sample_as_model(records):
        records["relationship"][2]["context"]["model_id"] = "specimen-one"

    def unlisted_generation_output(records):
        records["provenance"][0]["outputs"] = [point("scientific_entity", "model-two")]

    def unrelated_model(records):
        records["provenance"][0]["inputs"][1]["record_id"] = "model-two"

    def documented_use_only(records):
        records["dataset"][0]["ai_uses"] = [{
            "purpose": "training", "role": "input", "qualification": "documented_asserted",
            "context": "Synthetic suitability metadata with no run reference",
        }]
        records["provenance"] = []
        records["relationship"] = [row for row in records["relationship"] if row["id"] != "output-edge"]

    run("coherent_typed_reference_shapes", "positive", [])
    run("about_entity_reverse_direction", "negative_enforced", ["endpoint_kind"], reverse_entity)
    run("sample_role_targets_model", "negative_enforced", ["reference"], sample_role_to_model)
    run("assay_context_missing", "negative_enforced", ["schema"], assay_context_missing)
    run("assay_context_targets_model", "negative_enforced", ["reference"], assay_context_to_model)
    run("experiment_endpoint_disagrees_with_experiment_context", "gap_reproduction", [], stale_assay_context)
    run("prediction_disguised_as_measurement", "negative_enforced", ["schema"], use_model_as_measurement)
    run("prediction_context_targets_sample", "negative_enforced", ["reference"], sample_as_model)
    run("generation_activity_was_not_an_output", "negative_enforced", ["generation_link"], unlisted_generation_output)
    run("model_statement_and_production_inputs_disagree", "gap_reproduction", [], unrelated_model)
    run("ai_use_assertion_without_model_run", "suitability_only", [], documented_use_only)
    return cases


def check_observed_event(validator, version, suite, source):
    fixture = deepcopy(suite["fixtures"]["ebird_release"])
    for asset in fixture["records"]["dataset"]:
        asset["schema_version"] = version
    relation = next(edge for edge in fixture["records"]["relationship"] if edge["predicate"] == "observed_in")
    entities = {record["id"]: record for record in fixture["records"]["scientific_entity"]}
    fields = source["observed"]
    assert entities[relation["subject"]["record_id"]]["identifiers"][0]["value"] == str(fields["taxonKey"])
    assert entities[relation["object"]["record_id"]]["identifiers"][0]["value"] == fields["eventID"]
    assert relation["context"]["sampling_event_id"] == relation["object"]["record_id"]
    assert relation["context"]["occurrence_status"] == fields["occurrenceStatus"].lower()
    assert fields["datasetKey"] in entities[relation["object"]["record_id"]]["identifiers"][0]["authority"]
    diagnostics = sorted({error["code"] for error in validator.validate(fixture)})
    return {
        "case": "official_gbif_taxon_event_relationship", "scope": "archived_release_with_source_recheck",
        "expected_current_diagnostics": [], "actual_diagnostics": diagnostics,
        "matches_recorded_behavior": not diagnostics,
    }


def main():
    rules = original.load_json(HERE / "relation_rules.json")
    sources = original.load_json(HERE / "source_receipts.json")
    assert all(source["status"] == 200 and source["bytes"] > 0 for source in sources.values())
    assert all(set(rule["sources"]) <= sources.keys() for rule in rules["relations"])
    suite = original.load_json(original.ROOT / "validation_cases.json")
    results = {}
    for version, validator in {"0.1.0": original.BundleValidator(original.ROOT), "0.2.0-m1": M1Validator()}.items():
        results[version] = run_synthetic(validator, version) + [
            check_observed_event(validator, version, suite, sources["GBIF-OCC"]),
        ]
    rows = [result for values in results.values() for result in values]
    agrees = sum(row["matches_recorded_behavior"] for row in rows)
    print(original.json_text({
        "baseline": rules["baseline"], "task_id": rules["task_id"], "task_recommendation": "partial",
        "observations": len(rows), "behavior_reproduced": agrees,
        "gap_reproductions": sum(row["scope"] == "gap_reproduction" for row in rows),
        "results": results, "gates": rules["gates"],
    }), end="")
    return 0 if agrees == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
