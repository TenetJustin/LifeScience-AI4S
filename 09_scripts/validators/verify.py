"""Check dataset schema, original-byte provenance, topology, and project traceability."""

import argparse
from collections import Counter, defaultdict, deque
from datetime import datetime
import csv
from graphlib import CycleError, TopologicalSorter
import gzip
import hashlib
from pathlib import Path
import re
import json
from zoneinfo import ZoneInfo

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
OUT = BASE / "normalized"
SCHEMA = BASE / "schema"
ABS_FIELDS = OUT / "anzsrc_ford_field_constraints.json"
ABS_FIELD_REPLAY = ROOT / "11_validation/audit_reports/authority_field_import_next/workbook_replay.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_bytes())


def verifier(name):
    schema = read_json(SCHEMA / f"{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def inside(rel):
    require(not Path(rel).is_absolute(), f"Expected project-relative path: {rel}")
    full = (ROOT / rel).resolve()
    require(full.is_relative_to(ROOT) and full.exists(), f"Missing or external artifact: {rel}")
    return full


def read_rows(name, schema, table_manifest=None):
    path = OUT / f"{name}.jsonl"
    if table_manifest:
        record = table_manifest[path.relative_to(ROOT).as_posix()]
        stored = inside(record["git_path"])
        with gzip.open(stored, "rb") as source:
            signature = hashlib.sha256()
            byte_count = 0
            while block := source.read(1024 * 1024):
                signature.update(block)
                byte_count += len(block)
        require(byte_count == record["size_bytes"] and signature.hexdigest() == record["sha256"],
                f"Repository table differs from original: {name}")
        stream_input = gzip.open(stored, "rt", encoding="utf-8")
    else:
        stream_input = path.open(encoding="utf-8")
    with stream_input as stream:
        for number, line in enumerate(stream, 1):
            row = json.loads(line)
            try:
                schema.validate(row)
            except ValidationError as exc:
                raise ValueError(f"{name}.jsonl line {number}: {exc.message}") from exc
            yield row


def check_files(external):
    registry = read_json(ROOT / "07_evidence/evidence_registry.json")
    verifier("evidence-registry").validate(registry)
    entries = {}
    known_hashes = set()
    omitted = set()
    for row in registry["evidence"]:
        eid = row["id"]
        require(eid not in entries, f"Duplicate evidence ID: {eid}")
        entries[eid] = row
        inside(row["run_log"])
        if row["http_status"] == 200:
            require(row["source_url"].startswith("https:"), f"Unpinned provenance: {eid}")
            known_hashes.add((eid, row["source_sha256"], row["path"]))
        if eid in external:
            item = external[eid]
            require(all(item[k] == row.get(k) for k in (
                "path", "version", "source_url", "effective_url", "source_sha256", "source_bytes",
                "stored_sha256", "stored_bytes", "storage_encoding",
            )), f"External storage record differs from registry: {eid}")
            path = (ROOT / row["path"]).resolve()
            require(not Path(row["path"]).is_absolute() and path.is_relative_to(ROOT)
                    and item["placement"] == "external" and item["retained_copy"]["path_at_migration"]
                    and item["publication_review"], f"Incomplete external evidence record: {eid}")
            if not path.exists():
                omitted.add(eid)
                continue
        path = inside(row["path"])
        require(path.stat().st_size == row["stored_bytes"], f"Stored size mismatch: {eid}")
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == row["stored_sha256"],
                    f"Stored hash mismatch: {eid}")
        if row["storage_encoding"] == "gzip":
            with gzip.open(path, "rb") as stream:
                digest = hashlib.sha256()
                size = 0
                while block := stream.read(1024 * 1024):
                    digest.update(block)
                    size += len(block)
                require(size == row["source_bytes"] and digest.hexdigest() == row["source_sha256"],
                        f"Decoded bytes mismatch: {eid}")
        else:
            require(row["source_sha256"] == row["stored_sha256"] and row["source_bytes"] == row["stored_bytes"],
                    f"Unencoded file mismatch: {eid}")
    require(set(external) <= set(entries), "External evidence record without registry entry")
    attempts = []
    execution = ROOT / "12_logs/codex_execution"
    for pattern in ("acquisition/*.json", "phase_02/capture-*.json", "phase_03/capture-*.json"):
        for log in sorted(execution.glob(pattern)):
            attempts.extend(read_json(log)["attempts"])
    saved_hashes = {(a["id"], a["sha256"], a["path"]) for a in attempts if a["status"] == "saved"}
    require(known_hashes <= saved_hashes, "Some registered source records have no successful capture")
    for eid, record in entries.items():
        parents = record.get("derived_from", [])
        require(all(parent != eid and parent in entries and entries[parent]["http_status"] == 200
                    for parent in parents), f"Missing original for derived evidence {eid}")
    for item in read_json(BASE / "SOURCES.json")["systems"]:
        for eid in item["evidence_ids"]:
            require(entries[eid]["system"] == item["id"], f"Wrong system for {eid}")
        for pending in item["unfilled_requests"]:
            require(pending["id"] not in entries and pending["attempts"], f"Missing failed-capture evidence: {pending['id']}")
    return entries, len(attempts), omitted


