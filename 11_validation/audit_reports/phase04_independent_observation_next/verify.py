"""Replay published eBird evaluation and BBS observation-versus-estimate boundaries."""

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
    internal = evidence["internal_evaluation"]
    ext = evidence["external_comparison"]
    archived = evidence["current_archives"]
    if claim == "study_input":
        exact = evidence["training_input"]["dataset_label"]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "heldout":
        exact = [evidence["training_input"]["random_heldout_fraction"], internal["spatially_balanced_samples_per_week"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "internal_auc":
        family, auc, domain = value
        row = internal[family]
        exact = [row["mean_of_weekly_median_auc"], row["analysis_domain"]]
        return "confirmed_scope" if [auc, domain] == exact else "scope_mismatch"
    if claim == "external_trend":
        exact = ["breeding", *ext["paper_reported_period"], ext["posterior_mean_annual_percent"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "current_archive":
        role, doi = value
        return "confirmed_scope" if archived[role]["doi"] == doi else "scope_mismatch"
    if claim == "historical_edition":
        assert not ext["historical_bbs_cutoff_reconciled"]
        return "unresolved_metadata"
    if claim == "current_archive_as_paper_input":
        assert not archived["current_archive_is_paper_data"]
        return "unsupported_scope"
    pending = {
        "site_group_disjoint": internal["loc_group_disjoint_verified"],
        "exact_week_n": internal["precise_per_week_record_counts_verified"],
        "member_overlap": ext["record_level_overlap_verification"],
    }
    assert not pending[claim], claim
    return "unverified"


def source_replay(evidence, directory):
    sources = {}
    for receipt in evidence["sources"]:
        path = directory / receipt["cache_name"]
        raw = path.read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        sources[receipt["id"]] = raw.decode()
    article = plain(sources["publisher_article_archive"])
    ebird = plain(sources["ebird_current_catalog"])
    checks = []
    markers = {
        "archive_identity": (article, "PMC7187145"),
        "erd2016_and_years": (article, "eBird Reference Dataset from 2016"),
        "erd2016_start_end": (article, "from 1 January 2004 to 31 December 2016"),
        "eligible_and_holdout": (article, "11.7 million checklists, of which a random 10% were withheld for model validation"),
        "weekly_support": (article, "2.8 km × 2.8 km × 1 week resolution using independent validation data"),
        "weekly_resampling": (article, "25 spatially balanced samples to evaluate all predictive performance statistics"),
        "aoo_validated_accuracy": (article, "AOO weekly median AUC scores were between 0.73 and 0.91 with mean 0.82"),
        "aoo_kappa": (article, "AOO weekly median Kappa scores were between 0.26 and 0.62 with mean 0.40"),
        "occurrence_conditioning": (article, "the assessment of the occurrence estimates is limited to those areas estimated to be occupied"),
        "occurrence_validated_accuracy": (article, "Occurrence weekly median AUC scores were between 0.57 and 0.91 with mean 0.72"),
        "occurrence_kappa": (article, "occurrence weekly median Kappa scores were between 0 and 0.61 with mean 0.28"),
        "external_source_independence_as_reported": (article, "independently collected and analyzed BBS data (Fig. 5"),
        "fig5_quant_scope": (article, "BBS range‐wide trend estimate for Wood Thrush from 2007 to 2016 has a posterior mean of −1.26% per yr"),
        "fig5_credible_interval": (article, "95% credible interval between −1.7259 and −0.7980"),
        "bbs_reference_different_end_year": (article, "results and analysis 1966–2015 , version 2.07. 2017"),
        "ebird_current_product_documentation": (ebird, "eBird Status and Trends"),
        "doi_candidate_not_found": (sources["unverified_erd2016_doi_candidate"], "Resource not found"),
    }
    for key, (doc, marker) in markers.items():
        assert marker.casefold() in doc.casefold(), key
        checks.append(key)
    citation = json.loads(sources["journal_registration"])["message"]
    original = evidence["original"]
    assert citation["DOI"] == original["doi"] and citation["article-number"] == original["article"]
    assert citation["published"]["date-parts"] == [[2020, 1, 8]]
    checks += ["journal_doi_and_article", "journal_publication_date"]
    for source, role, title_text in (
        ("current_bbs_observation_registry", "observed", "North American Breeding Bird Survey Dataset (1966 - 2024)"),
        ("current_bbs_analysis_registry", "analyzed", "Analysis Results 1966 - 2024"),
    ):
        doc = json.loads(sources[source])["data"]["attributes"]
        expected = evidence["current_archives"][role]
        assert doc["doi"] == expected["doi"] and doc["version"] is expected["version_label"] is None
        assert any(title_text.casefold() in item["title"].casefold() for item in doc["titles"])
        if role == "observed":
            assert any("avian point-count data" in item["description"] for item in doc["descriptions"])
            checks.append("official_bbs_point_count_unit")
        checks.append(f"{role}_present_release_identity")
    return {"verified_hashes": len(sources), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    prior = subprocess.check_output(["git", "show", f"{evidence['baseline']}:{evidence['prior_review']}"], cwd=ROOT, text=True)
    assert all(i in prior for i in ("10.5066/P13NU2PR", "10.5066/P14SNUV4"))
    results = {}
    for fixture in json.loads((HERE / "fixtures.json").read_text()):
        actual = classify(evidence, fixture["claim"], fixture["value"])
        assert actual == fixture["expected"], fixture["id"]
        results[fixture["id"]] = actual
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "source_replay": source_replay(evidence, args.source_cache) if args.source_cache else None,
              "scientific_model_or_records_rerun": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
