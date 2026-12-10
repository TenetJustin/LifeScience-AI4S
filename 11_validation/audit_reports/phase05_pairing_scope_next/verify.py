"""Verify documentary evidence and replay deliberately fictional pairing tests."""

import json
import subprocess
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
EVIDENCE = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((DIRECTORY / "fixtures.json").read_text(encoding="utf-8"))


@cache
def fixed_bytes(path):
    relative = Path(path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(path)
    return subprocess.check_output(
        ["git", "show", f"{EVIDENCE['baseline']}:{path}"], cwd=ROOT,
    )


def require(condition, context):
    if not condition:
        raise ValueError(context)


@cache
def artifact(key):
    return json.loads(fixed_bytes(EVIDENCE["artifacts"][key]))


def at(document, path):
    for key in path:
        document = document[key]
    return document


def check_sources():
    locators = EVIDENCE["source_locators"]
    for identity, (document, pointer, expected) in locators.items():
        found = at(artifact(document), pointer)
        if isinstance(expected, str):
            require(isinstance(found, str) and expected in found, identity)
        else:
            require(expected == found, identity)

    registered_sources = set()
    for case in EVIDENCE["observed_documentary_cases"]:
        require(case["documentary_relation"] and case["known_scope"] and case["remaining"], case["id"])
        require(set(case["source_ids"]) <= set(locators), case["id"])
        require(case["record_level_link_verified"] is None, case["id"])
        registered_sources.update(case["source_ids"])
    require(registered_sources == set(locators), "no unassigned evidence")
    require(artifact("modality")["verification"]["asset_payloads_acquired"] == 0,
            "no asset records inherited from 04.07")
    salish = artifact("salish")["salish"]
    require(salish["article_declares_exact_archive"] and salish["native_release_label"] == "v1"
            and not salish["paired_values_or_causal_recovery_verified"], "Salish article-to-archive boundary")
    return {
        "documentary_cases": len(EVIDENCE["observed_documentary_cases"]),
        "source_locators_verified": len(registered_sources),
        "actual_observation_links_verified": 0,
    }


def unsupported_link(record):
    if record["same_archive"]:
        return "described_combination"
    if record["same_paper"]:
        return "bibliographic_association"
    return "binding_pending"


def assess_pair(record):
    relationship = record["relationship"]
    if not (record["left_release"] and record["right_release"]):
        return unsupported_link(record)
    if record["left_release"] != record["right_release"]:
        return "release_scope_mismatch"
    if not (record["both_endpoints_located"] and record["binding_evidence"]):
        return unsupported_link(record)
    if record["same_object"] is not True:
        return "object_scope_mismatch" if record["same_object"] is False else "object_scope_pending"

    window = record["window_status"]
    if relationship == "historical_context":
        return "bounded_historical_context" if window == "earlier" else "historical_order_pending"
    if window != "aligned":
        return "observation_window_mismatch" if window == "disjoint" else "observation_window_pending"

    if relationship in ("spatial_observation", "annual_patch_alignment"):
        frame = record["frame_status"]
        if frame != "compatible":
            return "reference_frame_mismatch" if frame == "different" else "reference_frame_pending"
        if relationship == "annual_patch_alignment":
            return "candidate_annual_window_link"

    if relationship == "independent_evaluation":
        if record["reference_is_derived"]:
            return "preserve_derived_reference"
        return ("candidate_independent_reference" if record["independent_reference"] is True
                else "reference_independence_pending")

    if record["same_event"] is not True:
        return "event_scope_mismatch"
    outcomes = {"study_description": "candidate_study_link",
                "spatial_observation": "candidate_registered_observation"}
    return outcomes[relationship]


def check_fixtures():
    cases = []
    for row in FIXTURES["cases"]:
        result = assess_pair(dict(FIXTURES["defaults"], **row["change"]))
        require(result == row["expected"], row["id"])
        cases.append({"id": row["id"], "synthetic_result": result})
    require(len({row["id"] for row in cases}) == len(cases), "unique fixture IDs")

    owners = defaultdict(set)
    for description, observation in FIXTURES["directional_edges"]:
        owners[observation].add(description)

    observed = set()
    tally = Counter()
    for description, observation in FIXTURES["directional_edges"]:
        edge = (description, observation)
        if len(owners[observation]) > 1:
            tally["conflicting_rows"] += 1
        elif edge in observed:
            tally["duplicate_rows"] += 1
        else:
            tally["valid_distinct_edges"] += 1
        observed.add(edge)
    require(tally == FIXTURES["expected_edge_counts"], "synthetic one-to-many uniqueness and conflict")
    return {"synthetic_tests_passed": len(cases), "synthetic_edge_metrics": tally, "cases": cases}


def check_dreq():
    registry = fixed_bytes("01_research/phase_05/specialist/registry.jsonl")
    requested = set(EVIDENCE["existing_dreq_role"])
    records = {row["demand_id"]: row for row in map(json.loads, registry.splitlines())
               if row["demand_id"] in requested}
    require(set(records) == requested and all(row["admission"] == "candidate_only"
                                               for row in records.values()), "existing DREQ status")
    prior = {row["mapping_id"] for row in artifact("mapping")["mappings"]}
    require({"P04-MAP-01", "P04-MAP-02", "P04-MAP-04"} <= prior, "known mapping predecessor")
    return {"retained_candidate_ids": sorted(records), "formal_admissions": 0}


def main():
    tracker = json.loads(fixed_bytes("TASK_TRACKER.json"))
    task = next(row for row in tracker["tasks"] if row["id"] == EVIDENCE["task"])
    require(task["status"] == "planned" and tracker["gates"]["G2"] == "open", "fixed project state")
    result = {
        "baseline": EVIDENCE["baseline"], "task": EVIDENCE["task"],
        "recommendation": EVIDENCE["recommendation"],
        "sources": check_sources(), "fixture_results": check_fixtures(),
        "dreq": check_dreq(), "scope_counts": EVIDENCE["scope_counts"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