def check_structure(evidence, table_manifest=None):
    node_schema = verifier("node")
    edge_schema = verifier("edge")
    for schema, invalid in [(node_schema, {"label": "incomplete"}), (edge_schema, {"relation": "guessed_parent"})]:
        require(not schema.is_valid(invalid), "Schema accepted invalid input")
    nodes = {}
    node_counts = Counter()
    edge_counts = Counter()
    incoming = Counter()
    outgoing = defaultdict(list)
    definitions = Counter()
    authority_endpoints = {}
    asjc_numeric = 0
    for row in read_rows("nodes", node_schema, table_manifest):
        identifier, system, eid = (row[key] for key in ("id", "system", "evidence_id"))
        require(identifier not in nodes and identifier.startswith(f"{system}:"), f"Invalid or duplicate node key: {identifier}")
        require(evidence[eid]["system"] == system and evidence[eid]["version"] == row["version"],
                f"Node version or system differs from evidence: {identifier}")
        nodes[identifier] = (system, row["kind"], row["version"])
        if system in {"ANZSRC-FOR", "OECD-FORD"}:
            authority_endpoints[identifier] = row
        node_counts[system] += 1
        if row.get("definition"):
            definitions[system] += 1
        if eid == "ASJC-WAYBACK-15181" and row["source_code"]:
            require(bool(re.fullmatch(r"[0-9]{4}", row["source_code"])), "ASJC numeric field contains a search alias")
            asjc_numeric += 1
    seen = set()
    for row in read_rows("edges", edge_schema, table_manifest):
        child, parent, relation = (row[key] for key in ("child_id", "parent_id", "relation"))
        key = (child, parent, relation)
        require(child in nodes and parent in nodes and child != parent and key not in seen,
                f"Duplicate, dangling or self-referencing edge: {key}")
        seen.add(key)
        child_system, child_kind, child_version = nodes[child]
        parent_system, parent_kind, parent_version = nodes[parent]
        require(child_system == parent_system == evidence[row["evidence_id"]]["system"] and
                child_version == parent_version, f"Cross-system or cross-version edge: {key}")
        if relation == "position_of":
            require(child_kind == "tree_position" and parent_kind == "descriptor",
                    f"Unexpected MeSH position relationship: {key}")
        else:
            incoming[child] += 1
            outgoing[parent].append(child)
        edge_counts[child_system] += 1
    queue = deque(node for node in nodes if not incoming[node])
    visited = 0
    while queue:
        parent = queue.popleft()
        visited += 1
        for child in outgoing.get(parent, []):
            incoming[child] -= 1
            if incoming[child] == 0:
                queue.append(child)
    require(visited == len(nodes), "Hierarchy contains a cycle")
    expected = read_json(OUT / "summary.json")
    actual = {key: {"nodes": value, "edges": edge_counts[key]} for key, value in node_counts.items()}
    require(expected["by_system"] == actual and expected["nodes"] == len(nodes)
            and expected["edges"] == len(seen), "Summary counts do not match normalized data")
    crosswalk = ROOT / "02_taxonomy/classification_mapping.csv"
    count = 0
    mappings = set()
    with crosswalk.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            for side in ("source", "target"):
                identifier = row[f"{side}_node_id"]
                require(identifier in nodes, f"Unknown mapping endpoint: {identifier}")
                system, _, version = nodes[identifier]
                require(system == row[f"{side}_system"] and (version or "") == row[f"{side}_version"],
                        f"Mapping endpoint version drift: {identifier}")
            require(row["source_system"] != row["target_system"], "Expected cross-system mapping")
            require(set(row["evidence_ids"].split("|")) <= set(evidence), "Unknown mapping evidence")
            require(row["relation"] in {"official_correspondence", "official_partial_correspondence",
                                        "overlap", "related"}
                    and row["locator"] and row["rationale"], "Invalid mapping relation or source")
            key = (row["source_node_id"], row["target_node_id"], row["relation"])
            require(key not in mappings, f"Duplicate crosswalk relation: {key}")
            mappings.add(key)
            count += 1
    require(asjc_numeric == 334, "Historical ASJC table did not yield 334 numeric codes")
    require(all(definitions[key] for key in ["GO", "MESH", "EDAM", "ANZSRC-FOR", "ANZSRC-TOA", "ANZSRC-SEO"]),
            "Expected official definitions missing from structured output")
    field_report = check_abs_field_ledger(ABS_FIELDS.read_bytes(), read_json(ABS_FIELD_REPLAY), evidence, authority_endpoints)
    return len(nodes), len(seen), count, dict(sorted(definitions.items())), field_report


