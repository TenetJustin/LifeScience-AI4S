"""Replay independently recorded source structure and six adversarial parser fixtures."""

import gzip
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook

from inspect_structure import BASELINE, scan


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECEIPT_PATH = HERE / "source_receipts.json"


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def source_receipts():
    receipt = json.loads(RECEIPT_PATH.read_text())
    assert receipt["baseline"] == BASELINE
    registry = {row["id"]: row for row in json.loads(fixed("07_evidence/evidence_registry.json"))["evidence"]}
    for key, evidence_id in (("crosswalk", "ANZSRC-FORD-XLSX"), ("current_for", "ANZSRC-FOR-XLSX")):
        source = receipt["sources"][key]
        evidence = registry[evidence_id]
        assert source["http_status"] == 200
        assert (source["url"], source["bytes"], source["sha256"]) == (
            evidence["source_url"], evidence["source_bytes"], evidence["source_sha256"],
        )
    assert "30 June 2020" in receipt["crosswalk_version_label"]
    assert "24 October 2025" in receipt["current_for_version_label"]
    assert "only a part" in receipt["partial_rule_text"]
    return receipt


def structure(receipt):
    assert receipt["table"] == "Table 1"
    headers = receipt["headers"]
    assert headers["B8"] == "FORD 2015 subfields (2-digit level)"
    assert headers["D8"] == "Matching FoR 2020 Groups (4-digit level)"
    assert headers["E8"] == "Included FoR 2020 Fields (6-digit level)"
    assert headers["F8"] == "Excluded FoR 2020 Fields (6-digit level)"
    assert headers["G8"].startswith("Explanatory Notes")
    assert receipt["section_start_rows"] == [9, 53, 87, 121, 167, 181, 272]
    assert receipt["nontrackable_b_footer"] == ["B323", "B324"]
    block_by_cell = {cell: target for target, cell in receipt["ford_blocks"]}
    assert len(block_by_cell) == len(set(block_by_cell.values())) == 42
    merges = receipt["merged_ranges"]
    assert len(merges) == 32 and set(merges) - {"B323:C323", "B324:C324"} == {
        area for area in merges if re.fullmatch(r"G\d+:G\d+", area)
    }
    assert receipt["note_text_locations"] == ["G45", "G122", "G271"]
    assert not receipt["unparsed_field_cells"]

    records = receipt["field_cells"]
    positions = set()
    pairs = defaultdict(set)
    destinations = defaultdict(set)
    role_counts = Counter()
    issues = defaultdict(list)
    row_roles = defaultdict(set)
    for item in records:
        cell = item["cell"]
        role = item["direction"]
        assert item["source_data_type"] == "s" and cell not in positions
        assert item["ford"] == block_by_cell[item["block"]]
        assert cell.startswith("E" if role == "include" else "F")
        positions.add(cell)
        pair = (item["field_key"], item["ford"])
        assert not pairs[pair], f"Repeated field/target pair at {cell}"
        pairs[pair].add(role)
        if role == "include":
            destinations[item["field_key"]].add(item["ford"])
        role_counts[role] += 1
        row_roles[cell[1:]].add(role)
        if item["current_endpoint"] != "label_matched":
            issues[item["current_endpoint"]].append([cell, item["field_code"], item["ford"]])

    assert len(pairs) == len(records) == 167 and role_counts == {"include": 139, "exclude": 28}
    assert sum(len(targets) > 1 for targets in destinations.values()) == 4
    assert sum(len(roles) > 1 for roles in row_roles.values()) == 13
    no_d = [item["cell"] for item in records if not item["group_cell_nonempty"]]
    assert len(no_d) == 18 and all(cell.startswith("E") for cell in no_d)
    assert sum(item["padded"] for item in records) == 9
    assert sum(item["current_parent_in_same_block"] is False for item in records) == 10
    counts = Counter(item["current_endpoint"] for item in records)
    assert counts == {"label_matched": 155, "label_changed": 11, "code_missing": 1}
    assert issues["code_missing"] == [["E199", "450126", "5.2"]]
    assert {("F225", "440708", "5.4"), ("E258", "440708", "5.7")} <= {
        tuple(issue) for issue in issues["label_changed"]
    }
    return {
        "ford_blocks": len(block_by_cell),
        "field_pairs": dict(role_counts),
        "same_row_both_roles": 13,
        "duplicate_or_mutually_exclusive_same_pairs": 0,
        "included_at_more_than_one_target": 4,
        "field_without_d_cells": no_d,
        "fields_with_padding": 9,
        "current_parent_not_listed_in_same_ford_block": 10,
        "current_endpoint_status_counts": dict(counts),
        "not_automatically_projectable": dict(issues),
    }


