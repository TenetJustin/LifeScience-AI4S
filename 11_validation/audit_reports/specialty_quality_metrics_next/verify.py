#!/usr/bin/env python3
"""Exercise five specialist metrics on synthetic metadata and observation profiles."""

import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def ct_spacing(item):
    if not item or item.get("iod") is None or type(item.get("frames")) is not int or item["frames"] <= 0:
        return "unknown", "missing_image_header_identity"
    if item["iod"] != "CT Image" or item["frames"] != 1:
        return "excluded", "outside_classic_single_frame_profile"
    if any(type(item.get(axis)) is not int or item[axis] <= 0 for axis in ("rows", "columns")):
        return "unknown", "image_dimensions_unverified"
    if item["rows"] == 1 or item["columns"] == 1:
        return "excluded", "documented_single_row_or_column"
    if item.get("spacing") is None or item.get("unit") is None or item.get("axis_order") is None:
        return "unknown", "spacing_header_or_interpretation_missing"
    values = item["spacing"]
    if not isinstance(values, list) or len(values) != 2:
        return "fail", "spacing_pair_required"
    if item["unit"] != "mm" or item["axis_order"] != ["row", "column"]:
        return "fail", "spacing_unit_or_order_mismatch"
    try:
        numeric = [Decimal(str(value)) for value in values]
    except InvalidOperation:
        return "fail", "spacing_not_numeric"
    if not all(value.is_finite() and value > 0 for value in numeric):
        return "fail", "spacing_not_finite_and_positive"
    return "pass", "spacing_profile_verified"


def land_class(cell, allowed):
    if not cell or cell.get("is_nodata") is None or cell.get("layer") is None:
        return "unknown", "tile_mask_unverified"
    if cell.get("layer") != "Map":
        return "fail", "not_worldcover_map_band"
    if cell["is_nodata"] is True:
        return "excluded", "documented_nodata_mask"
    if cell["is_nodata"] is not False or cell.get("code") is None:
        return "unknown", "tile_value_unverified"
    if type(cell["code"]) is not int or cell["code"] not in allowed:
        return "fail", "map_class_code_outside_table_3"
    return "pass", "map_class_code_valid"


def reference_pair(item, allowed):
    if not item:
        return "unknown", "missing_reference_pair"
    if item.get("independent") is False or item.get("training_overlap") is True:
        return "ineligible", "reference_not_independent_of_model"
    dimensions = ("spatial_match", "temporal_match", "legend_match")
    if any(item.get(name) is False for name in dimensions):
        return "ineligible", "reference_support_or_legend_mismatch"
    if (item.get("independent") is not True or item.get("training_overlap") is not False
            or item.get("rights_verified") is not True or any(item.get(name) is not True for name in dimensions)):
        return "unknown", "reference_independence_rights_or_alignment_unverified"
    if item.get("map_code") not in allowed or item.get("reference_code") not in allowed:
        return "unknown", "comparison_class_unverified"
    if item["map_code"] != item["reference_code"]:
        return "fail", "eligible_pair_disagreement"
    return "pass", "eligible_pair_agreement"


def daily_window(manifest, missing_code):
    expected, observations = manifest["expected_dates"], manifest["observations"]
    dates = [date.fromisoformat(value) for value in expected]
    if dates != sorted(set(dates)):
        raise ValueError("The planned station calendar must contain unique ascending dates")
    bins = defaultdict(list)
    for observation in observations:
        if (observation.get("station"), observation.get("element"), observation.get("source_series_id")) == (
                manifest["station"], "TMAX", manifest["source_series_id"]):
            bins[observation.get("date")].append(observation)
    results = []
    for value in expected:
        readings = bins[value]
        if not readings:
            results.append(("unknown", "expected_station_day_not_observed"))
            continue
        if len(readings) != 1:
            results.append(("fail", "ambiguous_duplicate_station_day"))
            continue
        row = readings[0]
        if row.get("value") in (None, missing_code) or row.get("qflag") is None:
            results.append(("unknown", "missing_value_or_quality_flag"))
        elif type(row["value"]) is not int or row.get("unit") != "tenths_celsius":
            results.append(("fail", "tmax_type_or_unit_mismatch"))
        elif row["qflag"] != "":
            results.append(("fail", "noaa_qa_flag_in_clean_series_profile"))
        else:
            results.append(("pass", "complete_daily_tmax"))
    return results


def document_claim(item, cutoff):
    if not item or not item.get("planned_doi") or not item.get("observed_doi"):
        return "unknown", "publication_identity_unverified"
    if item["planned_doi"].lower() != item["observed_doi"].lower():
        return "fail", "publication_doi_mismatch"
    if item.get("authoritative_status_checked") is not True or item.get("status_cutoff") != cutoff:
        return "unknown", "editorial_status_unverified"
    if item.get("status") == "retracted":
        return "fail", "retracted_claim_is_not_positive_support"
    if item.get("status") != "checked_for_available_notices":
        return "unknown", "editorial_review_open_or_ambiguous"
    if item.get("scope_verified") is not True or not item.get("primary_locator"):
        return "unknown", "claim_scope_or_source_locator_unverified"
    return "pass", "localized_positive_source_evidence"


