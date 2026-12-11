"""Take only official release, document, and versioned usage-note receipts."""

import hashlib
import json
import re
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


NEON = "https://data.neonscience.org/api/v0/"
DRYAD = "https://datadryad.org/api/v2/"
PRODUCT = "DP1.10055.001"
RELEASE = "RELEASE-2026"
SOURCES = {
    "neon_release": NEON + "releases/" + RELEASE,
    "neon_product": NEON + f"releases/{RELEASE}/products/{PRODUCT}",
    "neon_quick_start": NEON + "documents/quick-start-guides/NEON.QSG.DP1.10055.001v2",
    "neon_interface": (
        "https://raw.githubusercontent.com/NEONScience/neon-data-api/refs/heads/main/"
        "packages/docs-app-swagger/src/swagger.json"
    ),
    "dryad_dataset": DRYAD + "datasets/doi%3A10.5061%2Fdryad.x69p8czjq",
    "dryad_fixed_version": DRYAD + "versions/178529",
}


def exact_digest(raw):
    return hashlib.sha256(raw).hexdigest()


def quick_start(raw):
    text = subprocess.run(
        ["pdftotext", "-f", "1", "-l", "2", "-layout", "-", "-"], input=raw, capture_output=True, check=True,
    ).stdout.decode()
    linear = " ".join(text.split()).casefold()
    return {
        "doc_id": "NEON.QSG.DP1.10055.001v2",
        "phenophase_status_intensity_table_named": "phe_statusintensity: plant phenophase status and intensity data" in linear,
        "separate_column_definition_artifact_named": "variables: description and units for each column of data in data tables" in linear,
        "individual_link_key_named": "individualid" in linear,
    }


def product_spec(data):
    specs = data["specs"]
    chosen = [
        {"title": row["specDescription"], "url": row["specUrl"]}
        for row in specs if "User Guide to Plant Phenology" in row["specDescription"]
        or "Quick Start Guide for Plant phenology" in row["specDescription"]
    ]
    return {
        "product_code": data["productCode"],
        "public_release_links": data["releases"],
        "spec_count": len(specs),
        "named_variable_dictionary_specs": sum(
            bool(re.search(r"data dictionary|variables file|field dictionary", row["specDescription"], re.I))
            for row in specs
        ),
        "reader_documents": chosen,
    }


def interface(data):
    paths = data["paths"]
    allowed = ("/releases/{releaseTag}/products/{productCode}", "/releases/{releaseTag}/data/{productCode}/{siteCode}/{year-month}")
    return {
        "official_spec_version": data["info"]["version"],
        "tested_get_paths": {
            path: {
                row["name"]: row.get("required", False)
                for row in paths[path]["get"]["parameters"] if row["in"] == "path"
            }
            for path in allowed
        },
        "named_variables_or_dictionary_path": any(re.search(r"variables|dictionary", path, re.I) for path in paths),
    }


def project(key, raw):
    if key == "neon_quick_start":
        return quick_start(raw)
    data = json.loads(raw)
    if key == "neon_release":
        release = data["data"]
        item = next(row for row in release["dataProducts"] if row["productCode"] == PRODUCT)
        return {
            "release": release["release"],
            "generation_date": release["generationDate"],
            "target_product": {"product_code": item["productCode"], "doi_link": item["productDoi"]},
            "registered_release_artifacts": [
                {"name": row["name"], "type": row["type"], "manifest_md5_declared_by_neon": row.get("md5")}
                for row in release["artifacts"]
            ],
        }
    if key == "neon_product":
        return product_spec(data["data"])
    if key == "neon_interface":
        return interface(data)
    result = {
        "version": data["versionNumber"],
        "curation_status": data["curationStatus"],
        "version_status": data["versionStatus"],
        "publication_date": data["publicationDate"],
        "visibility": data["visibility"],
    }
    if key == "dryad_dataset":
        result["doi_identifier"] = data["identifier"]
        result["fixed_version_path"] = data["_links"]["stash:version"]["href"]
    else:
        notes = " ".join(data["usageNotes"].casefold().split())
        result["versioned_usage_notes"] = {
            "missing_values_explicit": "dataset includes missing values" in notes,
            "associated_analysis_estimates_some_missing_phenophase_values": "estimated the missing phenophase values" in notes,
            "analysis_inclusion_flag_named": "include_analysis_species" in notes,
            "yes_no_describes_analysis_inclusion": (
                "whether the individual should be included (yes, no)" in notes
            ),
        }
    return result


def fetch(item):
    key, url = item
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S release field semantics review"})
    with urllib.request.urlopen(request, timeout=17) as response:
        raw = response.read()
        return key, {
            "url": url,
            "effective_url": response.url,
            "http_status": response.status,
            "retrieved_at": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
            "bytes": len(raw),
            "sha256": exact_digest(raw),
            "anchors": project(key, raw),
        }


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        receipts = dict(pool.map(fetch, SOURCES.items()))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
