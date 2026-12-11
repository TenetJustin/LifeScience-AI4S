"""Replay the public documentation for the Nearing et al. flood forecasting case."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(name):
    return json.loads((HERE / name).read_text())


def clean(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def classify(evidence, claim, value):
    roles = evidence["task_roles"]
    heldout = roles["heldout"]
    archive = evidence["archive"]
    result = roles["measured_result"]
    if claim == "targets":
        return "confirmed_role" if value == roles["target_and_evaluation_reference"]["id"] else "role_mismatch"
    if claim == "model_input":
        return "confirmed_role" if value in roles["input_families"] else "role_mismatch"
    if claim == "observation_reference":
        assert value == roles["comparator"]["id"]
        return "role_mismatch"
    if claim == "comparison_model":
        return "confirmed_role" if value == roles["comparator"]["id"] else "role_mismatch"
    if claim == "grouped_oos":
        group, folds = value
        return "confirmed_scope" if heldout["additional_spatial_folds"].get(group) == folds else "scope_mismatch"
    if claim == "main_f1":
        keys = ("return_period_years", "ai_lead_days", "comparison_lead_days", "n", "p")
        return "confirmed_scope" if value == [result[key] for key in keys] else "scope_mismatch"
    if claim == "grouped_f1":
        assert roles["grouped_result"]["source"] != result["source"]
        return "scope_mismatch"
    if claim == "cleaned_training_gauge_count":
        assert value in (heldout["gauge_count_methods"], heldout["gauge_count_ext_data_6_caption"])
        assert not heldout["training_gauge_count_reconciled"]
        return "unresolved_conflict"
    if claim == "archive_version":
        return "confirmed_scope" if value == archive["release_doi"] else "wrong_object"
    required = {
        "third_party_replication": heldout["independent_replication_verified"],
        "equivalent": result["equivalence_test_reported"],
        "input_license": archive["input_redistribution_rights_disclosed"],
    }
    assert not required[claim], claim
    return "unverified"


def source_replay(evidence, cache):
    raw = {}
    for receipt in evidence["sources"]:
        document = (cache / receipt["cache_name"]).read_bytes()
        assert len(document) == receipt["bytes"], receipt["id"]
        assert sha256(document).hexdigest() == receipt["sha256"], receipt["id"]
        raw[receipt["id"]] = document.decode()

    publisher = raw["publisher"]
    sections = {
        "main": clean(publisher.split('id="Sec4"', 1)[1].split('id="Sec5"', 1)[0]),
        "model": clean(publisher.split('id="Sec9"', 1)[1].split('id="Sec10"', 1)[0]),
        "input": clean(publisher.split('id="Sec10"', 1)[1].split('id="Sec11"', 1)[0]),
        "target": clean(publisher.split('id="Sec11"', 1)[1].split('id="Sec12"', 1)[0]),
        "experiment": clean(publisher.split('id="Sec12"', 1)[1].split('id="Sec13"', 1)[0]),
        "baseline": clean(publisher.split('id="Sec13"', 1)[1].split('id="Sec14"', 1)[0]),
        "metrics": clean(publisher.split('id="Sec14"', 1)[1].split('id="data-availability"', 1)[0]),
        "availability": clean(publisher.split('id="data-availability"', 1)[1].split('id="references"', 1)[0]),
        "full": clean(publisher),
    }
    markers = {
        "output_prediction": ("model", "area-normalized streamflow discharge"),
        "hres_model_input": ("input", "High Resolution (HRES) atmospheric model"),
        "era5_land_reanalysis_input": ("input", "ECMWF ERA5-Land reanalysis"),
        "cpc_precipitation_input": ("input", "CPC) Global Unified Gauge-Based Analysis of Daily Precipitation"),
        "imerg_precipitation_input": ("input", "Retrievals for GPM (IMERG) early run"),
        "measured_reference": ("target", "Training and test targets came from the Global Runoff Data Center (GRDC)"),
        "methods_gauge_count": ("target", "This left us with 5,680 gauges"),
        "author_one_year_isolation": ("experiment", "no training data from any gauge was used from within 1 year"),
        "main_random_spatial_folds": ("experiment", "randomized (without replacement) k -fold cross-validation with k = 10"),
        "continent_holdout": ("experiment", "cross-validation splits across continents ( k = 6)"),
        "climate_holdout": ("experiment", "cross-validation splits across climate zones ( k = 13)"),
        "hydrological_holdout": ("experiment", "groups of hydrologically separated watersheds ( k = 8)"),
        "hydrological_group_semantics": ("experiment", "no terminal watershed contributed any gauges simultaneously"),
        "baseline_scope": ("baseline", "GloFAS was not tested completely out-of-sample"),
        "measured_reference_for_both": ("metrics", "all models were compared against actual streamflow observations"),
        "grouped_metric_selected_result": ("metrics", "better in ungauged basins than GloFAS is in gauged basins on the (closely related) NSE metrics"),
        "main_f1_five_vs_zero": ("main", "Compared with GloFAS nowcasts (0-day lead time)"),
        "main_f1_pvalue_and_denominator": ("main", "2-year (no statistical difference; N = 2,162, P = 0.98, d = 2 × 10"),
        "extended_caption_gauge_count": ("full", "Some of the 5,860 training gauges were excluded"),
        "grouped_evaluation_all_population": ("full", "all 4,089 evaluation gauges"),
        "grouped_evaluation_window": ("full", "Metrics are calculated on the time period 2014-2021"),
        "grouped_evaluation_subset": ("full", "the 1,144 gauges where GloFAS is calibrated"),
        "archive_link": ("availability", evidence["archive"]["release_doi"]),
        "redistribution_obstacle": ("availability", "we lack the distribution license for the input data products"),
    }
    checks = []
    for name, (section, marker) in markers.items():
        assert marker.casefold() in sections[section].casefold(), name
        checks.append(name)

    article = evidence["article"]
    archive = evidence["archive"]
    citation = json.loads(raw["article_registry"])["message"]
    zenodo = json.loads(raw["archive"])
    datacite = json.loads(raw["archive_registry"])["data"]["attributes"]
    registry_checks = {
        "nature_citation_identity": citation["DOI"] == article["doi"] and citation["title"] == [article["title"]],
        "nature_citation_published": citation["published"]["date-parts"] == [[2024, 3, 20]] and citation["page"] == article["pages"],
        "archive_release_identity": zenodo["doi"] == datacite["doi"] == archive["release_doi"],
        "archive_concept_identity": zenodo["conceptdoi"] == archive["concept_doi"] and any(
            item["relatedIdentifier"] == archive["concept_doi"] and item["relationType"] == "IsVersionOf"
            for item in datacite["relatedIdentifiers"]
        ),
        "archive_article_identity": any(
            item["relatedIdentifier"] == article["doi"] and item["relationType"] == "IsCitedBy"
            for item in datacite["relatedIdentifiers"]
        ),
        "archive_license_and_blank_version_label": zenodo["metadata"]["license"]["id"] == archive["license"]
        and datacite["rightsList"][0]["rightsIdentifier"] == archive["license"]
        and datacite["version"] == zenodo["metadata"].get("version") is None,
        "archive_publication_date": zenodo["metadata"]["publication_date"] == archive["publication_date"],
    }
    for key, value in registry_checks.items():
        assert value, key
        checks.append(key)

    return {"verified_source_byte_hashes": len(raw), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = load("evidence.json")
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in plan
    assert all(receipt["status"] == 200 for receipt in evidence["sources"])
    results = {}
    for fixture in load("fixtures.json"):
        result = classify(evidence, fixture["claim"], fixture["value"])
        assert result == fixture["expected"], fixture["id"]
        results[fixture["id"]] = result
    outcome = {
        "baseline": evidence["baseline"],
        "task": evidence["task"],
        "fixture_results": results,
        "source_receipts": len(evidence["sources"]),
        "source_snapshot": source_replay(evidence, args.source_cache) if args.source_cache else None,
        "scientific_rerun_performed": False,
    }
    print(json.dumps(outcome, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
