"""Replay existing publication and role bindings for the Phase 04.14 supplement."""

import json
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
MATRIX = json.loads((DIRECTORY / "matrix.json").read_text(encoding="utf-8"))
BASELINE = MATRIX["baseline"]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


@cache
def read(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT,
    ))


def artifact(key):
    return read(MATRIX["artifacts"][key])


def at(document, selector):
    for part in selector:
        document = document[part]
    return document


def check_witnesses():
    for evidence_id, (artifact_key, pointer, marker) in MATRIX["witnesses"].items():
        observed = at(artifact(artifact_key), pointer)
        require(isinstance(observed, str) and marker in observed, evidence_id)
    return len(MATRIX["witnesses"])


def check_role(role, field, case):
    value, status, witnesses = role
    require(value not in (None, "") and status in MATRIX["evidence_statuses"],
            f"{case}/{field}: observed role or boundary")
    require(witnesses and set(witnesses) <= set(MATRIX["witnesses"]),
            f"{case}/{field}: traceable evidence")


def check_cases():
    existing = {item["mapping_id"] for item in artifact("mapping")["mappings"]}
    field_names = set(MATRIX["fields"])
    filled = Counter({key: 0 for key in MATRIX["fields"]})
    missing = filled.copy()
    inherited = {}
    report = {}
    for case in MATRIX["cases"]:
        identity = case["id"]
        require(identity not in report and case["question"] and case["fixed_publication"], identity)
        if case["existing_mapping"] is not None:
            require(case["existing_mapping"] in existing, f"{identity}: inherited mapping")
            inherited[identity] = case["existing_mapping"]
        roles = case["values"]
        require(set(roles) == field_names, f"{identity}: common field set")
        for name, value in roles.items():
            if value is None:
                require(case["missing_reason"].strip(), f"{identity}: retained evidence gap")
                missing[name] += 1
            else:
                check_role(value, name, identity)
                filled[name] += 1
        for optional in ("known_related_release", "known_evaluation_summary", "documented_task_output"):
            if optional in case:
                check_role(case[optional], optional, identity)
        report[identity] = sorted(name for name, value in roles.items() if value is None)
    return {
        "cases": len(report), "inherited_map_ids_by_case": inherited,
        "filled_fields_by_role": filled, "explicit_null_fields_by_role": missing,
        "null_role_names_by_case": report,
    }


def check_actual_boundaries():
    by_id = {row["id"]: row for row in MATRIX["cases"]}

    years = by_id["R01"]["values"]["test_window"][0]
    inherited = artifact("generation")["requirements_by_task"][0]
    require(years == 2019 and "2019 测试" in inherited["training_data_boundary"] and
            "1979–2018" in inherited["training_data_boundary"], "GenCast author time definitions")
    require(by_id["R01"]["values"]["train_test_source_relation"] is not None and
            by_id["R01"]["values"]["independent_reference_verified"] is None,
            "GenCast shared family versus independent observation")

    worldcover = artifact("worldcover_reference")
    require(worldcover["reference_year"] == 2021 and
            worldcover["candidate"]["scope"]["observation_year"] is None and
            worldcover["candidate"]["scope"]["sample_design_independence_confirmed"] is None and
            worldcover["candidate"]["distribution"]["exact_asset_locator"] is None and
            worldcover["dataset_payload_fetched"] is False, "WorldCover fixed preflight")
    wc_row = by_id["R02"]["values"]
    require(wc_row["test_window"] is None and wc_row["direct_observation_role"] is None and
            wc_row["inference_product"] is not None, "WorldCover reference year and output separation")

    clinical = artifact("clinical")
    require(clinical["current_acquisition"]["publisher_date"] == "2018-11-06" and
            by_id["R04"]["values"]["test_window"] is None and
            by_id["R04"]["values"]["inference_product"] is None and
            "0.815" in by_id["R04"]["known_evaluation_summary"][0], "Zech publication, dates and aggregate endpoint")

    mm = artifact("multimodal")
    require(mm["sources"]["MIMIC-CXR"]["version"] == "2.1.0" and
            by_id["R05"]["values"]["exact_training_release"] is None,
            "BioViL-T citation and current catalogue version")
    require(mm["research_records"][4]["release_doi"] == "10.5281/zenodo.6780578" and
            by_id["R03"]["values"]["exact_training_release"] is None and
            by_id["R03"]["values"]["test_window"] is None,
            "TreeSatAI stated issue and label scope versus exact benchmark input")

    scifact = by_id["R06"]["values"]
    require(scifact["direct_observation_role"] is None and scifact["evaluation_reference"] is not None,
            "literature labels are evidence assessments, not observations")
    for row in MATRIX["cases"]:
        require(row["values"]["exact_training_release"] is None and
                row["values"]["verified_training_membership"] is None and
                row["values"]["independent_reference_verified"] is None,
                f"{row['id']}: unknown exact memberships and external validation preserved")
    return {
        "author_reported_gencast_test_year": years,
        "worldcover_reference_year_excluded_from_test_window": worldcover["reference_year"],
        "worldcover_fixed_tile_reference_verified": False,
        "clinical_study_publication_year_excluded_from_test_window": 2018,
        "known_mimic_catalogue_version_not_bound_to_run": "2.1.0",
        "known_treesatai_archive_version_not_bound_to_run": mm["sources"]["TREES-VERSION"]["version"],
        "new_synthetic_or_empirical_examples": 0,
    }


def main():
    tracker = read("TASK_TRACKER.json")
    task = next(entry for entry in tracker["tasks"] if entry["id"] == MATRIX["task"])
    require(task["status"] == "partial", "current Phase 04.14 record")
    receipt = {
        "baseline": BASELINE, "task": MATRIX["task"], "recommendation": MATRIX["recommendation"],
        "witnesses_replayed": check_witnesses(), "role_table": check_cases(),
        "evidence_boundary_checks": check_actual_boundaries(),
        "scope_counts": MATRIX["scope_counts"],
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
