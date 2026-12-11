"""Project selected LCC Botany schedule rows from two byte-identified public PDFs."""

import argparse
from collections import Counter
from decimal import Decimal
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "8c36807a0e40f68a2c81b5d6d4cbb816a151fbec"
SOURCE_REGISTRY = "07_evidence/evidence_registry.json"
AUTHORITY_NODES = "01_research/classification_standards/normalized/nodes.jsonl.gz"
OUTLINE_EVIDENCE = "LCC-OUTLINE-Q"
SCHEDULE_EVIDENCE = "LCC-PUBLISHED-Q"


def git_show(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def load_sources(source_dir):
    observations = json.loads((HERE / "source_receipts.json").read_text())
    pinned = {row["id"]: row for row in json.loads(git_show(SOURCE_REGISTRY))["evidence"]}
    assert observations["unavailable_machine_readable_routes"][0]["status"] == 404
    inputs = {row["document"]: row for row in observations["sources"]}
    assert set(inputs) == {"published_outline", "detailed_schedule"}
    texts = {}
    for role, row in inputs.items():
        historical = pinned[row["evidence_id"]]
        assert row["status"] == 200 and row["effective_url"] == historical["source_url"]
        assert (row["bytes"], row["sha256"]) == (historical["source_bytes"], historical["source_sha256"])
        if source_dir:
            file = source_dir / row["id"]
            body = file.read_bytes()
            assert len(body) == row["bytes"] and sha256(body).hexdigest() == row["sha256"]
            pdf_meta = subprocess.check_output(["pdfinfo", "-rawdates", str(file)], text=True)
            values = dict(line.split(":", 1) for line in pdf_meta.splitlines() if ":" in line)
            assert int(values["Pages"]) == row["pages"]
            assert values["CreationDate"].strip() == row["pdf_creation_date"]
            assert values["ModDate"].strip() == row["pdf_modification_date"]
            layout = subprocess.check_output(["pdftotext", "-layout", str(file), "-"], text=True)
            texts[role] = layout.split("\f")
    return inputs, texts


def check_line(texts, role, page, number, text):
    if texts:
        lines = texts[role][page - 1].splitlines()
        if lines[number - 1].strip() != text:
            raise ValueError(f"Stale PDF layout locator at {role}, {page}:{number}")


def locate(item, evidence):
    return {"evidence_id": evidence, "pdf_page": item["folio"], "layout_line": item["layout_line"],
            "excerpt": item["source_line"]}


def split_source_line(item):
    identifier, label = item["source_line"].split(maxsplit=1)
    assert identifier == item["as_printed"] and label.strip()
    return label


def decimal_parts(mark):
    return [Decimal(re.match(r"\d+(?:\.\d+)?", part.removeprefix("QK").lstrip("("))[0])
            for part in mark.split("-")]


def read_records(anchor, texts):
    outline = []
    for item in anchor["outline"]:
        label = split_source_line(item)
        check_line(texts, "published_outline", item["folio"], item["layout_line"], item["source_line"])
        kind = "outline_range" if "-" in item["as_printed"] else "outline_classmark"
        outline.append({"id": item["as_printed"], "label": label, "record_kind": kind,
                        "locator": locate(item, OUTLINE_EVIDENCE)})
    outline_ids = {row["id"] for row in outline}
    assert len(outline) == len(outline_ids) == 9

    schedule = []
    for item in anchor["schedule"]:
        label = split_source_line(item)
        page = item["folio"]
        assert 262 <= page <= 312
        check_line(texts, "detailed_schedule", page, item["layout_line"], item["source_line"])
        context = item["outline_context"]
        assert context in outline_ids
        lower, upper = decimal_parts(context)
        value = decimal_parts(item["as_printed"])
        if any(not lower <= part <= upper for part in value):
            raise ValueError("Selected mark falls outside documented outline range")
        row = {"id": f'QK{item["as_printed"]}', "label": label, "record_kind": item["role"],
               "locator": locate(item, SCHEDULE_EVIDENCE),
               "outline_context": {"id": context, "relation": "located_in_published_outline_range"}}
        if (section := item.get("section_anchor")):
            check_line(texts, "detailed_schedule", page, section["layout_line"], section["source_line"])
            row["section"] = section
        if (reference := item.get("cross_reference")):
            assert item["role"] == "cross_reference_only"
            assert re.fullmatch(r"\(.+\)", item["as_printed"])
            printed_target = reference["target"] + ("+" if reference["qualifier"] == "starts_at" else "")
            assert reference["source_line"] == f"see {printed_target}"
            check_line(texts, "detailed_schedule", page, reference["layout_line"], reference["source_line"])
            row["reference"] = reference
        else:
            assert item["role"] == "classmark" and not item["as_printed"].startswith("(")
        schedule.append(row)
    if len({row["id"] for row in schedule}) != len(schedule):
        raise ValueError("Duplicate classmark or referral")
    return outline, schedule


def verify_crossref(schedule):
    direct_ids = {row["id"] for row in schedule if row["record_kind"] == "classmark"}
    referrals = {row["id"]: row["reference"] for row in schedule if row["record_kind"] == "cross_reference_only"}
    if any(item["target"] not in direct_ids for item in referrals.values()):
        raise ValueError("Referenced schedule anchor is missing")
    return referrals


def context_mappings(rows, sources):
    if any(row["relation"] != "related" or row["source"] not in sources for row in rows):
        raise ValueError("Mismatched classification scopes may only use related context")
    codes = {row["target"] for row in rows}
    targets = {}
    for line in gzip.decompress(git_show(AUTHORITY_NODES)).splitlines():
        row = json.loads(line)
        if row["id"] in codes:
            targets[row["id"]] = {field: row[field] for field in ("label", "version", "evidence_id", "locator")}
            if codes == targets.keys():
                break
    assert codes == targets.keys()
    return [row | {"authority_source": sources[row["source"]]["locator"],
                   "authority_target": targets[row["target"]]} for row in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="check the two original PDF files from the official sources")
    parser.add_argument("--structured", action="store_true")
    args = parser.parse_args()
    docs, texts = load_sources(args.source_dir)
    source = json.loads((HERE / "anchors.json").read_text())
    outline, schedule = read_records(source, texts)
    refs = verify_crossref(schedule)
    assert {row["target"] for row in refs.values()} == {"QK108", "QK644", "QK717"}
    sources = {row["id"]: row for row in outline + schedule if row["record_kind"] != "cross_reference_only"}
    rows = json.loads((HERE / "related_context.json").read_text())
    mappings = context_mappings(rows, sources)
    assert len(mappings) == 8
    old_count = sum(row["id"] == "LCC:QK" for row in map(json.loads, gzip.decompress(git_show(AUTHORITY_NODES)).splitlines()))
    assert old_count == 1

    negative_cases = {
        "equivalence_from_label": lambda: context_mappings([rows[0] | {"relation": "equivalent"}], sources),
        "redirect_without_target": lambda: verify_crossref([row for row in schedule if row["id"] != "QK717"]),
        "classmark_outside_outline": lambda: read_records({**source, "schedule": [
            row | {"outline_context": "QK900-989"} if row["as_printed"] == "644" else row
            for row in source["schedule"]
        ]}, texts),
    }
    for key, task in negative_cases.items():
        try:
            task()
        except ValueError:
            continue
        raise AssertionError(f"Invalid projection passed: {key}")
    result = {"baseline": BASELINE, "outline_entries": len(outline),
              "outline_ranges": sum(row["record_kind"] == "outline_range" for row in outline),
              "schedule_rows_by_role": dict(sorted(Counter(row["record_kind"] for row in schedule).items())),
              "related_context_mappings": len(mappings), "equivalent_mappings": 0,
              "fixed_original_hashes": {row["evidence_id"]: row["sha256"] for row in docs.values()},
              "formal_project_classification_mutations": 0, "rejected_fixtures": list(negative_cases)}
    structured = {"baseline": BASELINE, "outline": outline, "schedule": schedule, "cross_authority_context": mappings}
    print(json.dumps(structured if args.structured else result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
