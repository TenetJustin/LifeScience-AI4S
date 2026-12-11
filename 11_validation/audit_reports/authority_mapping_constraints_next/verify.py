"""Cross-check source locators, replay captured legacy behavior, and exercise preflight."""

import csv
import gzip
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from preflight import SPEC, VERSIONS, decide


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = SPEC["baseline"]
RECEIPT = HERE / "source_receipts.json"


def given(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def validate_sources():
    receipts = json.loads(RECEIPT.read_text())
    assert receipts["baseline"] == BASELINE
    records = receipts["source_receipts"]
    registry = {entry["id"]: entry for entry in json.loads(given("07_evidence/evidence_registry.json"))["evidence"]}
    for key, identifier in (
        ("crosswalk", "ANZSRC-FORD-XLSX"), ("current_for", "ANZSRC-FOR-XLSX"), ("oecd_pdf", "FORD-2015"),
    ):
        entry = records[key]
        assert entry["http_status"] == 200 and entry["bytes"] == registry[identifier]["source_bytes"]
        assert entry["sha256"] == registry[identifier]["source_sha256"]
    assert "30 June 2020" in records["crosswalk"]["anchors"]["Contents!A3"]
    assert "24 October 2025" in records["current_for"]["anchors"]["Contents!A4"]
    assert records["oecd_pdf"]["anchors"]["pdf_page"] == 61

    replay = receipts["normalizer_replay"]
    legacy_code = given("09_scripts/normalizers/official_crosswalk.py")
    assert hashlib.sha256(legacy_code).hexdigest() == replay["fixed_normalizer_sha256"]
    assert b"max_col=4" in legacy_code
    assert replay["exit_code"] == 0 and not replay["error"] and replay["scratch_input_unchanged"]
    legacy = json.loads(given("11_validation/audit_reports/phase_01_abs_crosswalk.json"))
    assert replay["output"]["official"] == sum(legacy["counts"].values()) == 283
    assert replay["output"]["unmaterialized_rows"] == len(legacy["unmaterialized_rows"]) == 3
    return records, replay


def validate_rules(records):
    table = records["crosswalk"]["anchors"]
    current = records["current_for"]["anchors"]
    ford = records["oecd_pdf"]["anchors"]
    rows = list(csv.DictReader(io.StringIO(given("02_taxonomy/classification_mapping.csv").decode())))
    relationships = {
        (line["source_node_id"], line["target_node_id"]): line for line in rows
    }
    compressed_edges = given("01_research/classification_standards/normalized/edges.jsonl.gz")
    children = {f"ANZSRC-FOR:{rule['source']}" for rule in SPEC["rules"]}
    parent_ids = {}
    for edge in map(json.loads, gzip.decompress(compressed_edges).splitlines()):
        if edge["child_id"] in children:
            parent_ids[edge["child_id"]] = edge["parent_id"]
    omitted = {}
    imaginary_inheritance_conflicts = []
    for rule in SPEC["rules"]:
        source, parent, target = rule["source"], rule["parent"], rule["target"]
        prefix = "ANZSRC-FOR:"
        assert parent_ids[prefix + source] == prefix + parent
        latest_group, latest_code, latest_label = (current["Table 3!" + cell] for cell in rule["current_label_cells"])
        assert (str(latest_group), str(latest_code)) == (parent, source)
        expected_group = relationships[prefix + parent, "OECD-FORD:" + target]
        assert expected_group["relation"] == "official_partial_correspondence"
        assert expected_group["locator"] == "ABS Table 1 / " + rule["group_locator"]
        assert expected_group["source_version"] == VERSIONS["source_version"]
        assert expected_group["target_version"] == VERSIONS["target_version"]
        assert (prefix + source, "OECD-FORD:" + target) not in relationships
        assert ford[target].startswith(target + " ")

        block, cell = rule["field_locator"].split(",")
        assert table["Table 1!" + block].startswith(target + " ")
        assert table["Table 1!" + cell] == f"{source} {latest_label.strip()}"
        assert block == rule["group_locator"].split(",")[0]
        assert table["Table 1!" + rule["group_locator"].split(",")[1]].endswith("(p)")
        negative = rule["decision"] == "official_field_exclusion"
        assert cell.startswith("F" if negative else "E")
        expected_heading = "Excluded" if negative else "Included"
        assert table["Table 1!" + cell[0] + "8"].startswith(expected_heading)
        key = f"{source}->{target}"
        omitted[key] = {"decision": rule["decision"], "locators": [block, cell]}
        if negative:
            imaginary_inheritance_conflicts.append(key)
    return omitted, imaginary_inheritance_conflicts


def run_fixtures():
    fixtures = json.loads((HERE / "fixtures.json").read_text())
    decisions = {}
    for fixture in fixtures:
        payload = VERSIONS | fixture
        decisions[fixture["id"]] = decide(payload)
        assert decisions[fixture["id"]] == fixture["expected"]
    assert len(decisions) == len(fixtures)
    with TemporaryDirectory(prefix="authority-cli-") as temporary:
        path = Path(temporary) / "proposal.json"
        codes = {}
        for key in ("climate_adaptation_exclusion", "climate_adaptation_wrong_inherited_inclusion"):
            fixture = next(fixture for fixture in fixtures if fixture["id"] == key)
            path.write_text(json.dumps(VERSIONS | fixture), encoding="utf-8")
            command = [sys.executable, "-B", str(HERE / "preflight.py"), str(path)]
            result = subprocess.run(command, capture_output=True, text=True)
            assert json.loads(result.stdout)["decision"] == fixture["expected"]
            codes[key] = result.returncode
    assert list(codes.values()) == [0, 1]
    return decisions, codes


if __name__ == "__main__":
    source_records, legacy_replay = validate_sources()
    missing, counterfactual = validate_rules(source_records)
    fixtures, cli_codes = run_fixtures()
    print(json.dumps({
        "baseline": BASELINE,
        "status": "scoped_regression_verified",
        "source_receipts_sha256": hashlib.sha256(RECEIPT.read_bytes()).hexdigest(),
        "legacy_group_only_actual_receipt": legacy_replay["output"],
        "actual_field_constraints_missing_from_legacy_csv": missing,
        "hypothetical_unconditional_group_inheritance_conflicts": counterfactual,
        "downstream_auto_promotion": "not_observed_in_scoped_inspection",
        "fixture_decisions": fixtures,
        "cli_exit_codes": cli_codes,
        "task_01_11": "partial",
        "formal_approval": False,
    }, ensure_ascii=False, indent=2))
