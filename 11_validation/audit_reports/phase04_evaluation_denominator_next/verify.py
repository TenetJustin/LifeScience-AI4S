"""Replay historical GSW validation-table arithmetic and guarded denominator roles."""

import argparse
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def classify(evidence, claim, value):
    if claim == "panel":
        panel, subgroup, denom, score = value
        exact = evidence["table_extended_1"]["numbers"][panel][subgroup]
        return "confirmed_scope" if [denom, score] == [exact["panel_n"], exact["accuracy_pct"]] else "scope_mismatch"
    if claim == "count_role":
        assert value in evidence["asset_roles"]["per_pixel_counters"]
        return "valid_ratio_denominator" if value == "valid_obs" else "not_ratio_denominator"
    if claim == "state":
        if value["masked"]:
            return "coverage_unknown"
        if value["valid"] == 0:
            return "no_valid_observation"
        return "observed_not_detected" if value["detected"] == 0 else "observed_detected"
    if claim == "month_weights":
        monthly = [Fraction(water, valid) for water, valid in value if valid]
        return f"{float(sum(monthly) / len(monthly)):.6f}"
    if claim == "pooled_ratio":
        water, valid = map(sum, zip(*value, strict=True))
        return f"{float(Fraction(water, valid)):.6f}"
    if claim == "faq_bound_is_subgroup":
        assert value == evidence["historic_scope"]["aggregate_faq_missed_water_bound_pct"]
        return "unsupported_scope"
    if claim == "reference_count":
        assert value == evidence["historic_scope"]["source_images"]
        return "different_denominator"
    pending = {
        "historical_score_covers_expansion": evidence["historic_scope"]["historical_accuracy_applied_to_later_extensions"],
        "in_situ_classifier_truth": evidence["historic_scope"]["field_in_situ_reference_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def verify_transcription_arithmetic(rows):
    totals = 0
    for panel in rows.values():
        for subgroup in panel.values():
            n = subgroup["first_row_as_printed"] + subgroup["correct_water"]
            exact = Decimal(100 * subgroup["correct_water"]) / Decimal(n)
            rounded = exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            assert n == subgroup["panel_n"] and str(rounded) == subgroup["accuracy_pct"]
            totals += 1
        assert panel["overall"]["panel_n"] == panel["permanent"]["panel_n"] + panel["seasonal"]["panel_n"]
    return totals


def source_replay(evidence, directory):
    snapshots = {}
    for receipt in evidence["sources"]:
        file = directory / receipt["cache_name"]
        raw = file.read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        snapshots[receipt["id"]] = file

    def text(key):
        return plain(snapshots[key].read_text())

    table = text("validation_table_page")
    faq = text("producer_faq")
    release = text("producer_release_page")
    metadata = text("catalog_metadata")
    mapping = text("catalog_mapping")
    guide_text = subprocess.check_output(["pdftotext", "-layout", snapshots["producer_technical_guide"], "-"], text=True)
    guide = [" ".join(page.split()) for page in guide_text.split("\f")]
    raw_table = snapshots["validation_table_page"].read_text()
    checks = []
    image_url = next(rec["url"] for rec in evidence["sources"] if rec["id"] == "validation_table_image")
    assert image_url.removeprefix("https:") in raw_table
    checks.append("publisher_validation_table_image_link")
    assert snapshots["validation_table_image"].read_bytes().startswith(b"\xff\xd8")
    checks.append("publisher_validation_table_image_format")
    assertions = {
        "historical_publication_abstract": (text("original_article"), "analysed more than three million Landsat images"),
        "table_commission_panel_caption": (table, "commission error by sensor and by seasonality class"),
        "table_omission_panel_caption": (table, "omission error by sensor and by seasonality class"),
        "faq_control_sample": (faq, "calculated using over 40,000 control points"),
        "faq_input_images": (faq, "3,066,102 individual images"),
        "faq_original_error_claim": (faq, "less than 1% of false water detections, and that less than 5% of water surfaces were missed"),
        "release_original_validation": (release, "the exact validated dataset on which the published analysis is based"),
        "release_extension_not_validated": (release, "not subjected to the validation applied to the original dataset"),
        "monthly_weighting": (guide[2], "water detections (WD) and valid observations (VO) from the same months are summed"),
        "monthly_aggregation": (guide[2], "Averaging the results of all monthly WOmonth calculations"),
        "monthly_bias": (guide[2], "Without monthly weighting"),
        "separate_counts": (metadata, "water detections, valid observations, and total observations"),
        "undetected_areas_masked": (metadata, "where water has never been detected are masked"),
        "mapping_value_mask": (mapping, "the mask value for the occurrence band is equal to the band value"),
    }
    for key, (document, marker) in assertions.items():
        assert marker.casefold() in document.casefold(), key
        checks.append(key)
    citation = json.loads(snapshots["article_registry"].read_text())["message"]
    assert citation["DOI"] == evidence["article"]["doi"] and citation["page"] == evidence["article"]["pages"]
    assert citation["published"]["date-parts"] == [[2016, 12, 7]]
    checks += ["paper_doi_and_pages", "paper_published_date"]
    return {"source_hashes": len(snapshots), "checks": checks, "table_image_transcription_reviewed_manually": True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    previous = subprocess.check_output(["git", "show", f"{evidence['baseline']}:{evidence['prior_review']}"], cwd=ROOT, text=True)
    assert "1984–2015" in previous
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        actual = classify(evidence, case["claim"], case["value"])
        assert actual == case["expected"], case["id"]
        results[case["id"]] = actual
    count = verify_transcription_arithmetic(evidence["table_extended_1"]["numbers"])
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "table_rows_arithmetically_replayed": count,
              "source_replay": source_replay(evidence, args.source_cache) if args.source_cache else None,
              "original_validation_dataset_recomputed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