def check_abs_field_ledger(body, replay, evidence, authority_endpoints):
    ledger = json.loads(body)
    source = ledger["source"]
    require(source["evidence_id"] == "ANZSRC-FORD-XLSX"
            and source["sha256"] == evidence["ANZSRC-FORD-XLSX"]["source_sha256"]
            and source["sheet"] == "Table 1" and source == replay["source"],
            "ABS field ledger source differs from the registered workbook replay")
    require(ledger["direction"] == "ANZSRC-FOR-2020_to_OECD-FORD-2015"
            and ledger["interpretation"] == "explicit_source_scope_constraint"
            and replay["authorizes_current_version_merge"] is False,
            "ABS field ledger must retain source-scope constraints")
    counts = Counter()
    examined = set()
    cells = set()
    for row in ledger["constraints"]:
        pair = (row["for_code"], row["ford_code"])
        require(re.fullmatch(r"[0-9]{6}", pair[0]) and re.fullmatch(r"[1-6]\.[0-9]+", pair[1])
                and pair not in examined, f"Invalid or repeated ABS field and FORD pair: {pair}")
        examined.add(pair)
        column = {"explicit_inclusion": "E", "explicit_exclusion": "F"}.get(row["constraint"])
        block, cell = row["location"]["ford_block"], row["location"]["field_cell"]
        require(column and re.fullmatch(r"B[1-9][0-9]*", block)
                and re.fullmatch(rf"{column}[1-9][0-9]*", cell)
                and int(block[1:]) <= int(cell[1:]) and cell not in cells,
                f"Invalid ABS field column or position: {block},{cell}")
        cells.add(cell)
        for side, system, code in (("for", "ANZSRC-FOR", pair[0]), ("ford", "OECD-FORD", pair[1])):
            identifier = f"{system}:{code}"
            found = authority_endpoints.get(identifier)
            original_label = row[f"{side}_label_in_source"]
            require(bool(original_label.strip()), f"ABS original label missing: {identifier}")
            if found is None:
                expected = {"status": "missing_current_endpoint", "node_id": None}
            else:
                same = " ".join(found["label"].split()).casefold() == " ".join(original_label.split()).casefold()
                expected = {"status": "label_matches" if same else "label_differs", "node_id": identifier,
                            "label": found["label"], "version": found["version"]}
            require(row["normalized_endpoints"][side] == expected, f"ABS endpoint evidence drift: {identifier}")
        counts[row["constraint"]] += 1
    require(dict(counts) == ledger["counts"] == replay["rows"]
            and hashlib.sha256(body).hexdigest() == replay["ledger_sha256"],
            "ABS field ledger differs from its full workbook replay")
    return dict(counts)


