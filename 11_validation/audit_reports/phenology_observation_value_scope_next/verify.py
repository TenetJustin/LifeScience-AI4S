"""Replay release dictionary distinctions against a fixed project baseline."""

import hashlib
import json
import re
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPT_PATH = HERE / "source_receipts.json"
RECEIPT = json.loads(RECEIPT_PATH.read_text())
BASELINE = REVIEW["baseline"]


def given(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def dictionaries():
    active = RECEIPT["harvard_dictionary"]
    failed = {key: receipt["http_status"] for key, receipt in RECEIPT.items() if key != "harvard_dictionary"}
    assert active["http_status"] == 200 and active["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", active["sha256"])
    assert failed == {
        "edi_eml": 403, "edi_registered_package": 403, "dataone_exact_object": 503, "dataone_exact_index": 503,
    }
    doc = active["anchors"]
    assert doc["visible_title_present"]
    assert len(doc["matched_detailed_metadata_links"]) == 1
    assert doc["matched_detailed_metadata_links"][0].endswith("/" + REVIEW["fixed_package"])
    prior = json.loads(given("11_validation/audit_reports/phenology_dual_track_independent_next/source_receipts.json"))
    assert prior["wood_individual"]["anchors"]["fixed_edi_package"] == [REVIEW["fixed_package"]]
    assert all(doc["phase_timing_context"].values())

    tables = doc["dictionary_tables"]
    assert {key: table["scope"] for key, table in tables.items()} == {
        "hf003-02": "daily conditions", "hf003-03": "spring phenology", "hf003-04": "fall phenology",
        "hf003-05": "mean spring dates (individual)", "hf003-06": "mean spring dates (species)",
    }
    for name in ("hf003-03", "hf003-04"):
        fields = tables[name]["fields"]
        assert fields["date"] == "date"
        assert fields["doy"].startswith("day of year") and "tree_id" in fields
        for key in ("fopn", "fpst"):
            assert fields[key].startswith("percentage of")
            assert "missing value: NA" in fields[key]
    for name in ("hf003-05", "hf003-06"):
        assert all(
            "day of year" in value and "missing value: NA" in value
            for value in tables[name]["fields"].values()
        )
    assert all(value.startswith("mean day of year") for value in tables["hf003-06"]["fields"].values())
    assert tables["hf003-03"]["fields"]["tip"] == "leaf tip growth"
    referral = json.loads(given("02_taxonomy/science_review/g2_batch64/review.json"))
    assert referral["dreq"] == REVIEW["dreq"]
    assert referral["referral_scope"]["explicit_visited_status"] and not referral["referral_scope"]["full_dreq_0190_acceptance"]
    return failed


def decide(case):
    table = case["table"]
    field = case["field"]
    value = case.get("value")
    if table == "synthetic_independent_status_profile":
        return "synthetic_negative_not_release_evidence"
    if table == "publisher_abstract":
        return "estimation_evidence_is_leaf_context_only"
    if case.get("row_present") is False:
        return "no_row_requires_visit_evidence"
    if table == "hf003-02":
        return "conditions_date_only"
    if table == "hf003-05":
        return "stage_timing_not_a_verified_visit_date"
    if table == "hf003-06":
        return "species_aggregate_not_a_visit_date"
    if field in {"date", "doy"}:
        return "dated_phenology_row_exact_visit_unproved"
    if field == "tip":
        return "vegetative_code_not_reproductive_state"
    if value == "NA":
        return "explicit_field_missing"
    if value == 0:
        return "zero_percentage_without_explicit_negative_guarantee"
    if isinstance(value, (int, float)) and 0 < value <= 100:
        return "percentage_value_conditional_on_valid_observed_row"
    return "pending_release_status_vocabulary"


if __name__ == "__main__":
    failed = dictionaries()
    decisions = {case["id"]: decide(case) for case in REVIEW["fixtures"]}
    assert len(decisions) == len(REVIEW["fixtures"])
    assert all(decisions[case["id"]] == case["expected"] for case in REVIEW["fixtures"])
    print(json.dumps({
        "baseline": BASELINE,
        "status": "publisher_dictionary_metadata_replayed",
        "publisher_dictionary_sha256": RECEIPT["harvard_dictionary"]["sha256"],
        "source_receipts_sha256": hashlib.sha256(RECEIPT_PATH.read_bytes()).hexdigest(),
        "fixed_package": REVIEW["fixed_package"],
        "blocked_routes": failed,
        "results": REVIEW["results"],
        "fixture_decisions": decisions,
        "scope_posture": REVIEW["scope_posture"],
        "formal_approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))