def explicit_examples(receipt):
    scoped = [row for row in receipt["field_cells"] if "source_label" in row]
    expected = {
        ("410103", "1.5", "B53", "F53"), ("410103", "5.7", "B255", "E255"),
        ("410401", "1.5", "B53", "F54"), ("410401", "1.6", "B71", "E71"),
        ("450901", "1.5", "B53", "F56"), ("450901", "4.1", "B168", "E169"),
    }
    assert {(row["field_code"], row["ford"], row["block"], row["cell"]) for row in scoped} == expected
    expected_parents = {"ANZSRC-FOR:410103": "ANZSRC-FOR:4101", "ANZSRC-FOR:410401": "ANZSRC-FOR:4104",
                        "ANZSRC-FOR:450901": "ANZSRC-FOR:4509"}
    edges = map(json.loads, gzip.decompress(fixed("01_research/classification_standards/normalized/edges.jsonl.gz")).splitlines())
    actual = {row["child_id"]: row["parent_id"] for row in edges if row["child_id"] in expected_parents}
    assert actual == expected_parents
    return len(scoped)


def fixture_replay():
    book = Workbook()
    table = book.active
    entries = {
        "A9": "Natural sciences", "B10": "1.5 Earth sciences", "D10": "4101 Impacts and adaptation (p)",
        "E10": "410206 Landscape ecology", "E11": " 410206 Landscape ecology ", "F11": "410103 Climate adaptation",
        "B12": "1.6 Biological sciences", "E12": "410401 Conservation and biodiversity",
        "A13": "Engineering and technology", "E13": "410206 Landscape ecology",
        "B14": 2.1, "E14": "410206 Landscape ecology", "B15": "Footer", "F15": "410206 Landscape ecology",
        "B16": "4.1 Agriculture, forestry, and fisheries", "E16": 410103, "F16": "=1+1",
    }
    for coordinate, value in entries.items():
        table[coordinate] = value
    blocks, resets, footers, _, observed, errors = scan(table)
    assert blocks == [["1.5", "B10"], ["1.6", "B12"], ["4.1", "B16"]]
    assert resets == [9, 13] and footers == ["B14", "B15"]
    fields = {cell.coordinate: (block[0], code, has_d) for block, cell, code, _, has_d in observed}
    assert fields == {"E10": ("1.5", "410206", True), "E11": ("1.5", "410206", False),
                      "F11": ("1.5", "410103", False), "E12": ("1.6", "410401", False)}
    assert errors == [
        {"cell": "E13", "data_type": "s", "has_block": False},
        {"cell": "E14", "data_type": "s", "has_block": False},
        {"cell": "F15", "data_type": "s", "has_block": False},
        {"cell": "E16", "data_type": "n", "has_block": True},
        {"cell": "F16", "data_type": "f", "has_block": True},
    ]
    return {
        "independent_e_f_with_blank_d": ["E11", "F11"],
        "new_b_block": "E12",
        "reset_without_valid_b": "E13",
        "non_heading_b_numeric": "E14",
        "footer_not_heading": "F15",
        "numeric_and_formula_cells_rejected": ["E16", "F16"],
    }


if __name__ == "__main__":
    receipt = source_receipts()
    print(json.dumps({
        "baseline": BASELINE,
        "result": "independent_source_specification_replayed",
        "source_receipts_sha256": hashlib.sha256(RECEIPT_PATH.read_bytes()).hexdigest(),
        "observed_structure": structure(receipt),
        "scoped_field_source_examples": explicit_examples(receipt),
        "synthetic_structural_cases": fixture_replay(),
        "task_01_11": "partial",
        "formal_approval": False,
    }, ensure_ascii=False, indent=2))
