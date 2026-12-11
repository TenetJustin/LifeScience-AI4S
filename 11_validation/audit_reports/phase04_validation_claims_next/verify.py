"""Replay the SMAP V2 paper metrics and guard component/edition scope."""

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


def classify(evidence, claim, value):
    layers = evidence["layers"]
    evaluated = evidence["evaluated"]
    metric = evidence["metric"]
    if claim == "score":
        layer, scale, reported = value
        return "confirmed_scope" if layers[layer][f"ubrmse_{scale}"] == reported else "scope_mismatch"
    if claim == "denom":
        layer, *counts = value
        keys = ("reference_pixels", "watersheds", "sparse_point_locations")
        return "confirmed_scope" if counts == [layers[layer][key] for key in keys] else "scope_mismatch"
    if claim == "scale_denom":
        layer, scale, n = value
        exact = evidence["table_2_core_counts"][layer][scale]["pixels"]
        return "confirmed_scope" if n == exact else "scope_mismatch"
    if claim == "root_total_reconciled":
        assert not evidence["table_2_core_counts"]["root_zone_abstract_vs_table_reconciled"]
        return "unresolved_conflict"
    if claim == "reference":
        return "confirmed_scope" if value == evaluated["reference"] else "role_mismatch"
    if claim == "metric":
        return "confirmed_scope" if value == metric["label"] else "scope_mismatch"
    if claim == "binding":
        return "confirmed_scope" if value == evaluated["component_data_citation"] else "scope_mismatch"
    if claim == "significant_improvement":
        if value == "surface" and metric["surface_9km_improvement_significant_at_five_percent"]:
            return "confirmed_scope"
        return "unverified"
    pending = {
        "another_release_skill": evaluated["transfer_to_v8_validated_by_this_study"],
        "blocked_holdout": evaluated["out_of_time_or_place_pooled_holdout_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def source_replay(evidence, directory):
    files = {}
    for source in evidence["sources"]:
        path = directory / source["cache_name"]
        raw = path.read_bytes()
        assert len(raw) == source["bytes"] and sha256(raw).hexdigest() == source["sha256"], source["id"]
        files[source["id"]] = path
    raw_paper = subprocess.check_output(["pdftotext", "-layout", files["institutional_published_copy"], "-"], text=True)
    pages = [normalized(page) for page in raw_paper.split("\f")]
    catalog = plain(files["nsidc_version8"].read_text())
    checks = []
    all_paper = " ".join(pages)
    markers = {
        "paper_scale_grid": (pages[0], "global, 9-km resolution estimates of surface (0–5 cm) and root-zone (0–100 cm)"),
        "paper_assimilation_observation_role": (pages[0], "assimilating SMAP L-band brightness temperature observations"),
        "paper_core_reference_units": (pages[0], "soil moisture measurements for 43 (17) ‘‘reference pixels’’ at 9- and 36-km gridcell scales located in 17 (7) distinct watersheds"),
        "paper_point_reference_units": (pages[0], "point-scale measurements of surface (root zone) soil moisture at 406 (311) locations"),
        "paper_metric_and_scores_9km": (pages[0], "0.038 m3 m23 (0.030 m3 m23) at the 9-km scale"),
        "paper_metric_and_scores_36km": (pages[0], "0.035 m3 m23 (0.026 m3 m23) at the 36-km scale"),
        "paper_model_only_benchmark": (pages[0], "0.042 m3 m23 (0.032 m3 m23)"),
        "paper_confined_significance": (pages[0], "improve (significantly at the 5% level for surface soil moisture)"),
        "paper_science_version": (pages[2], "Here, we use L4_SM version 2 data (Science Version"),
        "paper_time_scope": (all_paper, "ID: Vv2030) for the period from April 2015 to Novem-"),
        "paper_time_scope_end": (pages[2], "ber 2016. Specifically, we use 3-hourly, instantaneous"),
        "reference_independent_in_situ": (all_paper, "comparison with independent in situ measurements"),
        "paper_v2_analysis_component_doi": (all_paper, "10.5067/JJY2V0GJNFRZ"),
        "current_time_averaged_geophysical": (catalog, "a series of 3-hourly time average geophysical land surface fields"),
        "current_instantaneous_analysis": (catalog, "series of 3-hourly instantaneous (or snapshot) files"),
        "current_v8_analysis_doi": (catalog, "10.5067/02LGW4DGJYRX"),
    }
    for key, (document, marker) in markers.items():
        assert marker.casefold() in document.casefold(), key
        checks.append(key)
    table = evidence["table_2_core_counts"]
    scale_cells = ["surface", "root_zone"]
    for label, field in (("Number of different core sites", "sites"), ("Number of reference pixels", "pixels")):
        counts = " ".join(str(table[layer][scale][field]) for layer in scale_cells for scale in ("36km", "9km"))
        assert f"{label} {counts}" in all_paper
        checks.append(f"table_2_{field}_by_layer_and_scale")
    assert "403 ERROR" in files["publisher_direct_block"].read_text()
    assert "Error 404" in files["publisher_alternate_missing"].read_text()
    assert json.loads(files["nasa_archive_attempt"].read_text())["statusCode"] == 404
    checks += ["publisher_access_block", "publisher_alternate_missing", "nasa_historic_endpoint_missing"]
    citation = json.loads(files["journal_registration"].read_text())["message"]
    paper = evidence["journal"]
    assert citation["DOI"] == paper["doi"] and citation["page"] == paper["pages"]
    assert citation["published"]["date-parts"] == [[2017, 9, 28]]
    checks += ["formal_article_identity", "formal_publication_date"]
    for key, product in evidence["products"].items():
        registry = json.loads(files[key].read_text())["data"]["attributes"]
        assert registry["doi"] == product["doi"]
        assert any(f"{product['component']}, Version {product['version']}".casefold() in title["title"].casefold()
                   for title in registry["titles"])
        checks.append(f"{key}_registered_identity")
    return {"verified_hashes": len(files), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f'{evidence["baseline"]}:MASTER_PLAN.md'], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    results = {}
    for case in json.loads((HERE / "fixtures.json").read_text()):
        actual = classify(evidence, case["claim"], case["value"])
        assert actual == case["expected"], case["id"]
        results[case["id"]] = actual
    report = {"baseline": evidence["baseline"], "task": evidence["task"], "fixtures": results,
              "source_replay": source_replay(evidence, args.source_cache) if args.source_cache else None,
              "observations_and_models_requested": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
