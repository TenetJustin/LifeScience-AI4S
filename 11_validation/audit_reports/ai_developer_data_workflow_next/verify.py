"""Rehearse dataset selection and handoff decisions with fabricated manifests."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
AUDITS = HERE.parent


def issues(packet):
    findings = []
    for field, issue in (
        ("target_support", "scientific_unit_or_label_unresolved"),
        ("rights_for_operation", "purpose_rights_unresolved"),
        ("scope_inventory", "candidate_or_exclusion_denominator_unresolved"),
        ("independent_reference", "independent_evaluation_reference_unresolved"),
    ):
        if packet[field] != "checked_fixture":
            findings.append(issue)
    if not packet["catalog_release"] or packet["catalog_release"] != packet["fixed_release"]:
        findings.append("catalog_and_fixed_release_mismatch")
    if packet["group_assignment"]["training"] & packet["group_assignment"]["heldout"]:
        findings.append("training_and_heldout_group_overlap")
    if not packet["fitted_on"] <= packet["group_assignment"]["training"]:
        findings.append("transform_fitted_outside_training")
    if not packet["snapshot_digest"] or packet["evaluation_digest"] != packet["snapshot_digest"]:
        findings.append("evaluation_lineage_detached_from_frozen_manifest")
    if not packet["run_pins"] or set(packet["run_pins"]) != {"dataset", "split", "transform", "code"}:
        findings.append("run_record_missing_pinned_version")
    elif packet["run_pins"]["dataset"] != packet["snapshot_digest"] or not all(packet["run_pins"].values()):
        findings.append("run_record_missing_pinned_version")
    if packet["decision_shift"] and not packet["review_after_shift"]:
        findings.append("changed_candidate_requires_review")
    return findings


def run_checks(source_cache=None):
    receipts = json.loads((HERE / "source_receipts.json").read_text())
    if len(receipts["used"]) != 8 or len({row["id"] for row in receipts["used"]}) != 8:
        raise ValueError("source receipt count or identity")
    for row in receipts["used"]:
        if row["status"] != 200 or not row["locators"] or row["bytes_received"] <= 0:
            raise ValueError(f"primary evidence unaccounted for: {row['id']}")
        if source_cache is not None:
            source = (source_cache / row["id"]).read_bytes()
            if len(source) != row["bytes_received"] or hashlib.sha256(source).hexdigest() != row["sha256"]:
                raise ValueError(f"retrieval differs: {row['id']}")

    upstream = {
        "workflow": ("ai_ready_workflow_next", "workflow_policy.json"),
        "matching": ("ai_task_resource_matching_next", "matching_results.json"),
        "corpus": ("foundation_corpus_organization_next", "verification.json"),
    }
    dependency_digests = {key: hashlib.sha256((AUDITS / folder / name).read_bytes()).hexdigest()
                          for key, (folder, name) in upstream.items()}
    clean = {
        "target_support": "checked_fixture",
        "rights_for_operation": "checked_fixture",
        "scope_inventory": "checked_fixture",
        "independent_reference": "checked_fixture",
        "catalog_release": "fixture-r1",
        "fixed_release": "fixture-r1",
        "group_assignment": {"training": {"r1"}, "heldout": {"r2"}},
        "fitted_on": {"r1"},
        "snapshot_digest": "fixture-dataset",
        "evaluation_digest": "fixture-dataset",
        "run_pins": {"dataset": "fixture-dataset", "split": "fixture-split", "transform": "fixture-transform", "code": "fixture-code"},
        "decision_shift": False,
        "review_after_shift": False,
    }
    cases = [
        ("immutable_environmental_inventory", {}, []),
        ("independent_review_after_document_scope_change", {"decision_shift": True, "review_after_shift": True}, []),
        ("date_only_concept_later_latest", {"catalog_release": "concept", "fixed_release": None},
         ["catalog_and_fixed_release_mismatch"]),
        ("dataset_terms_cover_storage_not_training", {"rights_for_operation": "storage_only"},
         ["purpose_rights_unresolved"]),
        ("missing_spatial_support", {"target_support": "unknown"}, ["scientific_unit_or_label_unresolved"]),
        ("lost_exclusion_count", {"scope_inventory": "unknown"}, ["candidate_or_exclusion_denominator_unresolved"]),
        ("overlapping_scene_time_family", {"group_assignment": {"training": {"r1"}, "heldout": {"r1"}}},
         ["training_and_heldout_group_overlap"]),
        ("scaler_sees_evaluation", {"fitted_on": {"r1", "r2"}}, ["transform_fitted_outside_training"]),
        ("reference_has_common_origin", {"independent_reference": "shared_origin"},
         ["independent_evaluation_reference_unresolved"]),
        ("detached_result_report", {"evaluation_digest": "other-manifest"},
         ["evaluation_lineage_detached_from_frozen_manifest"]),
        ("run_log_holds_name_only", {"run_pins": {"dataset": "fixture-dataset"}}, ["run_record_missing_pinned_version"]),
        ("rights_changed_after_inclusion", {"decision_shift": True}, ["changed_candidate_requires_review"]),
    ]
    evaluations = {}
    for name, changes, expected in cases:
        findings = issues({**clean, **changes})
        if findings != expected:
            raise ValueError(f"{name}: {findings}")
        evaluations[name] = {"candidate_handoff": not findings, "findings": findings}
    return {"baseline": "c54f261f260ddde1aff59cca0d66c5067929f810", "official_receipts": len(receipts["used"]),
            "prior_outputs": dependency_digests, "synthetic_cases": len(evaluations), "evaluations": evaluations,
            "real_runs": 0, "released_data": 0}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    print(json.dumps(run_checks(parser.parse_args().source_cache), indent=2, ensure_ascii=False))
