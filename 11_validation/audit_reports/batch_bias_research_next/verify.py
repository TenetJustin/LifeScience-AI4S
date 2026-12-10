"""Replay diagnostic checks for batch-label confounding and group leakage."""

from collections import Counter, defaultdict
import json
from pathlib import Path


def diagnose(frame, expected_batches):
    counts = defaultdict(Counter)
    identity_partitions = defaultdict(set)
    missing = Counter()
    for row in frame:
        for field in ("batch", "label", "partition", "unit"):
            if not row.get(field):
                missing[field] += 1
        if row.get("batch") and row.get("label"):
            counts[row["batch"]][row["label"]] += 1
        if row.get("unit") and row.get("partition"):
            identity_partitions[row["unit"]].add(row["partition"])
    labels = {label for distribution in counts.values() for label in distribution}
    overlap = sorted(batch for batch, distribution in counts.items() if len(distribution) > 1)
    if missing or not counts or len(labels) < 2 or (set(expected_batches) - counts.keys()):
        design = "coverage_pending"
    elif not overlap:
        design = "no_within_batch_label_overlap"
    elif len(overlap) != len(counts):
        design = "partial_within_batch_label_overlap"
    else:
        design = "within_batch_overlap_observed"
    leaked_units = sorted(unit for unit, partitions in identity_partitions.items() if len(partitions) != 1)
    return {
        "within_batch_design": design,
        "label_counts_by_batch": {b: dict(sorted(distribution.items())) for b, distribution in sorted(counts.items())},
        "missing_fields": dict(sorted(missing.items())),
        "missing_expected_batches": sorted(set(expected_batches) - counts.keys()),
        "units_across_partitions": leaked_units,
        "automatic_adjustment_or_scientific_validation": False,
    }


def run_checks():
    def row(unit, batch, label, partition="train"):
        return {"unit": unit, "batch": batch, "label": label, "partition": partition}

    complete = [row("p1", "site-a", "x"), row("p2", "site-a", "y"),
                row("p3", "site-b", "x"), row("p4", "site-b", "y")]
    cases = [
        ("both_groups_per_batch", complete, {"site-a","site-b"}, "within_batch_overlap_observed", []),
        ("full_alignment_of_batch_and_label", [complete[0], complete[3]], {"site-a","site-b"},
         "no_within_batch_label_overlap", []),
        ("overlap_only_in_first_batch", complete[:3], {"site-a","site-b"},
         "partial_within_batch_label_overlap", []),
        ("one_group_only", [complete[0],complete[2]], {"site-a","site-b"}, "coverage_pending", []),
        ("missing_batch_id", [*complete, row("p5", None, "x")], {"site-a","site-b"}, "coverage_pending", []),
        ("intended_site_absent", complete, {"site-a","site-b","site-c"}, "coverage_pending", []),
        ("reuse_participant_cross_split", [*complete, row("p3","site-b","x","test")], {"site-a","site-b"},
         "within_batch_overlap_observed", ["p3"]),
        ("same_unit_same_split", [*complete, row("p3","site-b","x","train")], {"site-a","site-b"},
         "within_batch_overlap_observed", []),
        ("unknown_split", [*complete, row("p5","site-b","x",None)], {"site-a","site-b"}, "coverage_pending", []),
    ]
    results = {}
    for name, rows, batches, status, leaks in cases:
        outcome = diagnose(rows, batches)
        if (outcome["within_batch_design"], outcome["units_across_partitions"]) != (status, leaks):
            raise ValueError(f"{name}: {outcome}")
        results[name] = outcome
    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    sources = {v["id"]: v for v in receipts if v["http_status"] == 200}
    if len(sources) != 5 or sources["MRI-PMC"]["observed"]["doi"] != sources["MRI-DOI"]["observed"]["doi"]:
        raise ValueError("five original-source receipts and matching MRI identity required")
    return {"original_source_receipts": len(sources), "synthetic_checks": len(results), "cases": results,
            "real_assets_read": 0, "automatic_adjustment_applied": False}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
