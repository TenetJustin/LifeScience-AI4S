"""Check publisher anchor evidence, fixed ledger differences, and scope-safe fixtures."""

import gzip
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPT_PATH = HERE / "source_receipts.json"
RECEIPT = json.loads(RECEIPT_PATH.read_text())
BASELINE = REVIEW["baseline"]
LEDGER = "01_research/classification_standards/normalized/anzsrc_ford_field_constraints.json"


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def validate_sources():
    evidence = {row["id"]: row for row in json.loads(fixed("07_evidence/evidence_registry.json"))["evidence"]}
    for key, identifier in (
        ("abs_crosswalk", "ANZSRC-FORD-XLSX"), ("abs_current_for", "ANZSRC-FOR-XLSX"), ("oecd_2015", "FORD-2015"),
    ):
        stored = evidence[identifier]
        source = RECEIPT[key]
        assert source["http_status"] == 200
        assert (source["url"], source["bytes"], source["sha256"]) == (
            stored["source_url"], stored["source_bytes"], stored["source_sha256"],
        )
    original = RECEIPT["abs_crosswalk"]["anchors"]
    current = RECEIPT["abs_current_for"]["anchors"]
    oecd = RECEIPT["oecd_2015"]["anchors"]
    assert "30 June 2020" in original["Contents!A3"] and original["Contents!C7"].endswith("FORD 2015")
    assert "24 October 2025" in current["Contents!A4"]
    assert (oecd["pdf_page"], oecd["printed_page"]) == (61, 59)
    assert oecd["table"] == "Table 2.2. Fields of R&D classification"
    return original, current, oecd


def validate_ledger(original, current, oecd):
    records = json.loads(fixed(LEDGER))["constraints"]
    all_states = Counter(
        (row["normalized_endpoints"]["for"]["status"], row["normalized_endpoints"]["ford"]["status"])
        for row in records
    )
    differing = [row for row in records if row["normalized_endpoints"]["ford"]["status"] == "label_differs"]
    assert len(records) == 167 and len(differing) == 7
    target_counts = {}
    for target in REVIEW["targets"]:
        code = target["code"]
        anchor = target["abs_locator"]
        assert original[f"Table 1!{anchor}"] == f"{code} {target['abs_label']}"
        assert oecd["labels"][code] == target["oecd_label"] and oecd["edition_marker"] == target["version"]
        if target["difference"] == "singular_plural":
            assert target["abs_label"] == target["oecd_label"] + "s"
        else:
            assert target["difference"] == "serial_comma"
            assert target["oecd_label"].replace(", and", " and") == target["abs_label"]
        rows = [row for row in differing if row["ford_code"] == code]
        assert sorted(row["location"]["field_cell"] for row in rows) == target["affected_cells"]
        assert target["affected_cells"] == original["anchored_field_cells"][anchor]
        assert all(
            row["location"]["ford_block"] == anchor and row["constraint"] == "explicit_inclusion"
            and row["ford_label_in_source"] == target["abs_label"]
            and row["normalized_endpoints"]["ford"]["version"] == target["version"]
            and row["normalized_endpoints"]["ford"]["node_id"] == f"OECD-FORD:{code}"
            and row["normalized_endpoints"]["ford"]["label"] == target["oecd_label"]
            for row in rows
        )
        target_counts[code] = len(rows)

    example = REVIEW["for_counterexample"]
    same_code = example["current_same_code"]
    same_label = example["current_same_label"]
    assert (str(current["Table 3!C1285"]), current["Table 3!D1285"]) == (same_code["code"], same_code["label"])
    assert (str(current["Table 3!C1250"]), current["Table 3!D1250"]) == (same_label["code"], same_label["label"])
    assert same_code["label"] != example["historical_label"] and same_label["label"] == example["historical_label"]
    assert same_label["code"] != example["historical_code"] == same_code["code"]
    assert str(current["Table 3!B1242"]) == same_label["parent"]
    assert str(current["Table 3!B1277"]) == same_code["parent"]
    normalized = gzip.decompress(fixed("01_research/classification_standards/normalized/edges.jsonl.gz"))
    expected_parents = {item["code"]: item["parent"] for item in (same_code, same_label)}
    parent_links = {
        row["child_id"].split(":")[1]: row["parent_id"].split(":")[1]
        for row in map(json.loads, normalized.splitlines())
        if row["child_id"] in {"ANZSRC-FOR:" + key for key in expected_parents}
    }
    assert parent_links == expected_parents
    old_rows = [row for row in records if row["for_code"] == example["historical_code"]]
    assert len(old_rows) == len(example["historical_claims"])
    for claim in example["historical_claims"]:
        old_anchor = claim["cell"]
        assert original[f"Table 1!{claim['block']}"] == f"{claim['ford']} {oecd['labels'][claim['ford']]}"
        assert original[f"Table 1!{old_anchor}"] == f"{example['historical_code']} {example['historical_label']}"
        matching = next(row for row in old_rows if row["location"]["field_cell"] == old_anchor)
        assert matching["ford_code"] == claim["ford"] and matching["constraint"] == claim["direction"]
        assert matching["normalized_endpoints"]["for"]["status"] == "label_differs"
    assert not any(row["for_code"] == same_label["code"] for row in records)
    observed = {"/".join(key): value for key, value in sorted(all_states.items())}
    assert sum(value for key, value in observed.items() if key != "label_matches/label_matches") == 19
    return target_counts, observed


def assess(fixture):
    intent = fixture["intent"]
    if intent == "locate_target":
        for target in REVIEW["targets"]:
            if (fixture.get("target"), fixture.get("version"), fixture.get("source_label"), fixture.get("source_anchor")) == (
                target["code"], target["version"], target["abs_label"], target["abs_locator"],
            ):
                return "verified_target_identity_label_variant"
        return "pending_target_evidence"
    if intent == "promote_relation":
        return "scope_promotion_requires_independent_evidence"
    if intent == "project_current_for":
        counterexample = REVIEW["for_counterexample"]
        destination = fixture.get("destination")
        if destination == counterexample["current_same_code"]["code"]:
            return "same_code_label_drift_requires_migration_evidence"
        if destination == counterexample["current_same_label"]["code"]:
            return "same_label_different_code_requires_migration_evidence"
    return "pending_migration_evidence"


if __name__ == "__main__":
    counts, ledger = validate_ledger(*validate_sources())
    decisions = {case["id"]: assess(case) for case in REVIEW["fixtures"]}
    assert len(decisions) == len(REVIEW["fixtures"])
    assert all(decisions[case["id"]] == case["expected"] for case in REVIEW["fixtures"])
    print(json.dumps({
        "baseline": BASELINE,
        "status": "bounded_endpoint_identity_replayed",
        "source_receipts_sha256": hashlib.sha256(RECEIPT_PATH.read_bytes()).hexdigest(),
        "ledger_endpoint_status_counts": ledger,
        "verified_ford_label_variants": counts,
        "ford_label_difference_rows": sum(counts.values()),
        "current_for_counterexample": REVIEW["for_counterexample"],
        "fixture_decisions": decisions,
        "scope_promotions": 0,
        "formal_approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))
