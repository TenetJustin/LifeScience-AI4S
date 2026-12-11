"""Materialize the ABS FoR group–OECD FORD correspondence without implying equivalence."""

import argparse
import csv
import gzip
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import re

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
TARGET = ROOT / "02_taxonomy/classification_mapping.csv"
REPORT = ROOT / "11_validation/audit_reports/phase_01_abs_crosswalk.json"
FIELD_REPORT = BASE / "normalized/anzsrc_ford_field_constraints.json"
EVIDENCE = "ANZSRC-FORD-XLSX"
RELATIONS = {"official_correspondence", "official_partial_correspondence"}
FIELD_COLUMNS = {"E": "explicit_inclusion", "F": "explicit_exclusion"}
FIELD_HEADERS = (
    "FORD 2015 subfields (2-digit level)",
    "Included FoR 2020 Fields (6-digit level)",
    "Excluded FoR 2020 Fields (6-digit level)",
)
FORD_BLOCK = re.compile(r"([1-6]\.[0-9]+)\s+(.+)")
FOR_FIELD = re.compile(r"([0-9]{6})\s+(.+)")


def registered_source():
    registry = json.loads((ROOT / "07_evidence/evidence_registry.json").read_bytes())
    return next(row for row in registry["evidence"] if row["id"] == EVIDENCE)


def normalized_nodes():
    path = BASE / "normalized/nodes.jsonl"
    if path.is_file():
        stream = path.open(encoding="utf-8")
    else:
        stream = gzip.open(path.with_suffix(".jsonl.gz"), "rt", encoding="utf-8")
    nodes = {}
    with stream:
        for line in stream:
            if line.startswith(('{"id":"ANZSRC-FOR:', '{"id":"OECD-FORD:')):
                node = json.loads(line)
                nodes[node["id"]] = node
    return nodes


def registered_workbook(workbook=None):
    original = registered_source()
    path = workbook or ROOT / original["path"]
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != original["source_sha256"]:
        raise ValueError("Workbook SHA-256 differs from the registered ABS correspondence")
    return load_workbook(BytesIO(raw), read_only=True, data_only=True), digest


def build(workbook=None):
    nodes = normalized_nodes()
    book, _ = registered_workbook(workbook)
    output = {}
    issues = []
    ford_key = None
    ford_row = None
    counts = {key: 0 for key in sorted(RELATIONS)}
    try:
        for index, (heading, field, _, group) in enumerate(book["Table 1"].iter_rows(
                min_row=9, max_col=4, values_only=True), 9):
            if heading:
                ford_key = None
                ford_row = None
            if field:
                parts = re.match(r"^([1-6]\.[0-9]+)\s+", str(field))
                ford_key = parts.group(1) if parts else None
                ford_row = index if parts else None
            if not group:
                continue
            match = re.fullmatch(r"([0-9]{4})\s+(.+?)(\s+\(p\))?", str(group).strip())
            if match is None or not ford_key:
                issues.append({"row": index, "group_cell": group, "reason": "unparsed source code or FORD context"})
                continue
            code, label, partial = match.groups()
            source = nodes.get(f"ANZSRC-FOR:{code}")
            target = nodes.get(f"OECD-FORD:{ford_key}")
            if not source or not target or " ".join(source["label"].split()).casefold() != " ".join(label.split()).casefold():
                issues.append({"row": index, "group_cell": group, "ford_code": ford_key,
                               "reason": "2020 correspondence and 2025 FoR nodes differ or endpoint missing"})
                continue
            relation = "official_partial_correspondence" if partial else "official_correspondence"
            key = (source["id"], target["id"], relation)
            if key in output:
                issues.append({"row": index, "group_cell": group, "ford_code": ford_key,
                               "reason": "duplicate of an already recorded correspondence"})
                continue
            output[key] = dict(
                source_system=source["system"], source_version=source["version"], source_node_id=source["id"],
                target_system=target["system"], target_version=target["version"], target_node_id=target["id"],
                relation=relation, evidence_ids=f"{EVIDENCE}|ANZSRC-FOR-XLSX|FORD-2015",
                locator=f"ABS Table 1 / B{ford_row},D{index}",
                rationale="ABS 对照表按 FORD 小类区块列出 FoR 组。"
                          + ("组单元格附 (p)，原表定义为部分对应。" if partial else "保留发行方的对应关系。"),
                review_status="official_source_verified", reviewer="Codex",
            )
            counts[relation] += 1
    finally:
        book.close()
    return list(output.values()), {"source": EVIDENCE, "counts": counts, "unmaterialized_rows": issues}