def check_image_work(evidence):
    amendment_report = read_json(BASE / "GB_AMENDMENTS.json")
    require(amendment_report["base_standard"] == "GB/T 13745-2009", "Wrong base standard")
    amendment_summary = {}
    for amendment in amendment_report["amendments"]:
        number = amendment["number"]
        entry = evidence[amendment["evidence_id"]]
        require(entry["derived_from"] == amendment["derived_from"] and entry["path"] == amendment["image_path"]
                and entry["approved_on"] == amendment["approval_date"]
                and entry["effective_on"] == amendment["effective_date"], "Amendment identity or dates differ")
        operations = amendment["operations"]
        codes = {row["code"] for row in operations}
        require(len(operations) == len(codes) and all(
            len(row["code"]) in (5, 7) and row["code"][:-2] == row["parent_code"]
            and row["action"] in ("add", "delete") and row["label"] and row["locator"]
            for row in operations), "Invalid amendment operations")
        require(all(target in codes for row in operations for target in row.get("see_also", [])),
                "Missing amendment cross-reference")
        amendment_summary[number] = dict(Counter(row["action"] for row in operations))
    require(amendment_summary == {1: {"add": 14, "delete": 1}, 2: {"add": 7}},
            "Expected two separately verified amendments")

    transcriptions = read_json(BASE / "TRANSCRIPTIONS.json")["nodes"]
    gb = [x for x in transcriptions if x["evidence_id"].startswith("GB-PREVIEW-")]
    nsfc = [x for x in transcriptions if x["evidence_id"].startswith("NSFC-")]
    for prefix, total in (("C", 22), ("H", 35), ("T", 5)):
        expected = {f"{prefix}{i:02}" for i in range(1, total + 1)}
        actual = {x["code"] for x in nsfc if x["parent_code"] == prefix}
        require(expected == actual, f"Missing visually verified NSFC {prefix} codes")
    require(sum(len(row["code"]) == 3 for row in gb) == 62, "GB contents should cover all 62 headings")

    review = read_json(BASE / "image_review/audit.json")
    units = {row["unit"]: row for row in review["units"]}
    require(len(units) == len(review["units"]) == 132, "OCR audit missing GB or NSFC source units")
    require(sum(x["section"] == "base_table" for x in units.values()) == 84, "GB Table 1 page count drift")
    counts = Counter()
    paired = Counter()
    with (BASE / "image_review/candidates.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            source = units[row["unit"]]
            require(source["evidence_id"] == row["evidence_id"] in evidence and
                    source["viewer_page"] == row["viewer_page"], "Untraceable OCR row")
            require(row["review_status"] == "needs_visual_review" and
                    row["code_passes"] == len(row["ocr_modes"]) and row["code_passes"] in (1, 2)
                    and all(isinstance(i, int) and i >= 0 for i in row["box"]), "Invalid OCR row")
            system = "GB" if row["viewer_page"] is not None else "NSFC"
            counts[system] += 1
            paired[system] += row["code_passes"] == 2
    for key in ("GB", "NSFC"):
        require(counts[key] == review["by_system"][key]["candidate_rows"]
                and paired[key] == review["by_system"][key]["two_pass_code_rows"], "OCR count mismatch")
    return {
        "amendments": amendment_summary, "verified_gb_base_rows": len(gb),
        "verified_nsfc_image_rows": len(nsfc), "ocr_candidates": dict(counts),
        "ocr_source_units": len(units),
    }


def check_dependency_graph(records, reference_key, label):
    graph = {record["id"]: record[reference_key] for record in records}
    require(len(graph) == len(records), f"Duplicate {label} ID")
    for identifier, references in graph.items():
        require(isinstance(references, list) and all(isinstance(ref, str) for ref in references)
                and len(set(references)) == len(references)
                and set(references) <= graph.keys() - {identifier},
                f"Invalid {label} dependency: {identifier}")
    try:
        return tuple(TopologicalSorter(graph).static_order())
    except CycleError as error:
        raise ValueError(f"Circular {label} dependency: {' -> '.join(error.args[1])}") from error


def check_gate_states(tracker, evidence):
    states = tracker["gates"]
    require(set(states) == {f"G{number}" for number in range(1, 6)}, "Invalid gate identifiers")
    require(states["G1"] in {"open", "passed_dual_track"}, "Invalid G1 state")
    if states["G1"] == "passed_dual_track":
        require("P03-G1-CONFIRMATION" in evidence and tracker.get("active_research_tracks") == ["A", "E"],
                "Dual-track G1 has no decision evidence")

    accepted = []
    predecessor_passed = states["G1"] == "passed_dual_track"
    for gate in ("G2", "G3", "G4", "G5"):
        status = states[gate]
        require(status in {"open", "passed"}, f"Invalid {gate} state")
        if status == "passed":
            require(predecessor_passed, f"{gate} approval requires its predecessor")
            accepted.append(gate)
        predecessor_passed = status == "passed"

    if states["G3"] == "open":
        require(not any(task["phase"] in {"09", "10"} and task["status"] == "completed" for task in tracker["tasks"]),
                "Formal Phase 09/10 completion requires G3 approval")
    if states["G5"] == "open":
        require(not any(task["id"] == "16.20" and task["status"] == "completed" for task in tracker["tasks"]),
                "Final external submission requires G5 approval")
    if not accepted:
        return

    checkpoint_path = tracker.get("governance_checkpoint")
    require(isinstance(checkpoint_path, str) and bool(checkpoint_path), "Missing gate checkpoint reference")
    checkpoint = read_json(inside(checkpoint_path))
    rows = {row["id"]: row for row in checkpoint["gates"]}
    require(len(rows) == len(checkpoint["gates"]) and set(rows) == {"G2", "G3", "G4", "G5"},
            "Invalid gate checkpoint identifiers")
    matches = re.findall(r"^\|\s*(D-\d+)\s*\|([^\n]+)\|\s*$", (ROOT / "DECISIONS.md").read_text(), re.M)
    decision_rows = dict(matches)
    require(len(decision_rows) == len(matches), "Duplicate approval decision identifier")
    for gate in rows:
        require(rows[gate].get("status") == states[gate], f"{gate} checkpoint differs from tracker")
    for gate in accepted:
        check_gate_approval(gate, rows[gate], decision_rows)


def check_gate_approval(gate, row, decisions):
    signoff = row.get("signoff", {})
    require(row.get("unmet") == [], f"{gate} has unresolved acceptance conditions")
    fields = (signoff.get("reviewer"), signoff.get("reviewed_version"), signoff.get("reviewed_commit"))
    require(all(isinstance(value, str) and bool(value.strip()) for value in fields)
            and re.fullmatch(r"[0-9a-f]{40}", fields[2]) is not None,
            f"{gate} lacks a versioned approval record")
    decision = decisions.get(signoff.get("decision_id"), "").split("|", 1)[0].strip()
    require(re.fullmatch(rf"{gate}\s*(?:正式)?(?:通过|批准)", decision) is not None,
            f"{gate} approval has no matching DECISIONS.md status")
    for category in ("engineering", "science", "provenance_and_risk"):
        paths = signoff.get("evidence", {}).get(category)
        require(isinstance(paths, list) and bool(paths), f"{gate} approval lacks {category} evidence")
        for path in paths:
            require(isinstance(path, str) and bool(path.strip()), f"Invalid {gate} {category} evidence path")
            require(inside(path).is_file(), f"{gate} {category} evidence must identify a file")


def check_project(evidence, external_paths):
    tracker = read_json(ROOT / "TASK_TRACKER.json")
    tasks = tracker["tasks"]
    names = {task["id"] for task in tasks}
    plan = (ROOT / "MASTER_PLAN.md").read_text()
    planned = dict((tid, (title.strip(), owner.strip())) for tid, title, owner in
                   re.findall(r"^\| (\d{2}\.\d{2}) \| ([^|]+) \| ([^|]+) \|", plan, re.M))
    require(len(tasks) == len(names) == len(planned) and names == set(planned), "Tracker differs from Master Plan IDs")
    phases = check_dependency_graph(tracker["phases"], "depends_on_phases", "phase")
    require(set(phases) == {task_id.split(".", 1)[0] for task_id in planned}, "Tracker differs from Master Plan phases")
    check_dependency_graph(tasks, "depends_on", "task")
    for item in tasks:
        require((item["title"], item["owner"]) == planned[item["id"]], f"Plan title or owner drift: {item['id']}")
        require(item["phase"] == item["id"].split(".", 1)[0], f"Incorrect task phase: {item['id']}")
        if item["status"] != "planned":
            for artifact in [item["execution_log"], *item["outputs"]]:
                if artifact not in external_paths:
                    inside(artifact)
            require(set(item["evidence_ids"]) <= set(evidence), f"Unknown task evidence: {item['id']}")
    require(all(task["status"] == "completed" for task in tasks if task["id"].startswith("00.")),
            "Phase 00 task missing completion evidence")
    check_gate_states(tracker, evidence)
    return len(tasks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="Save results to the audit directory")
    parser.add_argument("--repository", action="store_true", help="Validate portable tables and record external evidence")
    args = parser.parse_args()
    external = {}
    tables = None
    if args.repository:
        placement = read_json(ROOT / "07_evidence/storage_manifest.json")
        external = {item["id"]: item for item in placement["external_evidence"]}
        tables = {item["path"]: item for item in placement["normalized_tables"]}
        require(len(external) == len(placement["external_evidence"])
                and len(tables) == len(placement["normalized_tables"]), "Duplicate storage manifest records")
    evidence, attempts, omitted = check_files(external)
    nodes, edges, mappings, definitions, field_constraints = check_structure(evidence, tables)
    image_work = check_image_work(evidence)
    tasks = check_project(evidence, {external[eid]["path"] for eid in omitted})
    report = {
        "checked_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "result": "pass_with_external_evidence" if omitted else "pass",
        "evidence": len(evidence), "acquisition_attempts": attempts,
        "external_only_evidence": sorted(omitted),
        "task_ids": tasks, "nodes": nodes, "edges": edges, "crosswalk_rows": mappings,
        "source_definitions": definitions, "image_verification": image_work, "abs_field_constraints": field_constraints,
        "checks": ["registry JSON Schema", "normalized row JSON Schemas", "negative schema inputs",
                   "stored and decoded SHA-256 for present evidence", "capture provenance",
                   "source gaps", "unique IDs and relations", "edge references and same-system/version",
                   "acyclic hierarchy", "row counts", "crosswalk endpoint versions and evidence", "ABS field scope, endpoints and workbook replay",
                   "plan/tracker parity", "task artifacts and evidence refs",
                   "acyclic task and phase dependencies", "decision gates", "GB amendment dates and code changes", "image review coverage and provenance"],
    }
    if omitted:
        report["checks"].append("indexed external evidence; originals absent from this checkout")
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        name = "phase_git_handoff_integrity.json" if args.repository else "phase_00_01_integrity.json"
        (ROOT / "11_validation/audit_reports" / name).write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
