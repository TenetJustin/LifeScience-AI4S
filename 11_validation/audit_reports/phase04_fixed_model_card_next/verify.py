"""Replay the bounded TerraMind evidence record without any network requests."""

import argparse
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROW = "TerraMindv1-B 82.42 69.52 40.51 90.62 59.72 37.87 55.80 60.61 28.12 58.35 3.94"


def load(name):
    return json.loads((HERE / name).read_text())


def normalize(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def classify(fact, claim, value):
    model = fact["model"]
    dataset = fact["dataset"]
    evaluation = fact["evaluation"]
    training = fact["training"]
    if claim == "publisher_model_card":
        return "confirmed_scope" if value == model["revision"] else "insufficient_revision"
    if claim == "publisher_training_source_family":
        return "author_declaration" if value == dataset["id"].split("/")[1] else "scope_mismatch"
    if claim == "author_metric":
        scoped = [evaluation["variant"], evaluation["used"], evaluation["mean_miou"]]
        return "confirmed_scope" if value == scoped else "scope_mismatch"
    if claim == "declared_model_license":
        return "confirmed_scope" if value == model["declared_license"] else "scope_mismatch"
    if claim == "declared_dataset_license":
        return "confirmed_scope" if value == dataset["declared_license"] else "scope_mismatch"
    if claim == "dataset_release_doi":
        assert value == fact["dataset_description"]["preprint_doi"]
        assert fact["dataset_description"]["doi_object"] == "Preprint"
        return "object_mismatch"
    unresolved = {
        "exact_training_revision": training["dataset_revision_link"],
        "exact_checkpoint_bytes": training["weights_checksum"],
        "independent_replication": evaluation["independent_replication_verified"],
        "train_eval_disjoint": evaluation["train_eval_overlap_status"],
        "source_component_rights": training["component_rights_verified"],
    }
    assert not unresolved[claim], claim
    return "unverified"


def replay_sources(receipts, fact, cache):
    by_id = {}
    for receipt in receipts:
        path = cache / receipt["cache_name"]
        raw = path.read_bytes()
        assert len(raw) == receipt["bytes"], receipt["id"]
        assert sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        by_id[receipt["id"]] = path

    checks = []

    def document(key):
        return by_id[key].read_text()

    def check(key, condition):
        assert condition, key
        checks.append(key)

    for key, registry, card in (
        ("model", "model_registry", "model_card"),
        ("dataset", "dataset_registry", "dataset_card"),
    ):
        expected = fact[key]
        current = json.loads(document(registry))
        check(f"{key}_identity", current["id"] == expected["id"])
        check(f"{key}_revision", current["sha"] == expected["revision"])
        check(f"{key}_time", current["lastModified"] == expected["registry_last_modified"])
        check(f"{key}_license_metadata", current["cardData"]["license"] == expected["declared_license"])
        check(f"{key}_license_card", f"license: {expected['declared_license']}" in document(card))

    declaration = json.loads(document("model_registry"))["cardData"]["datasets"]
    check("declared_training_dataset_family", declaration == [fact["dataset"]["id"]])
    check("training_token_sample_declaration", "500B tokens from 9M spatiotemporally aligned multimodal samples" in normalize(document("model_card")))
    check("publisher_benchmark_name", "PANGAEA benchmark" in normalize(document("model_card")))
    for name, marker in (
        ("dataset_temporal_fix", "We fixed a temporal alignment issue in the Sentinel-1 GRD data"),
        ("dataset_validation_revisions", "increased the number of validation shards"),
        ("dataset_radiometric_fix", "Fixed a radiometric offset in reprocessed pre-2022 Sentinel-2 data"),
    ):
        check(name, marker.lower() in " ".join(document("dataset_card").split()).lower())
    check("official_proceedings_title", "TerraMind: Large-Scale Generative Multimodality for Earth Observation" in normalize(document("proceedings_page")))
    check("official_proceedings_pages", "7383-7394" in document("proceedings_page"))
    pdf_text = subprocess.check_output(["pdftotext", "-layout", by_id["proceedings_paper"], "-"], text=True)
    page = pdf_text.split("\f")[fact["paper"]["paper_pdf_page"] - 1]
    check("official_table_6_row", ROW in " ".join(page.split()))
    check("official_table_6_scope", "we exclude the xView2 and BioMassters task" in " ".join(page.split()))
    preprint = normalize(document("preprint_v5"))
    check("preprint_fixed_table_6_row", ROW in preprint)
    check("preprint_fixed_table_6_scope", "nine of the eleven datasets" in preprint)
    check("preprint_version_history", "17 Jun 2026" in document("preprint_history"))
    for role, doi_id in (("paper", "paper_doi"), ("dataset_description", "dataset_paper_doi")):
        data = json.loads(document(doi_id))["data"]["attributes"]
        expected = fact[role]
        check(f"{role}_doi", data["doi"].lower() == expected["preprint_doi"].lower())
        check(f"{role}_version", str(data["version"]) == expected["preprint_version"])
        check(f"{role}_preprint_type", data["types"]["resourceTypeGeneral"] == "Preprint")
    return {"verified_source_byte_hashes": len(by_id), "source_checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = load("evidence.json")
    baseline = evidence["baseline"]
    plan = subprocess.check_output(["git", "show", f"{baseline}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.12 | 搜集代表性模型的论文、模型卡及训练数据说明 |" in plan
    fact = evidence["facts"]
    model_time = datetime.fromisoformat(fact["model"]["registry_last_modified"].replace("Z", "+00:00"))
    dataset_time = datetime.fromisoformat(fact["dataset"]["registry_last_modified"].replace("Z", "+00:00"))
    assert dataset_time > model_time
    assert all(receipt["status"] == 200 for receipt in evidence["sources"])
    outcomes = {}
    for case in load("fixtures.json"):
        result = classify(fact, case["claim"], case["value"])
        assert result == case["expected"], case["id"]
        outcomes[case["id"]] = result
    output = {
        "baseline": baseline,
        "task": evidence["task"],
        "source_receipts": len(evidence["sources"]),
        "fixture_result": outcomes,
        "recorded_dataset_snapshot_newer_than_model_registry_time": True,
        "source_snapshot": replay_sources(evidence["sources"], fact, args.source_cache) if args.source_cache else None,
        "scientific_validation_performed": False,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
