"""Replay documented IMERG evaluation limits without retrieving scientific products."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def plain(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def classify(evidence, claim, value):
    roles = evidence["roles"]
    evaluation = evidence["benchmark"]
    if claim == "variant":
        actual = roles["imerg_evaluated"]
        exact = [actual[key] for key in ("family", "run", "version", "variable")]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "score":
        keys = ("interval", "grid_degrees", "required_gauge_count_at_least", "cc", "rmse_mm_per_day")
        return "confirmed_scope" if value == [evaluation[k] for k in keys] else "scope_mismatch"
    if claim == "reference":
        return "confirmed_scope" if value == roles["gauge_reference"]["provider"] else "role_mismatch"
    if claim == "calibration":
        record = roles["alternate_calibrating_stage"]["cpc_calibrates_a_distinct_gsmap_run"]
        return "confirmed_scope" if value == record.split()[0] else "role_mismatch"
    if claim == "v07_late_has_gauge_influence":
        assert roles["alternate_calibrating_stage"]["v07_late"]
        return "confirmed_scope"
    outstanding = {
        "cpc_gpcc_members_match": roles["alternate_calibrating_stage"]["same_stations_in_cpc_and_gpcc_verified"],
        "independence_verified": evaluation["record_level_independence_verified"],
        "historical_archive_available": evidence["availability"]["current_historical_full_release_hash_verified"],
    }
    assert not outstanding[claim], claim
    return "unverified"


def replay(evidence, directory):
    raw = {}
    for receipt in evidence["sources"]:
        data = (directory / receipt["cache_name"]).read_bytes()
        assert len(data) == receipt["bytes"] and sha256(data).hexdigest() == receipt["sha256"], receipt["id"]
        raw[receipt["id"]] = data.decode()

    article = raw["publisher"]
    sections = {}
    for name, start, end in (("study_data", "sec2dot1", "sec2dot2"), ("eligibility", "sec2dot2", "sec3"),
                             ("main_results", "sec3dot1", "sec3dot2")):
        sections[name] = plain(article.split(f'id="{start}-water-12-00243"', 1)[1].split(f'id="{end}-water-12-00243"', 1)[0])
    nasa = plain(raw["primary_nasa"])
    markers = {
        "imerg_v05_late_uncal": ("study_data", "We analyzed the precipitationUncal data, which is IMERG late run V05"),
        "gsmap_mvk_v7": ("study_data", "GSMaP_MVK version 7"),
        "distinct_cpc_adjusted_gsmap": ("study_data", "GSMaP_Gauge is a gauge-calibrated version based on current GSMaP_MVK and the global precipitation data from the Climate Prediction Center (CPC)"),
        "noaa_cpc_evaluation_reference": ("study_data", "The gauge-based analysis of daily precipitation data in this study was produced by the National Oceanic and Atmospheric Administration’s (NOAA’s) Climate Prediction Center"),
        "observed_daily_grid": ("study_data", "Spatial and temporal resolution of the CPC is 0.5°/day"),
        "gridding_limit": ("eligibility", "the main disadvantage is the uncertainty of resampling"),
        "eligibility_rule": ("eligibility", "only the grid containing at least one gauge for quantitative comparison"),
        "evaluation_dates": ("eligibility", "from 1 January 2015 to 31 August 2018"),
        "daily_evaluation": ("eligibility", "was evaluated in a daily scale"),
        "daily_error_correlations": ("main_results", "high CC (0.67) and low ME (0.21), low RMSE (6.38)"),
        "figure_2_comparison": ("main_results", "Figure 2. Two-dimensional scatterplots of daily precipitation for GSMaP and IMERG against CPC"),
    }
    checks = []
    for key, (section, phrase) in markers.items():
        assert phrase.casefold() in sections[section].casefold(), key
        checks.append(key)

    records = {
        "nasa_v05_and_06_late": (nasa, "In Versions 05 and 06 no adjustment was applied"),
        "nasa_v07_late_gauge": (nasa, "In Version 07 this is a climatological adjustment to the Final run, which includes gauge data at the monthly scale"),
        "nasa_gpcc_final": (nasa, "the multi-satellite data for the month with GPCC gauge"),
        "nasa_half_hour_influence": (nasa, "Its influence in each half hour is a ratio multiplier that's fixed for the month"),
        "noaa_repository_catalog": (plain(raw["primary_noaa"]), "cpc_global_precip/"),
        "old_noaa_error": (plain(raw["alternate_noaa"]), "The requested URL was not found on this server"),
        "jaxa_service_notice": (plain(raw["primary_jaxa"]), "This website is currently unavailable"),
    }
    for key, (text, phrase) in records.items():
        assert phrase.casefold() in text.casefold(), key
        checks.append(key)

    pub = evidence["publication"]
    crossref = json.loads(raw["publisher_registry"])["message"]
    assert crossref["DOI"] == pub["doi"] and crossref["page"] == pub["article"]
    assert crossref["volume"] == pub["volume"] and crossref["issue"] == pub["issue"]
    assert crossref["published"]["date-parts"] == [[2020, 1, 15]]
    checks += ["article_doi_and_number", "volume_and_issue", "official_published_date"]
    return {"verified_receipt_hashes": len(raw), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        result = classify(evidence, case["claim"], case["value"])
        assert result == case["expected"], case["id"]
        results[case["id"]] = result
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "receipts": len(evidence["sources"]),
              "fixture_results": results, "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "scientific_rerun_performed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
