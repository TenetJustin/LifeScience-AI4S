"""Check when event counts may enter a candidate comparison matrix."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "b0349fca23a58585c837fd567f76f5334196ceea"
MAPPING = "02_taxonomy/science_review/mapping_proposals.jsonl"
INTAKE = "11_validation/audit_reports/g2_macro_type_admission_screen_next/verification.json"


def pinned(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT))


def check_sources(records, cache, review):
    raw = {}
    for record in records:
        name = record["source_id"]
        data = (cache / f"{name}.raw").read_bytes()
        assert len(data) == record["bytes"] and sha256(data).hexdigest() == record["sha256"]
        raw[name] = data
    title = json.loads(raw["neon-product"])["data"]
    product, version, doi, issued = (review["native_release"][key] for key in ("product", "version", "doi", "issued"))
    assert title["productCode"] == product
    assert all(v.casefold() in title["productRemarks"].casefold()
               for k, v in review["current_portal_table_roles"].items() if k != "historical_table_layout_proved")
    release = next(row for row in title["releases"] if row["release"] == version)
    assert release["productDoi"]["url"] == f"https://doi.org/{doi}"
    record = json.loads(raw["neon-release"])["data"]["attributes"]
    assert record["doi"] == doi and record["version"] == version
    assert any(item["dateType"] == "Issued" and item["date"] == issued for item in record["dates"])
    registration = json.loads(raw["gbif-sampling-registration"])
    expected = review["distinct_registration"]
    assert all(registration.get(key) == expected[key] for key in ("doi", "type", "version"))
    assert expected["doi"] != doi
    for name, candidates in (("gbif-survey", ("eventID", "samplingEffort", "occurrenceStatus", "absence")),
                             ("dwc-terms", ("eventID", "samplingEffort", "occurrenceStatus", "individualCount"))):
        text = raw[name].decode("utf-8", errors="replace")
        for term in candidates:
            assert term.casefold() in text.casefold(), (name, term)
    gbif_text = " ".join(unescape(re.sub(r"<[^>]*>", " ", raw["gbif-survey"].decode("utf-8"))).split())
    assert "detection (or non-detection) of an organism" in gbif_text
    assert "documentation of sampling protocol and sampling effort" in gbif_text


def assess(event, observations):
    if not event["fixed_edition"]:
        return "version_unverified"
    if event["survey_executed"] is None:
        return "survey_execution_unknown"
    if not event["survey_executed"]:
        return "not_surveyed"
    if not event["coverage_known"] or not event["in_target_scope"]:
        return "target_scope_unverified"
    if len(observations) > 1:
        return "duplicate_or_revision_pending"
    if not observations:
        return "unreported"
    state = observations[0]
    if state == "explicit_nondetection":
        return "nondetection_in_event"
    if state == "observed_count":
        return "observed_count"
    return "missing_or_invalid"


def compare_events(states, units, effort):
    if any(state not in {"observed_count", "nondetection_in_event"} for state in states):
        return "hold_unverified_cells"
    if len(set(units)) != 1 or None in effort or len(set(effort)) != 1:
        return "hold_unmatched_denominator"
    return "synthetic_comparison_ready"


def fixtures():
    event = {"fixed_edition": True, "survey_executed": True, "coverage_known": True, "in_target_scope": True}
    observations = (
        ("reported_count", {}, ["observed_count"], "observed_count"),
        ("reported_nondetection", {}, ["explicit_nondetection"], "nondetection_in_event"),
        ("blank_cell", {}, [], "unreported"),
        ("confirmed_not_surveyed", {"survey_executed": False}, [], "not_surveyed"),
        ("visit_completion_unknown", {"survey_executed": None}, [], "survey_execution_unknown"),
        ("observed_other_taxa_only", {"in_target_scope": False}, [], "target_scope_unverified"),
        ("two_assessments_unreconciled", {}, ["observed_count", "observed_count"], "duplicate_or_revision_pending"),
        ("record_flagged_invalid", {}, ["rejected"], "missing_or_invalid"),
        ("unversioned_aggregate_export", {"fixed_edition": False}, ["observed_count"], "version_unverified"),
    )
    comparisons = (
        ("matched_events", ["observed_count", "nondetection_in_event"], ["event", "event"], [1, 1], "synthetic_comparison_ready"),
        ("missing_count_in_matrix", ["observed_count", "unreported"], ["event", "event"], [1, 1], "hold_unverified_cells"),
        ("different_sampling_units", ["observed_count", "observed_count"], ["event", "season"], [1, 1], "hold_unmatched_denominator"),
        ("unknown_effort", ["observed_count", "observed_count"], ["event", "event"], [1, None], "hold_unmatched_denominator"),
        ("different_documented_effort", ["observed_count", "observed_count"], ["event", "event"], [1, 2], "hold_unmatched_denominator"),
    )
    results = {}
    for key, delta, records, expected in observations:
        results[key] = assess({**event, **delta}, records)
        assert results[key] == expected
    for key, states, units, efforts, expected in comparisons:
        results[key] = compare_events(states, units, efforts)
        assert results[key] == expected
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    review = json.loads((HERE / "review.json").read_bytes())
    proof = json.loads((HERE / "source_receipts.json").read_bytes())
    previous = pinned(INTAKE)
    assert previous["screened_dreq"]["DREQ-0234"] == "narrow_scope_ready_for_independent_review"
    assert previous["candidate_types_admitted"] == 0
    assert review["baseline"] == proof["baseline"] == BASELINE
    assert review["g2"] == "open" and not review["formal_admission"]
    assert not review["published_cross_event_matrix_proved"] and not review["distinct_registration"]["assert_same_release"]
    assert not review["current_portal_table_roles"]["historical_table_layout_proved"]
    assert proof["scientific_files_downloaded"] == 0
    originals = proof["original_api_and_document_receipts"]
    assert len({r["source_id"] for r in originals}) == len(originals) == 5
    assert all(r["status"] == 200 and len(bytes.fromhex(r["sha256"])) == 32 for r in originals)
    if options.source_cache:
        check_sources(originals, options.source_cache, review)
    mapping = {row["row"]: row for row in map(json.loads, subprocess.check_output(["git", "show", f"{BASELINE}:{MAPPING}"], cwd=ROOT).splitlines())}
    assert all(not mapping[i]["usable_for_automatic_conversion"] for i in review["related_mapping_rows"])
    assert [mapping[90]["a"], mapping[90]["e"]] == review["candidate_paths"]
    tests = fixtures()
    print(json.dumps({"baseline": BASELINE, "demand_id": review["demand_id"],
                      "published_cross_event_matrix_proved": False, "formal_admission": False, "g2": "open",
                      "native_release_identity": review["native_release"], "distinct_registration": review["distinct_registration"],
                      "source_receipt_count": len(originals), "fixture_count": len(tests), "fixtures": tests},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