def endpoint_check(nodes, identifier, label):
    node = nodes.get(identifier)
    if node is None:
        return {"status": "missing_current_endpoint", "node_id": None}
    same_label = " ".join(label.split()).casefold() == " ".join(node["label"].split()).casefold()
    return {
        "status": "label_matches" if same_label else "label_differs",
        "node_id": node["id"],
        "version": node["version"],
        "label": node["label"],
    }


def field_constraints(sheet, nodes):
    if tuple(sheet[cell].value for cell in ("B8", "E8", "F8")) != FIELD_HEADERS:
        raise ValueError("Unexpected FoR field correspondence headers")
    rows = []
    seen = set()
    block = None
    for index, (heading, ford, _, _, included, excluded) in enumerate(
            sheet.iter_rows(min_row=9, max_col=6, values_only=True), 9):
        if heading or ford:
            match = FORD_BLOCK.fullmatch(str(ford).strip())
            block = (index, *match.groups()) if match else None
        for column, value in (("E", included), ("F", excluded)):
            if value is None or (isinstance(value, str) and not value.strip()):
                continue
            match = FOR_FIELD.fullmatch(str(value).strip())
            if match is None or block is None:
                raise ValueError(f"Unparsed field constraint or FORD block at {column}{index}")
            for_code, for_label = match.groups()
            block_index, ford_code, ford_label = block
            key = (for_code, ford_code)
            if key in seen:
                raise ValueError(f"Repeated field and FORD pair at {column}{index}: {key}")
            seen.add(key)
            rows.append({
                "for_code": for_code,
                "for_label_in_source": for_label,
                "ford_code": ford_code,
                "ford_label_in_source": ford_label,
                "constraint": FIELD_COLUMNS[column],
                "location": {"ford_block": f"B{block_index}", "field_cell": f"{column}{index}"},
                "normalized_endpoints": {
                    "for": endpoint_check(nodes, f"ANZSRC-FOR:{for_code}", for_label),
                    "ford": endpoint_check(nodes, f"OECD-FORD:{ford_code}", ford_label),
                },
            })
    return rows


def build_field_report(workbook=None):
    book, digest = registered_workbook(workbook)
    try:
        sheet = book["Table 1"]
        rows = field_constraints(sheet, normalized_nodes())
        release = sheet["A3"].value
    finally:
        book.close()
    counts = {kind: sum(row["constraint"] == kind for row in rows) for kind in FIELD_COLUMNS.values()}
    return {
        "source": {"evidence_id": EVIDENCE, "sha256": digest, "sheet": "Table 1", "release_label": release},
        "direction": "ANZSRC-FOR-2020_to_OECD-FORD-2015",
        "interpretation": "explicit_source_scope_constraint",
        "counts": counts,
        "constraints": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--field-constraints", action="store_true", help="generate the separate ABS field-scope ledger")
    parser.add_argument("--workbook", type=Path, help="local copy of the registered ABS workbook")
    args = parser.parse_args()
    if args.field_constraints:
        fields = build_field_report(args.workbook)
        content = json.dumps(fields, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if content.encode() != FIELD_REPORT.read_bytes():
                raise ValueError("Generated ABS field constraints differ from stored output")
        else:
            FIELD_REPORT.write_text(content, encoding="utf-8")
        print(json.dumps(fields["counts"], ensure_ascii=False))
        return
    official, audit = build(args.workbook)
    with TARGET.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        candidates = [row for row in reader if row["relation"] not in RELATIONS]
        header = reader.fieldnames
    out = StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    writer.writerows(official + candidates)
    csv_text = out.getvalue()
    report = json.dumps(audit, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if csv_text.encode() != TARGET.read_bytes() or report.encode() != REPORT.read_bytes():
            raise ValueError("Generated official crosswalk differs from stored outputs")
    else:
        TARGET.write_text(csv_text, encoding="utf-8")
        REPORT.write_text(report, encoding="utf-8")
    print(json.dumps({"official": len(official), "candidates": len(candidates),
                      "unmaterialized_rows": len(audit["unmaterialized_rows"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
