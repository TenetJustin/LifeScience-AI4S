"""Validate a declared scope-specific split plan with synthetic observation records."""

from collections import defaultdict
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
PARTITIONS = ("train", "validation", "test")


def audit(rows, profile):
    groups = defaultdict(set)
    counts = defaultdict(int)
    windows = defaultdict(list)
    flags = set()
    seen_ids = set()
    for row in rows:
        identifier, split = row.get("id"), row.get("split")
        if not isinstance(identifier, str) or not identifier or identifier in seen_ids:
            flags.add("missing_or_duplicate_unit_id")
        else:
            seen_ids.add(identifier)
        if split not in PARTITIONS:
            flags.add("invalid_partition")
            continue
        counts[split] += 1
        for key in profile["disjoint_axes"]:
            value = row.get(key)
            if not isinstance(value, str) or not value.strip():
                flags.add(f"missing:{key}")
            else:
                groups[key, value].add(split)
        if profile["chronological"]:
            start, end = row.get("start_tick"), row.get("end_tick")
            if type(start) is not int or type(end) is not int or end < start:
                flags.add("invalid_observation_window")
            else:
                windows[split].append((start, end))

    if set(counts) != set(PARTITIONS):
        flags.add("empty_required_partition")
    for (key, _), splits in groups.items():
        if len(splits) > 1:
            flags.add(f"cross_partition:{key}")
    if profile["chronological"]:
        for earlier, later in zip(PARTITIONS, PARTITIONS[1:]):
            if not windows[earlier] or not windows[later]:
                flags.add("chronological_window_coverage_pending")
                continue
            end = max(window[1] for window in windows[earlier])
            start = min(window[0] for window in windows[later])
            if start - end < profile["gap_ticks"]:
                flags.add(f"insufficient_time_gap:{earlier}/{later}")
    return {"units_by_split": {split: counts[split] for split in PARTITIONS},
            "flags": sorted(flags), "empirical_validity_or_admission": False}


def run_checks():
    profiles = json.loads((HERE / "split_profiles.json").read_text(encoding="utf-8"))
    if tuple(profiles) != ("clinical_cohort", "cross_site", "spatiotemporal", "source_document_family"):
        raise ValueError("unrecognized profile revision")
    base = [
        {"id":f"observation-{i}","split":label,"subject":f"subject-{i}","site":f"site-{i}",
         "source_observation":f"source-{i}","scene_block":f"block-{i}","document_family":f"document-{i}",
         "start_tick":10*i,"end_tick":10*i+2}
        for i,label in enumerate(PARTITIONS, 1)
    ]

    def changed(index, **changes):
        return [row if i != index else {**row, **changes} for i,row in enumerate(base)]

    cases = [
        ("independent_clinical_subjects", "clinical_cohort", base, []),
        ("same_subject_different_scan", "clinical_cohort", changed(2, subject=base[0]["subject"]),
         ["cross_partition:subject"]),
        ("no_subject_identifier", "clinical_cohort", changed(1, subject=None), ["missing:subject"]),
        ("external_hospital_held_out", "cross_site", base, []),
        ("same_hospital_in_evaluation", "cross_site", changed(2, site=base[0]["site"]),
         ["cross_partition:site"]),
        ("same_image_version_with_new_local_id", "cross_site", changed(2,source_observation=base[0]["source_observation"]),
         ["cross_partition:source_observation"]),
        ("same_spatial_block", "spatiotemporal", changed(2, scene_block=base[0]["scene_block"]),
         ["cross_partition:scene_block"]),
        ("same_parse_unit_should_not_span_set", "source_document_family", changed(2, document_family=base[0]["document_family"]),
         ["cross_partition:document_family"]),
        ("held_out_space_and_future", "spatiotemporal", base, []),
        ("related_time_windows_without_protocol_gap", "spatiotemporal", changed(2,start_tick=23),
         ["insufficient_time_gap:validation/test"]),
        ("unresolvable_time_interval", "spatiotemporal", changed(2,end_tick=None),
         ["chronological_window_coverage_pending","invalid_observation_window"]),
        ("missing_test_coverage", "clinical_cohort", base[:2], ["empty_required_partition"]),
        ("duplicate_observation_id", "clinical_cohort", changed(1,id=base[0]["id"]),
         ["missing_or_duplicate_unit_id"]),
    ]
    outcomes = {}
    for name, profile, rows, expected in cases:
        result = audit(rows, profiles[profile])
        if result["flags"] != sorted(expected) or result["empirical_validity_or_admission"]:
            raise ValueError(f"{name}: {result}")
        outcomes[name] = result
    receipts = json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
    if sum(r["http_status"] == 200 for r in receipts) != 5:
        raise ValueError("five official reference receipts required")
    return {"fixture_cases": len(outcomes), "profiles": len(profiles), "outcomes": outcomes,
            "real_partitions_published": 0, "model_runs": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
