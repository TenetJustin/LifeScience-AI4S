#!/usr/bin/env python3
"""Reproduce 01.09 source-coverage checks without requesting network materials."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess

from lxml import html
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "7a1759e7131953540e0ce4be7e1f23078ebbac43"
EXPECTED_SYSTEMS = {
    "GB-T-13745", "NSFC", "MOE-DISCIPLINES", "CLC", "OECD-FORD", "ANZSRC", "LCC", "WOS",
    "SCOPUS-ASJC", "OPENALEX", "MESH", "EDAM", "GO", "NCBI-TAXONOMY", "INSTITUTION-CASES",
}


def check(condition, context):
    if not condition:
        raise ValueError(context)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fixed_json(relpath):
    raw = subprocess.run(
        ["git", "show", f"{BASELINE}:{relpath}"], cwd=ROOT,
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout
    return json.loads(raw)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def asset_result(source_ids, evidence, external, registry_only):
    paths = {}
    checks = {}
    for source_id in sorted(source_ids):
        entry = evidence[source_id]
        check(entry["role"] and entry["source_url"] and entry["effective_url"], source_id)
        check(re.fullmatch("[a-f0-9]{64}", entry["stored_sha256"]) and entry["stored_bytes"] > 0, source_id)
        fallback = ROOT / entry["path"]
        retained = external.get(source_id, {}).get("retained_copy", {}).get("path_at_migration")
        check(fallback.is_file() or retained, f"retention declaration {source_id}")
        path = fallback if fallback.is_file() else Path(retained)
        if not registry_only:
            check(path.is_file(), f"missing retained original {source_id}")
            check(path.stat().st_size == entry["stored_bytes"], f"byte count mismatch {source_id}")
            check(digest(path) == entry["stored_sha256"], f"SHA-256 mismatch {source_id}")
        paths[source_id] = path
        checks[source_id] = {
            "role": entry["role"], "recorded_version": entry.get("version"),
            "retrieved_at": entry["retrieved_at"], "source_url": entry["source_url"],
            "effective_url": entry["effective_url"], "stored_bytes": entry["stored_bytes"],
            "stored_sha256": entry["stored_sha256"], "actual_bytes_and_hash_verified": not registry_only,
        }
    return paths, checks


def official_asjc(path):
    document = html.fromstring(path.read_bytes())
    candidate = []
    for table in document.xpath("//table"):
        rows = [
            [" ".join(cell.text_content().split()) for cell in row.xpath("./td|./th")]
            for row in table.xpath(".//tr")
        ]
        if len(rows) > 300 and rows[0][0] == "Code":
            candidate.append(rows)
    check(len(candidate) == 1, "ASJC class table")
    heading, *rows = candidate[0]
    check(heading[1] in {"Field", "ASJC category"}, "ASJC second column")
    table = {code: [label, area] for code, label, area in rows if re.fullmatch("[0-9]{4}", code)}
    check(len(table) == len(rows) == 334 and len({value[1] for value in table.values()}) == 5,
          "334 unique numeric codes with five broad areas")
    return table


def release_label(path, locator):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        return workbook["Contents"][locator].value
    finally:
        workbook.close()


def check_cache(cache, source_receipts):
    for row in source_receipts:
        if row["bytes"]:
            path = cache / f"{row['source_id']}.fetch"
            check(path.stat().st_size == row["bytes"] and digest(path) == row["sha256"], row["source_id"])


def verify(registry_only, cache):
    scope = load(HERE / "scope_matrix.json")
    observations = load(HERE / "source_observations.json")
    check(scope["baseline"] == observations["baseline"] == BASELINE, "fixed basis")
    task_state = {entry["id"]: entry["status"] for entry in fixed_json("TASK_TRACKER.json")["tasks"]}
    check(task_state["01.09"] == "partial" and scope["recommendation"] == "partial", "acceptance states")
    check(all(scope["separate_tasks"][task] == f"remains_{task_state[task]}" for task in ("01.10", "01.11")),
          "downstream task status retained from baseline")
    rows = {row["system_id"]: row for row in scope["systems"]}
    check(rows.keys() == EXPECTED_SYSTEMS and len(scope["systems"]) == 15, "fourteen systems and institution cases")
    check(not scope["gate_approval"], "no gate approval")
    check(rows["CLC"]["status"] == "missing_required_formal_schedule" and not observations["schedule_content_acquired"],
          "no exact CLC schedule")
    check(observations["license_specific_to_clc"] is None and not observations["request_or_purchase_initiated"],
          "copying policy is not a title-specific rights grant")
    check(observations["clc_tokyo_holding"]["isbn"] == observations["clc_machine_catalogue"]["isbn"] == "9787501343935",
          "same print ISBN")
    check(observations["clc_tokyo_holding"]["edition"] == observations["clc_machine_catalogue"]["edition"] == "5",
          "same print edition")
    check(sum(name.startswith("GB-PREVIEW-") for name in rows["GB-T-13745"]["evidence_ids"]) == 26, "GB preview files")
    check(sum(bool(re.fullmatch(r"NSFC-[A-HT]-[0-9]{2}", name)) for name in rows["NSFC"]["evidence_ids"]) == 27,
          "NSFC figure files")
    routes = {entry["source_id"]: entry for entry in observations["requests"]}
    check(len(routes) == len(observations["requests"]) == 19, "unique route receipts")
    check(all(anchor["source_id"] in routes and routes[anchor["source_id"]]["status_code"] == 200
              for anchor in observations["anchors"]), "successful primary anchors")
    for key in ("CLC-NLC-EXACT-OLD-ORIGIN", "ASJC-PUBLIC-LINKED-WORKBOOK"):
        check(routes[key]["status_code"] is None and routes[key]["bytes"] == 0
              and "CONNECT tunnel failed, response 403" in routes[key]["diagnostic"],
              f"network failure before origin {key}")
    check(routes["CLC-NLC-LIBRARY-SEARCH"]["status_code"] == 503, "NLC endpoint status")
    if cache:
        check_cache(cache, observations["requests"])
    evidence = {row["id"]: row for row in fixed_json("07_evidence/evidence_registry.json")["evidence"]}
    external = {row["id"]: row for row in fixed_json("07_evidence/storage_manifest.json")["external_evidence"]}
    source_ids = {name for entry in rows.values() for name in entry["evidence_ids"]}
    paths, retained = asset_result(source_ids, evidence, external, registry_only)
    asjc_results = {"web_document_update": "2024-08-15", "named_production_release": None,
                    "workbook_received": False, "live_table_rechecked_if_cache_provided": bool(cache)}
    workbook_results = {}
    if not registry_only:
        current = official_asjc(paths["ASJC-PUBLISHER-SCOPUS-TABLE"])
        check(current == official_asjc(paths["ASJC-WAYBACK-15181"]), "historical and publisher ASJC table alignment")
        if cache:
            check(current == official_asjc(cache / "ASJC-OFFICIAL-PUBLIC-TABLE.fetch"), "independent current table response")
        asjc_results.update(numeric_codes=len(current), broad_areas=len({value[1] for value in current.values()}),
                            row_changes_between_retained_and_historical=0,
                            sorted_row_sha256=hashlib.sha256(json.dumps(
                                current, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest())
        for source_id, cell, date in [
            ("ANZSRC-FOR-XLSX", "A4", "24 October 2025"),
            ("ANZSRC-SEO", "A4", "24 October 2025"),
            ("ANZSRC-TOA", "A4", "30 June 2020"),
            ("ANZSRC-FORD-XLSX", "A3", "30 June 2020"),
        ]:
            label = release_label(paths[source_id], cell)
            check(date in label, f"{source_id} original edition label")
            workbook_results[source_id] = label
        with paths["GO-BASIC"].open("rb") as original:
            compressed = original.read(2) == b"\x1f\x8b"
        open_header = gzip.open if compressed else open
        with open_header(paths["GO-BASIC"], "rt", encoding="utf-8") as source:
            header = "".join(source.readline() for _ in range(4))
        check("data-version: releases/2026-07-26" in header, "GO official header version")
    return dict(baseline=BASELINE, finding="01.09_partial", systems_and_case_groups=len(rows),
                retained_registry_records=len(retained), retained_files_rehashed=0 if registry_only else len(retained),
                retained_records=retained, live_request_receipts=len(routes),
                live_cache_checked=bool(cache), asjc=asjc_results, anzsrc_original_edition_labels=workbook_results,
                clc_full_schedule_received=False, separate_task_status=scope["separate_tasks"],
                registry_only=registry_only, verification_passed=True, gate_approved=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path, help="optional local receipts cache with SOURCE_ID.fetch files")
    parser.add_argument("--registry-only", action="store_true", help="skip original-file content and byte checks")
    parser.add_argument("--write", action="store_true", help="write the deterministic verification snapshot")
    args = parser.parse_args()
    result = verify(args.registry_only, args.source_cache)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        (HERE / "verification.json").write_text(rendered, encoding="utf-8")
    print(rendered, end="")
