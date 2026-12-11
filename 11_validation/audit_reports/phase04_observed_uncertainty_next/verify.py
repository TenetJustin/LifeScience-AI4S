"""Replay GLEAM v3 published evidence and guarded metric scopes."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NS = {"t": "http://docs.oasis-open.org/ns/oasis-exchange/table"}


def xml_text(node):
    return " ".join("".join(node.itertext()).split())


def classify(evidence, claim, value):
    stats = evidence["metrics"]
    normal = stats["normal_t2"]
    anomaly = stats["anomaly_t3"]
    evaporation = stats["evaporation_t4"]
    if claim == "ground_reference":
        return "confirmed_role" if value in {"ground_soil_moisture", "tower_flux"} else "role_mismatch"
    if claim in {"v3a_surface", "v3a_deep"}:
        scope, *result = value
        layer = "w(1)" if claim == "v3a_surface" else "w(2)"
        exact = normal[f"v3a_{scope}"][layer]
        return "confirmed_scope" if result == exact else "scope_mismatch"
    if claim == "anomaly":
        config, *result = value
        if config == "v3c" and not anomaly["v3c_evaluated"]:
            return "not_evaluated"
        exact = [*anomaly["common_time"], *anomaly["v3a_common"]["w(1)"]]
        return "confirmed_scope" if config == "v3a" and result == exact else "scope_mismatch"
    if claim == "evap_ubrmsd":
        exact = [evaporation["common_n"], evaporation["common_ubrmsd"]]
        return "confirmed_scope" if value == exact else "scope_mismatch"
    pending = {
        "unique_sites": normal["unique_locations_of_all_sensors_verified"],
        "member_independence": evidence["reference_roles"]["exact_observation_membership_disjointness_verified"],
        "current_archive": evidence["archive"]["v3_current_asset_identity_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def read_table(root, table_id):
    tab = root.find(f'.//table-wrap[@id="Ch1.T{table_id}"]')
    rows = [[xml_text(cell) for cell in row] for row in tab.findall(".//t:tbody/t:row", NS)]
    return tab, rows


def replay(evidence, directory):
    sources = {}
    for receipt in evidence["sources"]:
        raw = (directory / receipt["cache_name"]).read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        sources[receipt["id"]] = raw.decode()
    abstract = " ".join(unescape(re.sub(r"<[^>]+>", " ", sources["publisher_abstract"])).split())
    root = ElementTree.fromstring(sources["publisher_xml"])
    validation = xml_text(root.find('.//sec[@id="Ch1.S3.SS2"]'))
    soil = xml_text(root.find('.//sec[@id="Ch1.S4.SS1.SSS1"]'))
    evap = xml_text(root.find('.//sec[@id="Ch1.S4.SS2.SSS1"]'))
    assimilation = xml_text(root.find('.//sec[@id="Ch1.S2.SS2.SSS2"]'))
    markers = {
        "v3a_period": (abstract, "36-year data set spanning 1980–2015"),
        "v3b_period": (abstract, "v3b data set (spanning 2003–2015)"),
        "v3c_period": (abstract, "v3c data set (spanning 2011–2015)"),
        "abstract_granularity": (abstract, "91 eddy-covariance towers and 2325 soil moisture sensors"),
        "assimilation_role": (assimilation, "soil moisture anomalies are assimilated instead"),
        "instrument_validation_ismn": (validation, "International Soil Moisture Network"),
        "tower_validation_fluxnet": (validation, "FLUXNET 2015 synthesis data set"),
        "eddy_reference_limitation": (validation, "lack of closure in the energy balance at eddy-covariance sites"),
        "nested_layer_depths": (validation, "first (0–10 cm, 1119 sensors) and second (10–100 cm, 1216 sensors)"),
        "normal_metric_common_period": (soil, "a common set of soil moisture sites and an overlapping period"),
        "anomaly_minimum_reference": (soil, "at least 5 years of data were used"),
        "anomaly_missing_v3c": (soil, "no anomaly based evaluation for the v3c data set"),
        "evaporation_common_controls": (evap, "common sample of sites"),
        "project_access_error": (sources["project_access"], "reset reason: protocol error"),
    }
    checks = []
    for key, (doc, phrase) in markers.items():
        assert phrase.casefold() in doc.casefold(), key
        checks.append(key)
    table2, t2 = read_table(root, 2)
    table3, t3 = read_table(root, 3)
    table4, t4 = read_table(root, 4)
    m = evidence["metrics"]
    for layer, row in zip(("w(1)", "w(2)"), t2[:2]):
        assert row[1] == layer
        for scope, n_col, r_col in (("complete", 3, 5), ("common", 7, 9)):
            a, b = row[r_col].replace(")", "").split(" (")
            assert [int(row[n_col]), a, b] == m["normal_t2"][f"v3a_{scope}"][layer]
        checks.append(f"table_2_{layer}_complete_and_overlap")
    assert "number of sites included" in xml_text(table2.find("caption"))
    checks.append("table_2_caption_sample_label")
    for layer, row in zip(("w(1)", "w(2)"), t3[:2]):
        assert [int(row[6]), row[7].split()[0]] == m["anomaly_t3"]["v3a_common"][layer]
    assert all(row[0] != "v3c" for row in t3) and "2004–2015" in xml_text(table3.find("caption"))
    checks += ["table_3_common_anomalies", "table_3_no_v3c", "table_3_overlap_dates"]
    for row in t4:
        version = row[0]
        assert int(row[2]) == m["evaporation_t4"]["complete_n"][version]
        assert int(row[6]) == m["evaporation_t4"]["common_n"]
        assert row[7].split()[0] == m["evaporation_t4"]["common_ubrmsd"]
        assert row[8].split()[0] == m["evaporation_t4"]["common_r"][version]
        checks.append(f"table_4_{version}_sample_and_error")
    assert "2011–2015" in xml_text(table4.find("caption"))
    checks.append("table_4_overlap_dates")
    registry = json.loads(sources["journal_registry"])["message"]
    article = evidence["publication"]
    assert registry["DOI"] == article["doi"] and registry["page"] == article["pages"]
    assert registry["published"]["date-parts"] == [[2017, 5, 17]]
    assert registry["relation"]["has-preprint"][0]["id"] == article["preprint"]
    checks += ["journal_doi_and_pages", "journal_publication_date", "separate_preprint_identifier"]
    return {"verified_hashes": len(sources), "document_checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.13 | 提取模型任务、输入输出、训练数据及评测数据 |" in plan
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
