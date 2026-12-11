"""Replay public sources and role tests for a PM2.5 model estimation case."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def clean(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def outcome(evidence, claim, value):
    roles = evidence["data_roles"]
    ev = evidence["evaluation"]
    if claim == "reference_role":
        matches = roles[value]["role"] == "measured_target_and_validation_reference"
        return "confirmed_scope" if matches else "role_mismatch"
    if claim == "overall_metrics":
        metric = ev["main_daily_overall"]
        expected = [metric["r2"], metric["rmse"], metric["table"]]
        return "confirmed_scope" if value == expected else "scope_mismatch"
    if claim == "season_metric":
        season, r2, table = value
        matches = ev["seasonally_grouped_stats"][season] == r2 and ev["season_summary_table"] == table
        return "confirmed_scope" if matches else "scope_mismatch"
    if claim == "split":
        return "confirmed_scope" if value == [ev["split_group"], ev["folds"]] else "scope_mismatch"
    unknown = {
        "time_independent": ev["time_holdout_verified"],
        "region_independent": ev["contiguous_region_holdout_verified"],
        "feature_lineage_verified": roles["lagged_monitor_input"]["feature_sources_by_test_fold_verified"],
        "external_reproduction": ev["external_reproduction_verified"],
        "downscaled_measured_validation": roles["downscaled_grid_100m"]["independent_measurement_validation_verified"],
    }
    assert not unknown[claim], claim
    return "unverified"


def source_replay(evidence, directory):
    sources = {}
    for rec in evidence["sources"]:
        raw = (directory / rec["cache_name"]).read_bytes()
        assert len(raw) == rec["bytes"], rec["id"]
        assert sha256(raw).hexdigest() == rec["sha256"], rec["id"]
        sources[rec["id"]] = raw.decode()

    raw = sources["author_manuscript"]
    article = clean(raw)
    epa = clean(sources["measurements_catalog"])
    known = evidence["identity"]
    markers = {
        "archive_version": (article, "Author manuscript; available in PMC: 2020 Mar 10."),
        "archive_identifiers": (article, f"PMCID: {known['pmcid']} NIHMSID: {known['nihmsid']}"),
        "monitor_identity_and_range": (article, "with 2,156 monitoring sites in our study area from 2000 to 2015"),
        "monitor_daily_observation": (article, "We obtained or calculated 24-hour averaged PM"),
        "multiple_networks": (article, "Air Quality System (AQS) operated by the Environmental Protection Agency (EPA)"),
        "aod_column_observation": (article, "AOD is a column measurement of aerosols, and not the surface-level aerosol concentration"),
        "chemical_transport_predictor": (article, "CMAQ predictions"),
        "lagged_monitor_lineage": (article, "spatially lagged monitored PM 2.5 into the model as predictor variables"),
        "site_group_folds": (article, "After splitting all monitoring sites into 10 splits"),
        "sites_not_days": (article, "at the remaining 10% of monitoring sites"),
        "heldout_metric_reference": (article, "between predicted and monitored PM 2.5 at each monitoring site"),
        "main_1km_per_day": (article, "produced daily PM 2.5 predictions at 1 km × 1 km grid cells"),
        "downscale_100m": (article, "downscaled PM 2.5 predictions from 1 km × 1 km grid cells to 100 m × 100 m grid cells"),
        "epa_station_measurements": (epa, "ambient air pollution data collected by EPA, state, local, and tribal air pollution control agencies"),
        "epa_qa_scope": (epa, "data quality assurance/quality control information"),
    }
    checks = []
    for key, (doc, phrase) in markers.items():
        assert phrase.casefold() in doc.casefold(), key
        checks.append(key)
    ev = evidence["evaluation"]

    def table_rows(number):
        anchor = f'id="T{number}"'
        table = raw.split(anchor, 1)[1].split("</table>", 1)[0]
        rows = {}
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S):
            cells = [clean(cell) for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
            if cells:
                rows[cells[0]] = cells[1:]
        return rows

    summary = ev["main_daily_overall"]
    overall = table_rows(summary["table"])["Overall"]
    assert overall[:2] == [summary["r2"], summary["rmse"]]
    assert overall[4:6] == [ev["main_spatial_r2"], ev["main_temporal_r2"]]
    seasons = table_rows(ev["season_summary_table"])
    for season, r2 in ev["seasonally_grouped_stats"].items():
        assert seasons[season][0] == r2
    checks += ["overall_table_1", "season_autumn_table_3", "season_winter_table_3"]
    crossref = json.loads(sources["journal_registry"])["message"]
    library = json.loads(sources["library_registry"])["resultList"]["result"][0]
    assert crossref["DOI"] == library["doi"] == known["doi"]
    assert crossref["volume"] == known["volume"] and crossref["article-number"] == known["article_number"]
    assert crossref["published"]["date-parts"] == [[2019, 9]]
    assert library["pmcid"] == known["pmcid"] and library["firstPublicationDate"] == known["manuscript_citation_date"]
    checks += ["reported_doi", "journal_volume_article", "crossref_issue_month", "library_article_date_and_identity"]
    return {"verified_source_hashes": len(sources), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        actual = outcome(evidence, case["claim"], case["value"])
        assert actual == case["expected"], case["id"]
        results[case["id"]] = actual
    report = {
        "task": evidence["task"], "baseline": evidence["baseline"], "fixtures": results,
        "source_receipts": len(evidence["sources"]), "document_failures": len(evidence["failed_attempts"]),
        "source_replay": source_replay(evidence, args.source_cache) if args.source_cache else None,
        "scientific_rerun_performed": False,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