def summarize(items, metric):
    states = Counter(state for state, _ in items)
    planned = len(items)
    evaluated = states["pass"] + states["fail"]
    fraction = states["pass"] / evaluated if evaluated else None
    threshold = metric["threshold"]["required_fraction"]
    if threshold is None:
        disposition = "task_threshold_unset" if evaluated else "insufficient_evidence"
    elif states["fail"] and threshold == 1:
        disposition = "fails_profile_contract"
    elif not evaluated or evaluated != planned - states["excluded"]:
        disposition = "insufficient_evidence"
    else:
        disposition = "matches_profile_contract" if fraction >= threshold else "fails_profile_contract"
    return {
        "planned": planned, "excluded": states["excluded"], "eligible_evaluated": evaluated,
        "successes": states["pass"], "failures": states["fail"], "unknown": states["unknown"],
        "ineligible": states["ineligible"], "observed_proportion_in_evaluated_scope": fraction,
        "threshold_status": disposition,
        "outcomes": [{"state": state, "reason": reason} for state, reason in items],
    }


def main():
    registry = read("metric_registry.json")
    metrics = registry["metrics"]
    receipts = read("source_receipts.json")["sources"]
    assert {ref for metric in metrics.values() for ref in metric["sources"]} == set(receipts)
    assert all(source["status"] == 200 and source["sha256"] for source in receipts.values())
    allowed = metrics["worldcover_class_codes"]["allowed_codes"]
    assert allowed == receipts["ESA-WC-PUM2"]["table_3_map_class_codes"]
    missing = metrics["ghcnd_tmax_daily_adequacy"]["missing_code"]
    assert missing == receipts["NOAA-GHCND"]["verified_daily_field_states"]["sentinel"]
    assert receipts["DICOM-CT-ANATOMY"]["verified_image_plane_module_usage"] == "M"
    assert receipts["DICOM-IMAGE-PLANE"]["verified_pixel_spacing_type"] == 1
    ct = {"iod": "CT Image", "frames": 1, "rows": 8, "columns": 12, "spacing": ["0.8", "1.2"],
          "unit": "mm", "axis_order": ["row", "column"]}
    pixel = {"layer": "Map", "is_nodata": False, "code": 95}
    reference = {"map_code": 95, "reference_code": 95, "independent": True, "training_overlap": False,
                 "spatial_match": True, "temporal_match": True, "legend_match": True, "rights_verified": True}
    tmax = {"station": "fictional-station", "element": "TMAX", "source_series_id": "synthetic-noaa-release",
            "date": "2024-02-29", "value": 0,
            "qflag": "", "unit": "tenths_celsius"}
    series = {"station": tmax["station"], "source_series_id": tmax["source_series_id"],
              "expected_dates": ["2024-02-29"], "observations": [tmax]}
    cutoff = "2026-12-10"
    document = {"planned_doi": "10.0000/synthetic-study.fixture", "observed_doi": "10.0000/synthetic-study.fixture",
                "authoritative_status_checked": True, "status_cutoff": cutoff,
                "status": "checked_for_available_notices", "scope_verified": True, "primary_locator": "Synthetic table 1"}
    outcomes = []

    def check(case, metric, items, expected, disposition=None):
        summary = summarize(items, metrics[metric])
        got = [state for state, _ in items]
        outcomes.append({"case": case, "metric": metric, "summary": summary, "expected": expected,
                         "passed": got == expected and (disposition is None or summary["threshold_status"] == disposition)})

    header = "ct_pixel_spacing"
    code = "worldcover_class_codes"
    equality = "worldcover_reference_agreement"
    temporal = "ghcnd_tmax_daily_adequacy"
    trace = "literature_claim_traceability"
    check("ct_non_square_spacing_in_header_order", header, [ct_spacing(ct)], ["pass"], "matches_profile_contract")
    check("ct_missing_spacing_not_inferred", header, [ct_spacing({**ct, "spacing": None})], ["unknown"], "insufficient_evidence")
    check("ct_zero_spacing_in_multi_axis_image", header, [ct_spacing({**ct, "spacing": [0, 1]})], ["fail"])
    check("ct_pair_order_reversed", header, [ct_spacing({**ct, "axis_order": ["column", "row"]})], ["fail"])
    check("ct_known_single_row_exclusion_does_not_create_denominator", header,
          [ct_spacing({**ct, "rows": 1, "spacing": [0, 1]})], ["excluded"], "insufficient_evidence")
    check("map_all_declared_codes", code, [land_class({**pixel, "code": item}, allowed) for item in allowed],
          ["pass"] * len(allowed), "matches_profile_contract")
    check("map_undeclared_zero_is_not_assumed_nodata", code, [land_class({**pixel, "code": 0}, allowed)], ["fail"])
    check("map_explicit_mask_excludes_only_known_nodata", code,
          [land_class({**pixel, "is_nodata": True, "code": 0}, allowed), land_class(pixel, allowed)], ["excluded", "pass"],
          "matches_profile_contract")
    check("input_quality_band_is_not_a_map", code, [land_class({**pixel, "layer": "InputQuality"}, allowed)], ["fail"])
    check("map_missing_mask_retained_unknown", code, [land_class({**pixel, "is_nodata": None}, allowed)], ["unknown"])
    check("independent_pair_agreement_does_not_set_research_cutoff", equality, [reference_pair(reference, allowed)],
          ["pass"], "task_threshold_unset")
    check("self_derived_reference_not_in_denominator", equality,
          [reference_pair({**reference, "independent": False}, allowed)], ["ineligible"], "insufficient_evidence")
    check("training_overlap_excluded", equality, [reference_pair({**reference, "training_overlap": True}, allowed)], ["ineligible"])
    check("reference_date_mismatch_excluded", equality, [reference_pair({**reference, "temporal_match": False}, allowed)], ["ineligible"])
    check("unknown_label_rights_is_not_an_agreement_pair", equality,
          [reference_pair({**reference, "rights_verified": None}, allowed)], ["unknown"])
    check("eligible_disagreement_is_observed_and_not_silently_removed", equality,
          [reference_pair({**reference, "reference_code": 80}, allowed)], ["fail"], "task_threshold_unset")
    check("valid_zero_tmax_and_leap_day", temporal, daily_window(series, missing), ["pass"], "task_threshold_unset")
    check("noaa_missing_code_counted_in_expected_day_window", temporal,
          daily_window({**series, "observations": [{**tmax, "value": missing}]}, missing), ["unknown"])
    check("noaa_qa_flag_kept_in_clean_profile", temporal,
          daily_window({**series, "observations": [{**tmax, "qflag": "D"}]}, missing), ["fail"])
    check("two_station_day_records_do_not_inflate_coverage", temporal,
          daily_window({**series, "observations": [tmax, {**tmax, "value": 1}]}, missing), ["fail"])
    check("missing_station_day_not_dropped", temporal,
          daily_window({**series, "expected_dates": ["2024-02-29", "2024-03-01"]}, missing), ["pass", "unknown"])
    check("wrong_source_series_is_not_the_expected_station_day", temporal,
          daily_window({**series, "observations": [{**tmax, "source_series_id": "some-other-edition"}]}, missing), ["unknown"])
    check("traceable_claim_in_localized_primary_material", trace, [document_claim(document, cutoff)], ["pass"],
          "matches_profile_contract")
    check("different_doi_cannot_be_primary_evidence", trace,
          [document_claim({**document, "observed_doi": "10.0000/other.fixture"}, cutoff)], ["fail"])
    check("retracted_paper_does_not_count_as_positive_evidence", trace,
          [document_claim({**document, "status": "retracted"}, cutoff)], ["fail"])
    check("empty_crossmark_response_does_not_establish_status", trace,
          [document_claim({**document, "authoritative_status_checked": False}, cutoff)], ["unknown"])
    check("stale_retraction_notice_check_cannot_establish_status", trace,
          [document_claim({**document, "status_cutoff": "2026-12-09"}, cutoff)], ["unknown"])
    check("catalog_metadata_without_primary_locator_is_insufficient", trace,
          [document_claim({**document, "primary_locator": None}, cutoff)], ["unknown"])
    strata = {
        "stratum-with-eligible-reference": summarize([reference_pair(reference, allowed)], metrics[equality]),
        "stratum-awaiting-reference": summarize([reference_pair(None, allowed)], metrics[equality]),
    }
    stratum_scope_checked = (
        strata["stratum-with-eligible-reference"]["observed_proportion_in_evaluated_scope"] == 1
        and strata["stratum-awaiting-reference"]["observed_proportion_in_evaluated_scope"] is None
        and strata["stratum-awaiting-reference"]["threshold_status"] == "insufficient_evidence"
    )
    passed = sum(row["passed"] for row in outcomes)
    print(json.dumps({
        "baseline": registry["baseline"], "metric_count": len(metrics), "official_sources_verified": len(receipts),
        "scope": registry["scope"], "passed": passed, "total": len(outcomes), "cases": outcomes,
        "stratified_reference_fixture": strata, "stratum_scope_checked": stratum_scope_checked,
        "real_asset_payloads_read": 0, "empirical_domain_thresholds_frozen": 0, "g2": "open", "g3": "open",
    }, ensure_ascii=False, indent=2))
    return 0 if passed == len(outcomes) and stratum_scope_checked else 1


if __name__ == "__main__":
    raise SystemExit(main())
