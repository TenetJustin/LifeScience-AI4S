"""Replay the fixed supply-gap evidence and test the limits of maturity statements."""

import json
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
POLICY = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((DIRECTORY / "fixtures.json").read_text(encoding="utf-8"))
BASELINE = POLICY["baseline"]


def require(condition, context):
    if not condition:
        raise ValueError(context)


@cache
def source(path):
    relative = Path(path)
    require(not relative.is_absolute() and ".." not in relative.parts, path)
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


@cache
def document(name):
    return json.loads(source(POLICY["artifacts"][name]))


def at(record, fields):
    for field in fields:
        record = record[field]
    return record


def check_locators():
    for key, (name, fields, expected) in POLICY["locators"].items():
        found = at(document(name), fields)
        if isinstance(expected, str):
            require(isinstance(found, str) and expected in found, key)
        else:
            require(found == expected, key)
    return len(POLICY["locators"])


def check_cases():
    types = Counter()
    case_ids = set()
    known_ids = set(POLICY["locators"])
    known_classes = set(POLICY["evidence_classes"])
    covered_by_cases = set()
    registry = {row["demand_id"]: row for row in map(
        json.loads, source("01_research/phase_05/specialist/registry.jsonl").splitlines(),
    )}
    for row in POLICY["cases"]:
        key = row["id"]
        require(key not in case_ids and row["gap_class"] in known_classes and row["maturity"] is None,
                key)
        require(all(row[field] for field in (
            "bounded_target", "research_value", "existing_supply", "actual_gap", "next_proof", "status",
        )), key)
        require(set(row["evidence"]) <= known_ids and len(row["evidence"]) > 0, key)
        covered_by_cases.update(row["evidence"])
        case_ids.add(key)
        types[row["gap_class"]] += 1
        if row["dreq_id"] is not None:
            require(registry[row["dreq_id"]]["admission"] == "candidate_only", key)

    require(covered_by_cases | {"DREQ-SUPPLEMENT", "DREQ-SCOPE-LEFT"} == known_ids,
            "only registered witnesses used")
    require(document("reference")["g3_accepted"] is False and
            document("reference_checks")["checks"]["method_and_roles"] is True,
            "WorldCover documentation versus sample access")
    require(document("asset_identity")["neon"]["data_file_manifest_verified"] is False and
            document("asset_identity")["audited_complete_catalog"] is False,
            "NEON access observations did not close whole catalog")
    require(document("salish")["limits"]["underlying_observations_examined"] == 0,
            "Salish publication evidence is not a record-level validation")
    require(document("hrs")["scientific_payload_requested"] is False,
            "HRS points only to public aggregate research")

    coverage = document("coverage")
    require(coverage["baseline_scopes_requiring_supplement"] == 449 and
            coverage["supplemental_scopes_verified_by_adjudications"] == 249 and
            coverage["scopes_requiring_supplement"] == 200, "scope total at the fixed baseline")
    return {
        "bounded_cases": len(case_ids),
        "gap_class_counts": types,
        "maturity_findings_from_real_cases": sum(row["maturity"] is not None for row in POLICY["cases"]),
        "previous_scope_evidence_by_count": {"required": 449, "reviewed": 249, "pending": 200},
    }


def assess_maturity(evidence):
    criteria = POLICY["maturity_requirements"]
    good_evidence = all(evidence.get(criterion) is True for criterion in criteria)
    assessed = evidence.get("assessed_releases")
    qualifying = evidence.get("matching_mature_releases")
    complete_counts = (type(assessed) is int and type(qualifying) is int and
                       assessed > 0 and 0 <= qualifying <= assessed)
    if not (good_evidence and complete_counts):
        return "maturity_evidence_pending"
    return "qualifying_release_in_scope" if qualifying else "no_mature_release_in_evaluated_scope"


def assess_fixture(kind, evidence):
    if kind == "project_registration":
        if evidence.get("project_review_fixed") and evidence.get("absent_verified_link"):
            return "project_registration_gap"
        return "pending"
    if kind == "public_access":
        if evidence.get("identified_release") and evidence.get("publisher_declares_nonpublic"):
            return "documented_nonpublic_component"
        if evidence.get("tested_anonymous_status") in (401, 403):
            return "anonymous_route_restricted"
        return "access_location_pending"
    if kind == "granularity":
        if evidence.get("component_description") and evidence.get("required_observation_edges_verified") is False:
            return "granularity_pending"
        return "pending"
    if kind == "version":
        if evidence.get("historical_supply_documented") and evidence.get("historical_release_bound") is False:
            return "historical_version_pending"
        return "pending"
    if kind == "maturity":
        return assess_maturity(evidence)
    if kind == "global_absence":
        return "global_inference_not_supported"
    raise ValueError(kind)


def check_fixtures():
    results = []
    for case in FIXTURES["cases"]:
        result = assess_fixture(case["kind"], case["evidence"])
        require(result == case["expected"], case["id"])
        results.append({"id": case["id"], "scoped_result": result})
    require(len({row["id"] for row in results}) == len(results), "distinct fictional fixture IDs")
    return {"synthetic_case_count": len(results), "cases": results}


def main():
    tracker = json.loads(source("TASK_TRACKER.json"))
    entry = next(item for item in tracker["tasks"] if item["id"] == POLICY["task"])
    require(entry["status"] == "planned" and tracker["gates"]["G2"] == "open",
            "fixed project state")
    result = {
        "baseline": BASELINE, "task": POLICY["task"], "recommendation": POLICY["recommendation"],
        "witnesses_replayed": check_locators(), "real_cases": check_cases(),
        "fixture_checks": check_fixtures(), "scope_counts": POLICY["scope_counts"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
