"""Verify the internal decision index against the committed research baseline."""

import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
INDEX = json.loads((DIRECTORY / "index.json").read_text(encoding="utf-8"))
BASELINE = INDEX["baseline"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def source(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return subprocess.check_output(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT,
    )


def read(path):
    return source(path).decode("utf-8-sig")


def structured(path):
    return json.loads(read(path))


def json_lines(path):
    return [json.loads(line) for line in read(path).splitlines()]


def check_index():
    decisions = read("DECISIONS.md")
    decision_rows = re.findall(r"^\| (D-\d{3}) \|", decisions, re.MULTILINE)
    require(len(decision_rows) == len(set(decision_rows)), "duplicate decision log ID")
    records = INDEX["records"]
    require(len({row["id"] for row in records}) == len(records), "duplicate index ID")
    expected_chapters = {str(number) for number in range(1, 9)} | {"附录"}
    require(set().union(*(set(row["chapters"]) for row in records)) == expected_chapters,
            "report chapter coverage")
    anchors = 0
    cited_ids = set()
    for row in records:
        require(row["status"] in INDEX["status_labels"], row["id"])
        require(row["rationale"] and row["boundary"] and row["sources"], row["id"])
        references = set(row["decisions"]) | set(row["history"])
        require(references <= set(decision_rows), row["id"])
        cited_ids.update(references)
        for path, marker in row["sources"]:
            require(marker in read(path), f"{row['id']} {path}: {marker}")
            anchors += 1
    return {
        "entries": len(records),
        "decision_log_ids_cited": len(cited_ids),
        "source_locators_verified": anchors,
        "unique_anchored_paths": len({path for row in records for path, _ in row["sources"]}),
        "status_counts": dict(Counter(row["status"] for row in records)),
    }


def trial_keys(document):
    assignments = document["assignments"]
    keys = {(row["asset_id"], row["scheme"]) for row in assignments}
    require(len(keys) == len(assignments), "duplicate Phase 02 asset/track pair")
    return keys


def check_phase02():
    phase = "02_taxonomy/phase_02/"
    gpt = structured(phase + "reconciliation/gpt-original.json")
    codex = structured(phase + "assignments.json")
    amended = structured(phase + "reconciliation/audited-revision.json")
    same_weights = structured(phase + "reconciliation/score-comparison.json")
    require(trial_keys(gpt) == trial_keys(amended) <= trial_keys(codex),
            "Phase 02 overlap mismatch")
    sizes = [len(document["assignments"]) for document in (gpt, codex, amended)]
    require(sizes == [120, 150, 120], "Phase 02 version row counts")
    score_cells = 0
    for label, preset in same_weights["same_weight_comparison"].items():
        weights = [Fraction(str(weight)) for weight in preset["weights"]]
        require(len(weights) == 8 and all(weight >= 0 for weight in weights),
                f"invalid preset weights: {label}")
        for score_column, source_column in (
            ("gpt", "gpt_scores"), ("codex_on_gpt_preset", "codex_historical_scores"),
        ):
            for scheme, scores in same_weights[source_column].items():
                require(len(scores) == len(weights), f"{label}/{scheme}: criterion count")
                if score_column == "gpt":
                    require(gpt["scores"][scheme] == scores, f"{scheme}: import drift")
                points = 20 * sum(weight * Fraction(str(score))
                                  for weight, score in zip(weights, scores)) / sum(weights)
                require(points == Fraction(str(preset[score_column][scheme])),
                        f"{label}/{score_column}/{scheme}: score mismatch")
                score_cells += 1
    return {
        "version_rows_gpt_codex_reviewed": sizes,
        "scores_recalculated": score_cells,
        "preset_count": len(same_weights["same_weight_comparison"]),
        "e_new_competing_in_record": len(same_weights["E_new_competing"]),
    }


def check_publication_scope():
    phase = "01_research/phase_07a/m1/"
    versions = structured(phase + "metadata-version.json")
    expected = {
        "original_study": "0.1.0",
        "historical_archive": "1.0.0",
        "public_repository_edition": "1.0.1-public",
        "candidate_dataset_schema": "0.2.0-m1",
        "unchanged_companion_record_schema": "0.1.0",
        "release_status": "research_candidate",
    }
    require(all(versions[key] == value for key, value in expected.items()), "version scope")
    schema = structured(phase + "dataset.schema.json")
    properties = schema["properties"]
    primary = properties["classification"]
    require(primary["type"] == "object" and not primary["additionalProperties"],
            "primary classification shape")
    require(set(primary["properties"]) == {"A", "E"}, "primary tracks")
    require("classification" not in schema["required"], "primary must be optional")
    for rule in primary["properties"].values():
        require(set(rule["required"]) == {"registry_id", "scheme_version", "code"},
                "formal release reference")
    for field in ("classification_candidates", "classification_history",
                  "classification_references"):
        require(properties[field]["type"] == "array", field)
    publications = structured("04_standards/m1/formal_classification_registry.json")[
        "publications"
    ]
    require(not publications, "formal registry no longer empty at claimed baseline")
    prior = structured("11_validation/audit_reports/field_schema_audit_next/verification.json")
    require(prior["original_and_migrated_replays"]["m1_classification_cases"] ==
            {"passed": 17, "total": 17}, "classification test receipt")
    return {
        "version_markers": expected, "formal_publications": len(publications),
        "recorded_m1_tests_passed": 17, "recorded_unit_gaps": len(prior["observed_native_unit_gaps"]),
    }


def check_candidates():
    csv_path = ("01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02/"
                "data_demand_registry_v0.2.csv")
    upstream_ids = [row["demand_id"] for row in csv.DictReader(io.StringIO(read(csv_path)))]
    migrated = json_lines("01_research/phase_05/m1/demand_registry_m1.jsonl")
    specialist = json_lines("01_research/phase_05/specialist/registry.jsonl")
    require(len(set(upstream_ids)) == len(upstream_ids) == 698, "upstream DREQ identities")
    require(upstream_ids == [row["demand_id"] for row in migrated], "M1 migration order and IDs")
    specialist_ids = [row["demand_id"] for row in specialist]
    require(len(specialist_ids) == len(upstream_ids) and set(specialist_ids) == set(upstream_ids),
            "specialist DREQ identity drift")
    require(all(row["admission"] == "candidate_only" and
                row["independent_scientific_acceptance"] == "pending" for row in specialist),
            "unrecorded change of scope in specialist snapshot")
    intake = structured("11_validation/audit_reports/g2_type_intake_next/review.json")
    require(intake["formal_admissions"] == 0 and intake["gate"] == "open", "intake study scope")
    history = structured("02_taxonomy/m1/node_history.json")
    crosswalk = structured("02_taxonomy/m1/crosswalk.json")
    require(len(history["historical_paths"]) == 642 and not history["formal_migration"],
            "candidate-only migration")
    require(len(crosswalk["mappings"]) == 227, "crosswalk version entry count")
    return {"dreq_ids_compared": len(upstream_ids), "specialist_formal_admissions": 0,
            "intake_formal_admissions": intake["formal_admissions"],
            "candidate_migration_paths": len(history["historical_paths"]),
            "candidate_crosswalk_entries": len(crosswalk["mappings"])}


def check_governance_and_prototype():
    tracker = structured("TASK_TRACKER.json")
    require(tracker["gates"] == {
        "G1": "passed_dual_track", "G2": "open", "G3": "open", "G4": "open", "G5": "open",
    }, "cutoff gate state")
    snapshot = structured("11_validation/audit_reports/governance/gate_checkpoint.json")
    require({row["id"]: row["status"] for row in snapshot["gates"]} ==
            {gate: tracker["gates"][gate] for gate in ("G2", "G3", "G4", "G5")},
            "checkpoint and tracker disagree")
    tasks = {row["id"]: row["status"] for row in tracker["tasks"]}
    require(tasks["16.01"] == "completed" and tasks["16.02"] == "planned" and
            tasks["13.15"] == "partial", "report or prototype scope drift")

    directory = "10_prototype/dataset_catalog/"
    fixture = structured(directory + "catalog.fixture.json")
    require(fixture["synthetic"] is True and len(fixture["records"]) == 7, "fixture scope")
    receipt = structured("11_validation/audit_reports/dataset_catalog_prototype_next/verification.json")
    require(receipt["passed"] == receipt["total"] == 11, "browser receipt")
    for name, digest in receipt["app_paths_sha256"].items():
        require(hashlib.sha256(source(directory + name)).hexdigest() == digest,
                f"prototype bytes: {name}")
    no_live_validation = ("actual_assets_accessed", "granted_permissions",
                          "real_user_acceptance_sessions")
    require(all(receipt[key] == 0 for key in no_live_validation), "prototype live scope")
    return {"gates_at_baseline": tracker["gates"],
            "prototype_files_against_prior_receipt": len(receipt["app_paths_sha256"]),
            "synthetic_catalog_records": len(fixture["records"]),
            "recorded_browser_cases_passed": receipt["passed"],
            "recorded_actual_assets_accessed": receipt["actual_assets_accessed"],
            "recorded_real_user_sessions": receipt["real_user_acceptance_sessions"],
            "current_task_states_at_baseline": {key: tasks[key] for key in (
                "13.15", "16.01", "16.02", "16.15",
            )}}


def main():
    receipt = {
        "baseline": BASELINE,
        "scope": "source locations and deterministic comparisons for the internal key-design index",
        "index": check_index(),
        "phase02": check_phase02(),
        "phase07a": check_publication_scope(),
        "phase03_phase05": check_candidates(),
        "governance_and_prototype": check_governance_and_prototype(),
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
