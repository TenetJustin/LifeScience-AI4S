#!/usr/bin/env python3
"""Retrieve fixed publisher metadata and documentation for HEST and TreeOfLife-10M."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

HF = "https://huggingface.co"
API = HF + "/api/datasets/"
HEST = "MahmoodLab/hest"
HEST_BENCH = "MahmoodLab/hest-bench"
TREE = "imageomics/TreeOfLife-10M"
HEST_DOC = "3ddb5eaf5bd2a8133e0c0e8015816489a3d99dc3"
HEST_SHA = "7e8d5a0b0aace41d8c8ec0f6ecea80e4ad2a61ec"
TREE_CITED_SHA = "ffa2a318a1396f2f9e456ba171d3b5b5d8b4f051"
TREE_TRAINING_SHA = "69ca82e7481dcae0764f7c5452ea32b3a41cf620"
SOURCES = {
    "HEST-01": API + HEST,
    "HEST-02": API + HEST + "/refs",
    "HEST-03": f"{HF}/datasets/{HEST}/raw/{HEST_SHA}/README.md",
    "HEST-04": f"https://raw.githubusercontent.com/mahmoodlab/HEST/{HEST_DOC}/README.md",
    "HEST-05": API + HEST_BENCH,
    "HEST-06": API + HEST_BENCH + "/refs",
    "HEST-07": (
        "https://proceedings.neurips.cc/paper_files/paper/2024/hash/"
        "60a899cc31f763be0bde781a75e04458-Abstract-Datasets_and_Benchmarks_Track.html"
    ),
    "TOL-01": API + TREE,
    "TOL-02": API + TREE + "/refs",
    "TOL-03": API + TREE + "/revision/" + TREE_CITED_SHA,
    "TOL-04": API + TREE + "/revision/" + TREE_TRAINING_SHA,
    "TOL-05": f"{HF}/datasets/{TREE}/raw/{TREE_CITED_SHA}/README.md",
    "TOL-06": "https://api.datacite.org/dois/10.57967/hf/7542",
}
ANCHORS = {
    "HEST-04": {
        "paired_scientific_observations": "1,276 paired Spatial Transcriptomics samples",
        "documented_1_3_0": "added to HEST (v1.3.0)",
        "separate_benchmark": "A new benchmark to assess the predictive performance",
        "stated_rights": "Attribution-NonCommercial-ShareAlike 4.0 International license",
        "benchmark_performance_measure": "Model performance is measured with Pearson correlation",
    },
    "HEST-07": {"original_publication_count": "a collection of 1,229 spatial transcriptomic profiles"},
    "TOL-05": {
        "taxonomy_paired_with_images": "images of biological organisms paired with their associated taxonomic labels",
        "original_training_revision": TREE_TRAINING_SHA,
        "compiled_collection_waiver": "This dataset (the compilation) has been marked as dedicated to the public domain",
        "images_variable_rights": "images may be licensed under different terms",
        "license_manifest": "`licenses.csv`: File with license, source, and copyright holder",
        "inat21_not_reproduced": "catalogued, but not reproduced, here",
        "training_small_not_disjoint": "`train_small` is a duplicated subset of `train`",
    },
}


def parse_repository(ident, body):
    data = json.loads(body)
    paths = [item["rfilename"] for item in data.get("siblings", [])]
    fields = {key: data.get(key) for key in ("id", "sha", "private", "gated", "lastModified")}
    fields["card_license"] = (data.get("cardData") or {}).get("license") or (data.get("cardData") or {}).get("License")
    if ident == "HEST-01":
        fields["listed_version_indexes"] = [path for path in paths if path.startswith("HEST_v") and path.endswith(".csv")]
        fields["listed_observation_metadata_count"] = sum(
            path.startswith("metadata/") and path.endswith(".json") for path in paths
        )
    if ident == "HEST-05":
        splits = [path for path in paths if "/splits/" in path and path.endswith(".csv")]
        fields["split_names"] = splits
        fields["score_named_paths"] = [
            path for path in paths if any(term in path.casefold() for term in ("score", "result", "leaderboard"))
        ]
    if ident == "TOL-03":
        fields["catalogue_paths"] = [
            path for path in paths if path in {"metadata/catalog.csv", "metadata/licenses.csv",
                                               "metadata/species_level_taxonomy_chains.csv"}
        ]
    return fields


def parse(ident, body):
    if ident in ANCHORS:
        text = body.decode("utf-8")
        return {"locators_found": {name: anchor in text for name, anchor in ANCHORS[ident].items()}}
    if ident in {"HEST-01", "HEST-05", "TOL-01", "TOL-03", "TOL-04"}:
        return parse_repository(ident, body)
    if ident in {"HEST-06", "TOL-02"}:
        refs = json.loads(body)
        return {"maintainer_tags": refs["tags"], "maintainer_branches": refs["branches"]}
    if ident == "TOL-06":
        record = json.loads(body)["data"]["attributes"]
        return {key: record[key] for key in ("doi", "version", "url", "rightsList", "types")}
    return {}


def capture(ident, url):
    receipt = {
        "method": "GET", "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, headers={"User-Agent": "LifeScience-AI4S public asset metadata audit"})
    limit = 1024 * 1024
    try:
        with urlopen(request, timeout=17) as response:
            receipt.update(status=response.status, resolved_url=response.url)
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("Metadata response exceeded the permitted size")
        receipt.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **parse(ident, body))
    except HTTPError as error:
        receipt.update(status=error.code, error=str(error))
    except (URLError, OSError, KeyError, TypeError, ValueError) as error:
        receipt["error"] = str(error)
    return ident, receipt


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        calls = [pool.submit(capture, ident, url) for ident, url in SOURCES.items()]
        records = dict(call.result() for call in calls)
    print(json.dumps(records, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
