"""Replay Daymet published evaluation scopes and distinct archive identities."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def normalized(text):
    return " ".join(text.split())


def plain(html):
    return normalized(unescape(re.sub(r"<[^>]+>", " ", html)))


def result(evidence, claim, value):
    roles = evidence["validation_roles"]
    trial = evidence["table_3_case"]
    if claim == "release":
        key, doi, version = value
        release = evidence["identity"][key]
        return "confirmed_scope" if [doi, version] == [release["doi"], release["version"]] else "scope_mismatch"
    if claim == "validated_directly":
        return "confirmed_scope" if value in roles["direct_station_cross_validation"] else "scope_mismatch"
    if claim == "table_3":
        option, *reported = value
        keys = ("daily_mae_pct", "period_mae_pct", "mean_total_nstns")
        return "confirmed_scope" if reported == [trial[option][k] for k in keys] else "scope_mismatch"
    known = {"summary": roles["summary_unit"], "split": roles["holdout_unit"], "st4": roles["other_analysis"]["question"]}
    if claim in known:
        return "confirmed_scope" if value == known[claim] else "scope_mismatch"
    pending = {
        "group_disjoint": roles["whole_station_or_group_disjointness_verified"],
        "record_members_match": trial["table_1_and_table_3_same_valid_records_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def cells(document):
    found = re.search(r"<table\b[^>]*>(.*?)</table>", document, re.S)
    return [[plain(value) for value in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", found.group(1), re.S)]


def replay(evidence, cache):
    files = {}
    for receipt in evidence["sources"]:
        cache_file = cache / receipt["cache_name"]
        data = cache_file.read_bytes()
        assert len(data) == receipt["bytes"] and sha256(data).hexdigest() == receipt["sha256"], receipt["id"]
        files[receipt["id"]] = cache_file

    def text(key):
        return plain(files[key].read_text())

    def pdf(key):
        return normalized(subprocess.check_output(["pdftotext", "-layout", files[key], "-"], text=True))

    paper = text("original_paper")
    grid = pdf("grid_user_guide")
    station = pdf("station_user_guide")
    checks = []
    original = evidence["original"]
    markers = {
        "original_1km_grid": (paper, "daily meteorological dataset on a 1 km grid"),
        "original_crossvalidation_scope": (paper, "strict cross-validation analysis for temperature and precipitation"),
        "primary_data_file_contents": (paper, "model predicted primary variables (Tmax, Tmin, and Prcp)"),
        "derived_product_roles": (paper, "Estimates of other secondary variables (Srad, VP, and SWE) are derived from the primary variables"),
        "fig5_summary_denominator": (paper, "averaged over all station days for each year"),
        "fig5_tmax": (paper, "1.52 °C for V4 compared to 1.75 °C for V3"),
        "st4_radar_gauge_input": (paper, "The ST4 data merges raw radar-based precipitation estimates with automatic hourly rainfall gauge observations"),
        "st4_grid_not_station": (paper, "using the full gridded Daymet outputs as opposed to only the Daymet predictions at individual surface observing stations"),
        "st4_limitation_timing": (paper, "to assess timing of precipitation with TOO bias correction"),
        "ORNL_release_revision": (grid, "In Version 4 R1, all 2020 and 2021 files were updated"),
        "grid_guide_cites_paper": (grid, original["doi"]),
        "ORNL_withholding_unit": (station, "one observation at a time from a sample"),
        "ORNL_sample_same_day": (station, "nearby stations based on the moving Gaussian distribution of stations for tmax, tmin, or prcp on a given day"),
        "actual_doi_recovery_not_found": (text("citation_attempt"), "Page Not Found"),
    }
    for key, (document, phrase) in markers.items():
        assert phrase.casefold() in document.casefold(), key
        checks.append(key)
    source = json.loads(files["journal_registration"].read_text())["message"]
    assert source["DOI"] == original["doi"] and source["published"]["date-parts"] == [[2021, 7, 23]]
    assert source["volume"] == original["volume"] and source["article-number"] == original["article"]
    checks += ["paper_doi_date", "paper_volume_article"]
    for source, identity in (("gridded_registry", "grid_v4r1"), ("historical_station_registry", "xval_v4"),
                             ("station_r1_registry", "xval_v4r1")):
        attrs = json.loads(files[source].read_text())["data"]["attributes"]
        expected = evidence["identity"][identity]
        assert attrs["doi"] == expected["doi"] and attrs["version"] == expected["version"]
        checks.append(f"{identity}_registry")
    data = evidence["table_3_case"]
    count_rows = cells(files["station_days_table"].read_text())
    assert count_rows[1][:1] == ["station days"]
    year_counts = next(row for row in count_rows if row[0] == "2015")
    assert int(year_counts[4].replace(",", "")) == data["table_1_prcp_station_days"]
    raw_2017 = next(row for row in count_rows if row[0] == "2017")
    assert raw_2017[1] == data["table_1_2017_tmax_raw_count"]
    checks += ["table_1_sample_units", "table_1_2015_source_count", "table_1_2017_retain_publisher_string"]
    metrics_rows = cells(files["precipitation_context_table"].read_text())
    assert metrics_rows[1][:4] == ["%change mean dayMAE", "%change mean porMAE", "%change bias", "Mean Total nstns"]
    year_rows = [row for row in metrics_rows if row[0] == str(data["year"])]
    keys = ("daily_mae_pct", "period_mae_pct", "bias_pct", "mean_total_nstns")
    for row, option in zip(year_rows, ("total_day", "fractional_day"), strict=True):
        actual = [*row[1:4], int(row[4].replace(",", ""))]
        assert actual == [data[option][key] for key in keys]
        checks.append(f"table_3_2015_{option}")
    checks.append("table_3_metric_and_unit_labels")
    return {"verified_hashes": len(files), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        actual = result(evidence, case["claim"], case["value"])
        assert actual == case["expected"], case["id"]
        results[case["id"]] = actual
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "scientific_data_or_models_retrieved": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
