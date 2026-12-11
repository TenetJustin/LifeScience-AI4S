"""Check phased independence evidence without granting overall leakage-free status."""

from collections import defaultdict
import json
from pathlib import Path


def scan(example):
    partitions_by_unit = defaultdict(set)
    partitions_by_digest = defaultdict(set)
    flags = set()
    observed_partitions = set()
    for record in example["records"]:
        split = record.get("split")
        if split not in {"train", "validation", "test"}:
            flags.add("split_unresolved")
            continue
        observed_partitions.add(split)
        unit = record.get("group")
        artifact = record.get("observation_digest")
        if unit:
            partitions_by_unit[unit].add(split)
        else:
            flags.add("observation_group_unresolved")
        if artifact:
            partitions_by_digest[artifact].add(split)
        else:
            flags.add("observation_digest_unavailable")
        target_time = record.get("target_tick")
        feature_time = record.get("feature_available_tick")
        if type(target_time) is not int or type(feature_time) is not int:
            flags.add("temporal_availability_unresolved")
        elif feature_time > target_time:
            flags.add("feature_known_only_after_prediction")
    if any(len(splits) > 1 for splits in partitions_by_unit.values()):
        flags.add("same_observation_group_across_splits")
    if any(len(splits) > 1 for splits in partitions_by_digest.values()):
        flags.add("identical_observation_content_across_splits")
    if not {"train", "test"} <= observed_partitions:
        flags.add("required_partition_scope_unrepresented")

    fit_sources = example.get("preprocessing_fit_splits")
    if fit_sources is None:
        flags.add("fit_lineage_unresolved")
    elif set(fit_sources) != {"train"}:
        flags.add("fitted_transform_used_non_training_records")
    if example.get("test_used_for_model_selection"):
        flags.add("test_reuse_for_selection")
    if example.get("unresolved_near_duplicate"):
        flags.add("near_duplicate_requires_adjudication")
    if example.get("model_training_inventory") != "version_and_audited_documents_bound":
        flags.add("prior_exposure_coverage_unresolved")

    return {"flags": sorted(flags),
            "interpretation": "requires_scoped_review" if flags else "no_fixture_flag_for_audited_scope",
            "claims_full_independence": False}


def run_checks():
    train = {"group": "fixture-p1", "observation_digest": "abc", "split": "train",
             "target_tick": 5, "feature_available_tick": 4}
    test = {"group": "fixture-p2", "observation_digest": "def", "split": "test",
            "target_tick": 8, "feature_available_tick": 8}
    complete = {"records": [train, test], "preprocessing_fit_splits": ["train"],
                "model_training_inventory": "version_and_audited_documents_bound"}
    cases = [
        ("known_disjoint_scoped_example", {}, []),
        ("patient_repeats_across_partitions", {"records": [train, {**test, "group": train["group"]}]},
         ["same_observation_group_across_splits"]),
        ("duplicate_file_with_new_identity", {"records": [train, {**test, "observation_digest": "abc"}]},
         ["identical_observation_content_across_splits"]),
        ("feature_after_prediction", {"records": [train, {**test, "feature_available_tick": 9}]},
         ["feature_known_only_after_prediction"]),
        ("close_unknown_time", {"records": [train, {**test, "feature_available_tick": None}]},
         ["temporal_availability_unresolved"]),
        ("fitting_transform_on_all_splits", {"preprocessing_fit_splits": ["test", "train"]},
         ["fitted_transform_used_non_training_records"]),
        ("test_reuse", {"test_used_for_model_selection": True}, ["test_reuse_for_selection"]),
        ("external_model_inventory_unavailable", {"model_training_inventory": "unknown"},
         ["prior_exposure_coverage_unresolved"]),
        ("confirmed_scoped_inventory_with_near_duplicate", {"unresolved_near_duplicate": True},
         ["near_duplicate_requires_adjudication"]),
        ("missing_group_and_scope", {"records": [train, {**test, "group": None, "observation_digest": None}]},
         ["observation_digest_unavailable", "observation_group_unresolved"]),
        ("invalid_split", {"records": [train, {**test, "split": "unverified"}]},
         ["required_partition_scope_unrepresented", "split_unresolved"]),
        ("no_records_in_scope", {"records": []}, ["required_partition_scope_unrepresented"]),
    ]
    results = {}
    for name, changed, expect in cases:
        result = scan({**complete, **changed})
        if result["flags"] != sorted(expect) or result["claims_full_independence"]:
            raise ValueError(f"{name}: {result}")
        results[name] = result
    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    if sum(r["http_status"] == 200 for r in receipts) != 5:
        raise ValueError("five bounded source documents expected")
    return {"synthetic_checks": len(results), "cases": results, "model_training_runs": 0,
            "real_evaluation_splits_examined": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
