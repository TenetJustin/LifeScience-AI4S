"""Replay unified-catalog view and identity constraints on synthetic metadata."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UNKNOWN = "pending_evidence"


def identity_decision(observation):
    if not observation["release_id"] or observation["identifier_level"] != "release":
        return "metadata_observation_only"
    if observation["cross_provider_collision"] and not observation["corroborated_exact_release"]:
        return "keep_distinct_pending_reconciliation"
    return "candidate_exact_release"


def public_view(asset, scheme, version):
    view = {"asset_id": asset["asset_id"], "release_id": asset["release_id"], "lifecycle": asset["lifecycle"]}
    if not asset["metadata_public"]:
        return None
    if asset["lifecycle"] == "withdrawn":
        return view
    view["title"] = asset["public_title"]
    assignments = [record for record in asset["classification"]
                   if record["scheme"] == scheme and record["version"] == version
                   and record["release_id"] == asset["release_id"] and record["role"] == "formal"]
    view["selected_primary"] = assignments[0]["node"] if len(assignments) == 1 else UNKNOWN
    view["evidence"] = [
        row["metadata_locator"] for row in asset["components"]
        if row["visibility"] == "catalogue_public" and row["release_id"] == asset["release_id"]
    ]
    view["payload_access"] = UNKNOWN
    return view


def run(cache=None):
    receipts = json.loads((HERE / "source_receipts.json").read_text())
    if len(receipts) != 6 or len({row["id"] for row in receipts}) != 6:
        raise ValueError("source citation scope")
    for row in receipts:
        if row["status"] != 200 or not row["locators"]:
            raise ValueError(f"missing official source: {row['id']}")
        if cache is not None:
            data = (cache / row["id"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != row["sha256"] or len(data) != row["bytes_received"]:
                raise ValueError(f"source changed: {row['id']}")

    baseline_inputs = [
        "01_research/infrastructure_cases/phase13_case_study/case_comparison.json",
        "01_research/phase_07a/m1/dataset.schema.json",
        "01_research/phase_07a/m1/metadata-version.json",
        "11_validation/audit_reports/scientific_entity_relationship_next/model.json",
    ]
    inputs = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in baseline_inputs}
    matched = {"release_id": "fixture:versioned", "identifier_level": "release", "cross_provider_collision": False,
               "corroborated_exact_release": False}
    release_id = "fixture:versioned"
    a = {"scheme": "A", "version": "A-future-fixture", "release_id": release_id, "node": "fixture-a", "role": "formal"}
    asset = {"asset_id": "synthetic-asset", "release_id": release_id, "lifecycle": "available",
             "public_title": "Fixture observation", "metadata_public": True, "classification": [a],
             "components": [
                 {"release_id": release_id, "visibility": "catalogue_public", "metadata_locator": "fixture:public-description"},
                 {"release_id": release_id, "visibility": "restricted", "metadata_locator": "fixture:limited-source"},
             ]}
    view = public_view(asset, "A", "A-future-fixture")
    checks = {
        "concept_identity_alone_keeps_metadata_only": identity_decision({**matched, "identifier_level": "series"}) == "metadata_observation_only",
        "versioned_identity_is_candidate": identity_decision(matched) == "candidate_exact_release",
        "cross_provider_unconfirmed_duplicate_stays_separate": identity_decision({**matched, "cross_provider_collision": True})
        == "keep_distinct_pending_reconciliation",
        "matching_fixed_release_selects_own_formal_code": view["selected_primary"] == "fixture-a",
        "missing_E_stays_pending": public_view(asset, "E", "E-future-fixture")["selected_primary"] == UNKNOWN,
        "other_classification_version_stays_pending": public_view(asset, "A", "A-other")["selected_primary"] == UNKNOWN,
        "candidate_path_not_used_as_formal": public_view({**asset, "classification": [{**a, "role": "candidate"}]},
                                                        "A", "A-future-fixture")["selected_primary"] == UNKNOWN,
        "duplicate_formal_roles_reported_as_ambiguous": public_view({**asset, "classification": [a, {**a, "node": "other"}]},
                                                                   "A", "A-future-fixture")["selected_primary"] == UNKNOWN,
        "evidence_is_filtered_before_projection": view["evidence"] == ["fixture:public-description"],
        "metadata_visibility_does_not_claim_payload_access": view["payload_access"] == UNKNOWN,
        "withdrawn_release_returns_only_tombstone": set(public_view({**asset, "lifecycle": "withdrawn"},
                                                                   "A", "A-future-fixture")) == {"asset_id", "release_id", "lifecycle"},
        "undiscoverable_metadata_is_not_indexed": public_view({**asset, "metadata_public": False}, "A", "A-future-fixture") is None,
    }
    for name, passed in checks.items():
        if not passed:
            raise ValueError(name)
    return {"baseline": "03da6c549369b3819bb3fb577b391750a90ea8ac", "source_snapshots": len(receipts),
            "inputs": inputs, "synthetic_checks": checks, "catalog_entries_published": 0, "gates_changed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    print(json.dumps(run(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
