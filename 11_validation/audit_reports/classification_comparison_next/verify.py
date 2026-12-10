#!/usr/bin/env python3
"""Check comparison coverage and verify retained original evidence against the repository index."""

import hashlib
import json
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEPENDENCIES = [f"01.{number:02d}" for number in range(1, 9)]
EXPECTED_SYSTEMS = {
    "GB-T-13745", "NSFC", "MOE-DISCIPLINES", "CLC", "OECD-FORD", "ANZSRC-FOR", "LCC",
    "WOS", "SCOPUS-ASJC", "OPENALEX", "MESH", "EDAM", "GO", "NCBI-TAXONOMY", "INSTITUTION-CASES",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def retained_evidence(index, external, ident):
    registered = index[ident]
    fallback = ROOT / registered["path"]
    path = Path(external.get(ident, {}).get("retained_copy", {}).get("path_at_migration", fallback))
    with path.open("rb") as original:
        digest = hashlib.file_digest(original, "sha256").hexdigest()
    return path, {
        "actual_bytes": path.stat().st_size,
        "sha256_verified": digest == registered["stored_sha256"],
        "bytes_verified": path.stat().st_size == registered["stored_bytes"],
    }


def workbook_checkpoint(path, cell, expected):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        return expected in workbook["Contents"][cell].value
    finally:
        workbook.close()


def verify():
    matrix = read_json(HERE / "comparison.json")
    tracker = read_json(ROOT / "TASK_TRACKER.json")
    tasks = {row["id"]: row for row in tracker["tasks"]}
    index = {row["id"]: row for row in read_json(ROOT / "07_evidence/evidence_registry.json")["evidence"]}
    external = {row["id"]: row for row in read_json(ROOT / "07_evidence/storage_manifest.json")["external_evidence"]}
    groups = matrix["groups"]
    entries = [entry for group in groups for entry in group["systems"]]
    evidence_ids = {ident for entry in entries for ident in entry["evidence"]} | {"GPT-PHASE01"}
    paths = {}
    receipts = {}
    for ident in sorted(evidence_ids):
        paths[ident], receipts[ident] = retained_evidence(index, external, ident)
    archive = paths["GPT-PHASE01"].read_text(encoding="utf-8")
    section = archive.split("### 7.1 核心结构对比", 1)[1].split("### 7.2", 1)[0]
    historical_rows = [
        line for line in section.splitlines() if line.startswith("|") and not line.startswith("|----")
    ][1:]
    check_terms = {
        "Q": "Natural history",
        "R": "MEDICINE",
        "S": "AGRICULTURE",
        "T": "TECHNOLOGY",
    }
    schedule_checks = {}
    for schedule, term in check_terms.items():
        page_range = [] if schedule == "Q" else ["-f", "1", "-l", "10"]
        text = subprocess.run(
            ["pdftotext", *page_range, "-layout", str(paths[f"LCC-PUBLISHED-{schedule}"]), "-"],
            check=True, capture_output=True, text=True,
        ).stdout
        schedule_checks[schedule] = term.casefold() in text.casefold()
    checks = {
        "nine_groups_and_fifteen_independent_entries": (
            len(groups) == 9 and len(entries) == 15 and {entry["id"] for entry in entries} == EXPECTED_SYSTEMS
        ),
        "historical_14_rows_retained": len(historical_rows) == 14,
        "each_group_has_basis_strength_limit_and_borrowing": all(
            all(group.get(field) for field in ("basis", "strength", "limit", "borrowing"))
            for group in groups
        ),
        "retained_evidence_matches_registry": all(
            row["sha256_verified"] and row["bytes_verified"] for row in receipts.values()
        ),
        "lcc_official_schedules_checked": all(schedule_checks.values()),
        "anzsrc_distinct_reference_versions": all(
            workbook_checkpoint(paths[ident], cell, expected)
            for ident, cell, expected in [
                ("ANZSRC-FOR-XLSX", "A4", "24 October 2025"),
                ("ANZSRC-SEO", "A4", "24 October 2025"),
                ("ANZSRC-TOA", "A4", "30 June 2020"),
                ("ANZSRC-FORD-XLSX", "A3", "30 June 2020"),
            ]
        ),
        "dependency_list_matches_tracker": tasks["01.12"]["depends_on"] == DEPENDENCIES,
        "official_clc_detailed_table_gap_preserved": any(
            item["item"] == "CLC 第五版正式详表" and item["status"] == "not_acquired"
            for item in matrix["unresolved_evidence"]
        ),
        "formal_adoption_separate": matrix["crosswalk_semantics_approved"] is False
        and matrix["gate_approved"] is False,
    }
    return {
        "audit_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "baseline": matrix["baseline"],
        "checks": checks,
        "passed": all(checks.values()),
        "retained_evidence_checked": receipts,
        "source_count": len(receipts),
        "institutional_audit_present": (HERE.parent / "institutional_classification_next/verification.json").is_file(),
        "discipline_audit_present": (HERE.parent / "discipline_scope_next/verification.json").is_file(),
        "dependencies_observed_at_runtime": {task: tasks[task]["status"] for task in DEPENDENCIES},
        "formal_acceptance": matrix["formal_acceptance"],
    }


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
