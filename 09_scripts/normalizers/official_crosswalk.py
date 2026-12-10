"""Materialize the ABS FoR group–OECD FORD correspondence without implying equivalence."""

import argparse
import csv
from io import StringIO
import json
from pathlib import Path
import re

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
TARGET = ROOT / "02_taxonomy/classification_mapping.csv"
REPORT = ROOT / "11_validation/audit_reports/phase_01_abs_crosswalk.json"
EVIDENCE = "ANZSRC-FORD-XLSX"
RELATIONS = {"official_correspondence", "official_partial_correspondence"}


def build():
    registry = json.loads((ROOT / "07_evidence/evidence_registry.json").read_bytes())
    original = next(row for row in registry["evidence"] if row["id"] == EVIDENCE)
    with (BASE / "normalized/nodes.jsonl").open(encoding="utf-8") as stream:
        nodes = {}
        for line in stream:
            if line.startswith(('{"id":"ANZSRC-FOR:', '{"id":"OECD-FORD:')):
                node = json.loads(line)
                nodes[node["id"]] = node

    book = load_workbook(ROOT / original["path"], read_only=True, data_only=True)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    official, audit = build()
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
