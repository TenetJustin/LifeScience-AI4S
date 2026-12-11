"""Replay HP-LSP documented version, reference ROI and denominator boundaries."""

import argparse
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
    coverage = evidence["coverage"]
    scope = evidence["roles"]
    if claim == "version":
        resource, version = value
        return "confirmed_scope" if evidence["versioned_inputs"][resource]["version"] == version else "scope_mismatch"
    if claim == "scope":
        exact = [coverage["matched_pixels"], coverage["matched_sites"], *coverage["evaluation_years"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "roi_independence":
        assert scope["reference_spatial_support"] == "separately defined matching ROI, different from fusion grid"
        return "confirmed_scope"
    if claim == "reported_r2_rmse":
        metrics = scope["comparison_metric_values"]
        exact = [metrics["r2_floor"], metrics["rmse_days_ceiling"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "exact_fixed_release_year":
        assert not evidence["archive"]["publication_year_reconciled"]
        return "unresolved_metadata"
    pending = {
        "site_year_independence": scope["full_station_or_year_holdout_verified"],
        "exact_n_by_phase": coverage["valid_pair_count_by_year_and_phase"],
        "ground_event_direct": scope["independent_field_plant_event_observation_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def replay(evidence, directory):
    files = {}
    for receipt in evidence["sources"]:
        file = directory / receipt["cache_name"]
        data = file.read_bytes()
        assert len(data) == receipt["bytes"] and sha256(data).hexdigest() == receipt["sha256"], receipt["id"]
        files[receipt["id"]] = file

    def text(key):
        return plain(files[key].read_text())

    paper = text("journal_article")
    caption = text("figure_5_caption")
    guide = subprocess.check_output(["pdftotext", "-layout", files["archive_user_guide"], "-"], text=True)
    guide = " ".join(guide.split())
    checks = []
    markers = {
        "paper_product_grid_and_coverage": (paper, "30 m HP-LSP dataset"),
        "archive_accession_in_paper": (paper, "10.3334/ORNLDAAC/2248"),
        "paper_matched_pixels_sites": (paper, "125 HLS pixels that were linked with 116 out of 146 PhenoCam sites"),
        "paper_thirty_unmatched": (paper, "30 out of 146 PhenoCam sites were hard to match"),
        "paper_matched_roi_defined": (paper, "PhenoCam ROIs selected for the validation were manually defined"),
        "paper_roi_not_fusion_grid": (paper, "not a circulation of repeatedly using the PhenoCam grid in the fusion process"),
        "paper_fig5_match_scope": (paper, "125 HLS pixel samples and 116 PhenoCam sites"),
        "paper_fig5_statistics": (paper, "R 2 ≥ 0.95, MAD ≤ 5 days, RMSE ≤ 8 days, and MSB ≤ 2 days"),
        "paper_derived_reference": (paper, "obtained from the corresponding ROI-based PhenoCam GCC time series"),
        "figure_5_phase_scope": (caption, "four key phenological transition dates (greenup, maturity, senescence, and dormancy onsets) in 2019 and 2020"),
        "archive_guide_revision": (guide, "Documentation Revision Date: 2023-09-27"),
        "archive_guide_product_version": (guide, "Dataset Version: 1"),
        "archive_guide_hls_1_4": (guide, "https://hls.gsfc.nasa.gov/data/v1.4"),
        "archive_guide_phenocam_2_0": (guide, "PhenoCam dataset version v2.0"),
        "archive_guide_footprint": (guide, "reference of land surface phenology (LSP) at 30-m pixels for 78 regions"),
        "archive_guide_derived_synthetic": (guide, "3-day synthetic gap-free EVI2"),
        "alternate_document_unavailable": (text("unavailable_alternate_guide"), "Page not found"),
    }
    for key, (document, phrase) in markers.items():
        assert phrase.casefold() in document.casefold(), key
        checks.append(key)

    article = evidence["paper"]
    cite = json.loads(files["journal_registration"].read_text())["message"]
    archived = evidence["archive"]
    data_doi = json.loads(files["archive_registration"].read_text())["data"]["attributes"]
    assert cite["DOI"] == article["doi"] and cite["article-number"] == article["article"]
    assert cite["published"]["date-parts"] == [[2023, 10, 11]]
    assert data_doi["doi"] == archived["doi"] and data_doi["version"] == archived["version"]
    issued = next(item["date"] for item in data_doi["dates"] if item["dateType"] == "Issued")
    assert [data_doi["publicationYear"], issued] == [archived["registry_publication_year"], archived["registry_issued"]]
    collected = next(item["date"] for item in data_doi["dates"] if item["dateType"] == "Collected")
    assert collected == "/".join(archived["official_observation_span"])
    checks += ["fixed_article_identity", "fixed_article_date", "fixed_archive_doi_and_version",
               "registrar_release_year_fields", "archive_observation_years"]
    return {"verified_hashes": len(files), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    previous = subprocess.check_output(["git", "show", f"{evidence['baseline']}:{evidence['previous_scope']}"], cwd=ROOT, text=True)
    assert all(name in previous for name in ("HF003", "MCD12Q2"))
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        actual = classify(evidence, case["claim"], case["value"])
        assert actual == case["expected"], case["id"]
        results[case["id"]] = actual
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "observation_payload_and_model_recomputed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
