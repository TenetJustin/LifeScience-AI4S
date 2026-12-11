"""Replay the GLORYS12 documentation on reference-data roles and evaluation scope."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def normalize(text):
    return " ".join(text.split())


def plain_html(text):
    return normalize(unescape(re.sub(r"<[^>]+>", " ", text)))


def classify(evidence, claim, value):
    roles = evidence["roles"]
    product = evidence["product"]
    metrics = evidence["metrics"]
    if claim == "assimilated_input":
        role = roles[value]
        return "confirmed_scope" if isinstance(role, str) and role.startswith("assimilated ") else "role_mismatch"
    if claim == "current_reference":
        drifter = roles["drifter_current"]
        supported = ["drifter_current", drifter["support_depth_m"], drifter["paper_mode"]]
        return "confirmed_scope" if value == supported else "scope_mismatch"
    if claim == "float_derived_velocity":
        return "confirmed_scope" if value == roles["argo_drift"]["support_depth_m"] else "scope_mismatch"
    if claim == "analysis_rmsd":
        analysis = metrics["analysis"]
        supported = [analysis["quantity"], analysis["comparison"], *analysis["window"], analysis["rmsd_cm"]]
        return "confirmed_scope" if value == supported else "scope_mismatch"
    if claim == "quality_document_issue":
        return "confirmed_scope" if value == product["quality_document_issue"] else "scope_mismatch"
    pending = {
        "argo_sources_disjoint": roles["argo_drift"]["profile_delivered_data_disjointness_verified"],
        "paper_bytes_equal_current": product["historical_product_bytes_match_current_asset"],
        "operational_skill": metrics["operations_forecast_skill_verified"],
        "independent_reproduction": metrics["independent_reproduction_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def replay(evidence, directory):
    sources = {}
    for rec in evidence["sources"]:
        cached = directory / rec["cache_name"]
        raw = cached.read_bytes()
        assert len(raw) == rec["bytes"] and sha256(raw).hexdigest() == rec["sha256"], rec["id"]
        sources[rec["id"]] = cached
    paper = plain_html(sources["publisher"].read_text())
    catalog = plain_html(sources["product_catalog"].read_text())
    quality = subprocess.check_output(["pdftotext", "-layout", sources["quality_document"], "-"], text=True)
    quality_pages = [normalize(page) for page in quality.split("\f")]
    product = evidence["product"]
    rmse = evidence["metrics"]["analysis"]
    checks = []
    markers = {
        "assimilated_quantities": (paper, "Along track altimeter sea level anomaly, satellite sea surface temperature and sea ice concentration, as well as in situ temperature and salinity vertical profiles are jointly assimilated"),
        "distinct_innovation_and_residual": (paper, "observation minus background model first trajectory (called “innovation”) and observation minus “best” second model trajectory or analysis (called “residual”)"),
        "reference_drifter_unassimilated": (paper, "we use velocity observations from surface drifters (that are not assimilated)"),
        "reference_drifter_qualitative": (paper, "to assess the level of performance of GLORYS12 qualitatively"),
        "drifter_window_and_depth": (paper, "mean zonal velocity at 15 m over the 2003–2016 period"),
        "argo_drift_window_and_depth": (paper, "mean zonal velocity at 900 m over the 2003–2016 period"),
        "argo_drift_derived_observation": (paper, "estimated velocities derived from Argo profiling floats"),
        "reference_sea_level_scope": (paper, "along-track altimetric observations from various missions are assimilated in GLORYS12 and G4"),
        "study_evaluation_window": (paper, "reanalysis GLORYS12 at 1/12° is presented here over the 1993–2016 period"),
        "product_label": (catalog, product["system_label"]),
        "catalog_forcing_versions": (catalog, "ECMWF ERA-Interim then ERA5 reanalyses for recent years"),
        "catalog_product_id": (catalog, f"Product ID {product['catalog_id']}"),
        "catalog_product_doi": (catalog, product["doi"]),
        "quality_document_issue": (quality_pages[0], f"Issue: {product['quality_document_issue']}"),
        "quality_document_revision_date": (quality_pages[1], "1.7 26/06/2026 All Correction of typos"),
        "quality_document_earlier_era": (quality_pages[8], "Interim reanalysis until end of 2018 and ERA5 reanalysis thereafter"),
        "quality_document_era_switch": (quality_pages[8], "In early 2019, the atmospheric forcing flux in GLORYS12V1 reanalysis was changed from ERAinterim to ERA5"),
        "quality_document_sla_rmsd": (quality_pages[rmse["quality_document_page"] - 1],
                                      f'Sea level (cm) Period 1993-2016 1993-2005 2005-2016 Mean RMSD Mean RMSD Mean RMSD 0.003 {rmse["rmsd_cm"]}'),
        "quality_document_rmsd_analysis_only": (" ".join(quality_pages[:8]), "RMSD of the analysed sea level is about 5.5 cm"),
    }
    for key, (doc, needle) in markers.items():
        assert needle.casefold() in doc.casefold(), key
        checks.append(key)

    journal = json.loads(sources["paper_registry"].read_text())["message"]
    registration = json.loads(sources["product_registry"].read_text())["data"]["attributes"]
    article = evidence["paper"]
    assert journal["DOI"] == article["doi"] and journal["article-number"] == article["article"]
    assert journal["published"]["date-parts"] == [[2021, 7, 21]]
    assert registration["doi"] == product["doi"] and registration["types"]["resourceTypeGeneral"] == "Dataset"
    assert registration["version"] is product["registry_version_label"] is None
    checks += ["official_paper_identifier", "published_date", "archive_dataset_identifier", "registry_version_missing"]
    return {"source_hashes": len(sources), "document_checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.15 | 识别传统科学数据体系对 AI 需求的覆盖缺口 |" in plan
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        result = classify(evidence, case["claim"], case["value"])
        assert result == case["expected"], case["id"]
        results[case["id"]] = result
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "receipts": len(evidence["sources"]),
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "scientific_rerun_performed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
