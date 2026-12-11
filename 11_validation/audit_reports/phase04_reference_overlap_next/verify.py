"""Replay official IMERG, CPC and GPCC provenance for a reference overlap assessment."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def simplify(text):
    return " ".join(text.split())


def classify(evidence, claim, value):
    dependency = evidence["dependence"]
    pathways = evidence["calibration_paths"]
    doc = evidence["nasa_document"]
    if claim == "direct_monthly":
        return "confirmed" if pathways[value]["direct_gpcc_monthly_calibration"] else "no_declared_direct_calibration"
    if claim == "late_climatology":
        assert pathways["v07_late"]["inherits_final_climatology"]
        return "confirmed"
    if claim == "shared_source_channel":
        assert dependency["cpc_and_gpcc_share_gts_source_channel"]
        return "confirmed"
    if claim == "cpc_monthly_reports":
        assert dependency["cpc_organization_is_a_monitoring_monthly_input_contributor"]
        return "confirmed"
    if claim == "era_source":
        if value.startswith("2020") and doc["boundary_conflict_unresolved"]:
            return "table_and_prose_conflict"
        if doc["table2_full_period"][0] <= value <= doc["table2_full_period"][1]:
            return pathways["v07_final_calibrated"]["underlying_early_branch"]
        assert value >= doc["table2_monitoring_start"]
        return pathways["v07_final_calibrated"]["underlying_later_branch"]
    if claim == "grid_proves_identity":
        assert not dependency["common_grid_is_independence"]
        return "unsupported"
    flags = {
        "direct_cpc_grid_reuse": dependency["direct_cpc_daily_gridded_product_use_in_imerg_verified"],
        "member_overlap": dependency["per_station_month_or_day_overlap_verified"],
        "post_qc_member_overlap": dependency["shared_input_measurements_used_after_quality_selection_verified"],
        "independence_proven": dependency["per_station_month_or_day_overlap_verified"],
    }
    assert not flags[claim], claim
    return "unverified"


def replay(evidence, source_cache):
    sources = {}
    for receipt in evidence["sources"]:
        cached = source_cache / receipt["cache_name"]
        raw = cached.read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        sources[receipt["id"]] = cached

    def pdf_pages(source_id):
        text = subprocess.check_output(["pdftotext", "-layout", sources[source_id], "-"], text=True)
        return [simplify(page) for page in text.split("\f")]

    atbd = pdf_pages("nasa_v07_atbd")
    release = pdf_pages("nasa_v07_release")
    cpc_article = pdf_pages("noaa_cpc_network")
    cpc_readme = simplify(sources["noaa_cpc_readme"].read_text())
    pages = evidence["nasa_document"]["mapped_pages"]
    checks = []
    markers = {
        "atbd_date": (atbd[pages["cover"] - 1], "13 August 2026"),
        "atbd_full_record_period": (atbd[pages["table_full"] - 1], "Full Version 2022 Jan 98 – Dec 20"),
        "atbd_monitor_record_period": (atbd[pages["table_monitor"] - 1], "Monitoring Version 2022 Jan 21 - ongoing"),
        "atbd_prose_inconsistent_year": (atbd[pages["source_routes"] - 1], "Monitoring Product for more recent years (2020-present)"),
        "atbd_cpc_monthly_synop": (atbd[pages["source_routes"] - 1], "monthly precipitation totals accumulated at NOAA/CPC from the SYNOP reports received at NOAA"),
        "atbd_gpcc_shared_gts": (atbd[pages["source_routes"] - 1], "CLIMAT reports received in near real-time via GTS"),
        "atbd_gpcc_full_extra_sources": (atbd[pages["source_routes"] - 1], "Full Data Analysis includes additional data acquired from"),
        "atbd_station_choice": (atbd[pages["source_routes"] - 1], "if data are available from more than one source for a station"),
        "atbd_late_to_final_link": (atbd[pages["run_calibration"] - 1], "half-hour land estimates to be calibrated to the Final Run with climatological coefficients"),
        "atbd_final_monthly": (atbd[pages["run_calibration"] - 1], "adjusted so that they sum to the monthly satellite-gauge combination"),
        "atbd_run_table_roles": (atbd[pages["run_table"] - 1], "Gauge adjustment Final Climatological Final Climatological GPCC analysis"),
        "release_late_climatology": (release[1], "Applied climatological adjustment to the Early and Late Runs based on the Final Run"),
        "release_v06_not_applied": (release[1], "reprocessing prevented its intended implementation in V06"),
        "cpc_institution_route": (cpc_article[0], "Global Telecommunication System (GTS), and the CPC unified daily gauge data sets"),
        "cpc_daily_resolution": (cpc_readme, "Space : 0.5deg lat / lon; Global Land Time : Daily"),
        "cpc_readme_retro_rt": (cpc_readme, "2006 - Present : Real-time version"),
        "cpc_readme_grid_station_counts": (cpc_readme, "number of gauges available in each 0.5deg lat/lon grid box"),
    }
    for key, (doc, marker) in markers.items():
        assert marker.casefold() in doc.casefold(), key
        checks.append(key)
    for source, key, needle in (
        ("dwd_full", "gpcc_full_monthly", "GTS-based and Historic Data"),
        ("dwd_monitor", "gpcc_monitoring_monthly", "SYNOP and CLIMAT data"),
    ):
        record = evidence["identities"][key]
        attrs = json.loads(sources[source].read_text())["data"]["attributes"]
        assert attrs["doi"] == record["doi_example_1_degree"] and attrs["version"] == record["version"]
        assert needle in attrs["titles"][0]["title"]
        checks.append(f"{source}_doi_and_version")
        checks.append(f"{source}_source_route")
    failed = sources["v05_attempt"].read_text()
    assert "404" in failed or "Page not found" in failed
    checks.append("v05_missing_direct_document")
    return {"source_hashes": len(sources), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    previous = subprocess.check_output(["git", "show", f"{evidence['baseline']}:{evidence['inherited_source']['path']}"], cwd=ROOT, text=True)
    assert json.loads(previous)["publication"]["doi"] == evidence["inherited_source"]["doi"]
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        result = classify(evidence, case["claim"], case["value"])
        assert result == case["expected"], case["id"]
        results[case["id"]] = result
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "actual_station_rows_accessed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
