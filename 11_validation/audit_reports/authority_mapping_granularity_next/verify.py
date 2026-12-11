"""Verify current fixed source pointers and fail-closed lookup of authority scopes."""

import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
BASELINE = REVIEW["baseline"]


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def check_sources():
    assert all(record["http_status"] == 200 for record in RECEIPTS.values())
    evidence = {record["id"]: record for record in json.loads(fixed("07_evidence/evidence_registry.json"))["evidence"]}
    for key, identifier in (
        ("crosswalk", "ANZSRC-FORD-XLSX"), ("current_for", "ANZSRC-FOR-XLSX"), ("oecd_pdf", "FORD-2015"),
    ):
        recorded = RECEIPTS[key]
        assert recorded["url"] == evidence[identifier]["source_url"]
        assert recorded["sha256"] == evidence[identifier]["source_sha256"]
    table = RECEIPTS["crosswalk"]["anchors"]
    current = RECEIPTS["current_for"]["anchors"]
    pdf = RECEIPTS["oecd_pdf"]["anchors"]
    assert "30 June 2020" in table["Contents!A3"]
    assert "24 October 2025" in current["Contents!A4"]
    assert "only a part of the category matches" in table["Contents!B10"]
    assert (pdf["pdf_page"], pdf["1.5"], pdf["1.6"]) == (
        61, "1.5 Earth and related environmental sciences", "1.6 Biological sciences",
    )
    return table, current


def build_index(table, current):
    rows = list(csv.DictReader(io.StringIO(fixed("02_taxonomy/classification_mapping.csv").decode())))
    index = {}
    scope_proofs = {}
    for group in REVIEW["group_scope"]:
        source = group["source_id"]
        target = group["target_id"]
        source_code = source.split(":")[1]
        target_code = target.split(":")[1]
        matching = [row for row in rows if (row["source_node_id"], row["target_node_id"]) == (source, target)]
        assert len(matching) == 1 and matching[0]["relation"] == group["baseline_relation"]
        block, evidence = group["raw_cells"]
        assert matching[0]["locator"] == f"ABS Table 1 / {block},{evidence}"
        assert table[f"Table 1!{block}"].startswith(target_code + " ")
        literal = table[f"Table 1!{evidence}"]
        assert literal.startswith(source_code + " ")
        partial = literal.endswith("(p)")
        assert partial == (group["baseline_relation"] == "official_partial_correspondence")
        witness = group["target_scope_counterexample"]
        witness_code = witness["source_id"].split(":")[1]
        assert witness_code != source_code and table[f"Table 1!{witness['cell']}"].startswith(witness_code + " ")
        assert any(
            row["source_node_id"] == witness["source_id"] and row["target_node_id"] == target for row in rows
        )
        index["group", source_code, target_code] = "partial_group_only" if partial else "one_way_group_placement"
        scope_proofs[f"{source_code}->{target_code}"] = group["scoped_interpretation"]

    raw_edges = gzip.decompress(fixed("01_research/classification_standards/normalized/edges.jsonl.gz"))
    pairs = {
        (edge["child_id"], edge["parent_id"]) for edge in map(json.loads, raw_edges.splitlines())
        if edge["child_id"] in {"ANZSRC-FOR:410401", "ANZSRC-FOR:410206"}
    }
    assert pairs == {("ANZSRC-FOR:410401", "ANZSRC-FOR:4104"), ("ANZSRC-FOR:410206", "ANZSRC-FOR:4102")}
    assert (current["Table 3!B1050"], current["Table 3!C1051"]) == (4104, 410401)
    assert (current["Table 3!B1034"], current["Table 3!C1040"]) == (4102, 410206)
    assert re.match(r"3101 ", table["Table 1!D71"])
    supplement = {}
    for field in REVIEW["explicit_field_constraints"]:
        source_code = field["source_id"].split(":")[1]
        target_code = field["target_id"].split(":")[1]
        assert (field["source_id"], field["parent_id"]) in pairs
        assert not any(
            (row["source_node_id"], row["target_node_id"]) == (field["source_id"], field["target_id"])
            for row in rows
        )
        block, cell = field["raw_cells"]
        assert table[f"Table 1!{block}"].startswith(target_code + " ")
        assert table[f"Table 1!{cell}"].startswith(source_code + " ")
        assert table[f"Table 1!{cell[0]}8"] == field["source_column"]
        relation = {"E": "explicit_inclusion", "F": "explicit_exclusion"}[cell[0]]
        assert field["relation"].startswith("officially_" + {"E": "included", "F": "excluded"}[cell[0]])
        index["field", source_code, target_code] = relation
        supplement[f"{source_code}->{target_code}"] = {"role": relation, "cells": [block, cell]}
    return index, scope_proofs, supplement


def main():
    table, current = check_sources()
    index, scope_proofs, supplement = build_index(table, current)
    results = {
        case["id"]: index.get((case["level"], case["source"], case["target"]), "unproved")
        for case in REVIEW["fixtures"]
    }
    assert len(results) == len(REVIEW["fixtures"])
    assert all(results[case["id"]] == case["expected"] for case in REVIEW["fixtures"])
    print(json.dumps({
        "baseline": BASELINE,
        "status": "bounded_scope_replay_passed",
        "source_receipts_sha256": hashlib.sha256((HERE / "source_receipts.json").read_bytes()).hexdigest(),
        "source_access": {key: record["http_status"] for key, record in RECEIPTS.items()},
        "group_findings": scope_proofs,
        "unmaterialized_explicit_field_constraints": supplement,
        "fixture_decisions": results,
        "recommendation_01_11": REVIEW["acceptance"],
        "formal_approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
