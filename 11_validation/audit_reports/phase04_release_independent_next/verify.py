"""Replay a FLUXCOM reference-role audit from fixed documents."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def clean(document):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", document)).split())


def decide(evidence, claim, value):
    gpp = evidence["published_results"]["seasonal_gpp"]
    annual = evidence["published_results"]["annual_anomalies"]
    later = evidence["followup"]
    if claim == "gpp_proxy":
        return "confirmed_role" if value == gpp["reference"] else "role_mismatch"
    if claim == "seasonal_result":
        exact = [gpp["r2_approx"], *gpp["period"], gpp["harmonized_grid_degrees"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "annual_result":
        exact = [annual["r2"], *annual["period"], annual["predictor_setup"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "later_release":
        exact = [later["input_product_version"], later["input_setup"], later["input_flux"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    if claim == "later_reference":
        exact = [later["additional_estimation_input"], later["comparison_derived_flux"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    concepts = {
        "gpp_absolute_truth": (gpp["gpp_absolute_truth"], "scope_mismatch"),
        "sif_iav": (gpp["sif_iav_conclusive"], "unsupported"),
        "anomaly_amplitude": (annual["agrees_in_magnitude"], "scope_mismatch"),
        "inversion_as_observed_nee": ("model-derived" not in evidence["controls"]["inversion"], "role_mismatch"),
        "external_replication": (later["unaffiliated_reproduction_verified"], "unverified"),
        "actual_download": (evidence["archive"]["release_downloaded"], "access_blocked"),
        "training_members": (evidence["training_publication"]["member_files_verified"], "unverified"),
        "later_is_formal_correction": (later["publisher_article_type"] != "Research article", "object_mismatch"),
    }
    known, answer = concepts[claim]
    assert known is False, claim
    return answer


def replay(evidence, directory):
    docs = {}
    for receipt in evidence["sources"]:
        raw = (directory / receipt["cache_name"]).read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        docs[receipt["id"]] = raw.decode()
    original = clean(docs["original"])
    training = clean(docs["training_publication"])
    later = clean(docs["later_comparison"])
    markers = {
        "original_site_role": (original, "estimates of carbon fluxes between the biosphere and the atmosphere"),
        "original_gpp_proxy": (original, "Seasonal variations in independent SIF estimates agree better with FLUXCOM GPP"),
        "original_gpp_scores": (original, "pixel-wise R 2 ∼0.75 ) than with GPP from DGVMs (mean global pixel-wise R 2 ∼0.6"),
        "original_grid_and_time": (original, "common 1 ∘ spatial resolution with monthly temporal resolution"),
        "original_seasonal_period": (original, "mean seasonal cycles for the period 2008–2010"),
        "sif_iav_unavailable": (original, "sensor degradation effects do not permit conclusive comparisons with respect to interannual variability"),
        "inversion_target_mismatch": (original, "FLUXCOM NEE is semantically different from inversion-based net carbon exchange"),
        "iav_comparison_scope": (original, "globally integrated annual land carbon exchange anomalies derived from atmospheric inversions for 2001–2010 ( R 2 =0.87"),
        "iav_underestimation": (original, "underestimate magnitude of IAV compared to inversions"),
        "archive_registration": (original, "last access: 27 February 2020, Boenisch, 2020) after registration"),
        "archive_file_id": (original, "FileID 260"),
        "archive_license": (original, "CC4.0 BY licence"),
        "training_original_doi": (training, evidence["training_publication"]["doi"]),
        "training_cross_validation": (training, "we performed a cross-validation experiment"),
        "training_weak_short_anomalies": (training, "8-day deviations from the mean seasonal cycle were not well predicted"),
        "later_version_and_flux": (later, "use version 1 (setup RS_V006) of the FLUXCOM net ecosystem exchange (NEE) product"),
        "later_fires": (later, "we add GFED fire CO 2 emissions to obtain an NBP estimate"),
        "later_research_article_type": (later, evidence["followup"]["publisher_article_type"]),
        "later_comparison_scope": (later, "mean seasonal cycle of the fluxes over the 2009 to 2018 period"),
        "later_smaller_and_earlier": (later, "shows a smaller amplitude and an earlier drop in emissions"),
        "portal_failure_body": (docs["publisher_data_portal"], "reset reason: connection timeout"),
        "project_failure_body": (docs["project_page"], "reset reason: connection timeout"),
    }
    checks = []
    for name, (doc, fragment) in markers.items():
        assert fragment.casefold() in doc.casefold(), name
        checks.append(name)

    a = json.loads(docs["original_registry"])["message"]
    b = json.loads(docs["later_registry"])["message"]
    assert a["DOI"] == evidence["article"]["doi"] and a["page"] == evidence["article"]["pages"]
    assert b["DOI"] == evidence["followup"]["doi"] and b["title"] != a["title"]
    assert a["published"]["date-parts"] == [[2020, 3, 16]] and b["published"]["date-parts"] == [[2025, 1, 30]]
    assert a["relation"]["has-preprint"][0]["id"] == evidence["article"]["preprint"]
    assert all(any(x.get("given") == "Martin" and x.get("family") == "Jung" for x in paper["author"]) for paper in (a, b))
    checks += ["original_registration", "later_distinct_article_registration", "article_dates",
               "original_preprint_identity", "shared_named_author"]
    return {"snapshot_hashes": len(docs), "document_checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in plan
    fixture_results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        result = decide(evidence, case["claim"], case["value"])
        assert result == case["expected"], case["id"]
        fixture_results[case["id"]] = result
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": fixture_results,
              "receipts": len(evidence["sources"]),
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "scientific_rerun_performed": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
