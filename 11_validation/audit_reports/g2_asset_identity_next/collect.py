#!/usr/bin/env python3
"""Collect fixed public source records for two pressure cases without fetching their payloads."""

import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

PMC_INVENTORY = (
    "https://pmc-oa-opendata.s3.amazonaws.com/inventory-reports/pmc-oa-opendata/"
    "metadata/2026-12-10T01-00Z/manifest.json"
)
SOURCES = {
    "CARD-01": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0235145",
    "CARD-02": "https://zenodo.org/api/records/3890034",
    "CARD-03": "https://zenodo.org/api/records/3890034/versions",
    "CARD-04": "https://api.datacite.org/dois/10.5281/zenodo.3890034",
    "CARD-05": "https://help.zenodo.org/docs/deposit/manage-versions/",
    "CARD-06": "https://www.cardiacatlas.org/wp-json/wp/v2/search?search=four-chamber%20heart%20meshes&per_page=3",
    "CARD-07": (
        "https://kclpure.kcl.ac.uk/portal/en/publications/"
        "a-publicly-available-virtual-cohort-of-four-chamber-heart-meshes-f/"
    ),
    "PMC-01": "https://pmc.ncbi.nlm.nih.gov/tools/openftlist/",
    "PMC-02": "https://pmc.ncbi.nlm.nih.gov/tools/ftp/",
    "PMC-03": "https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/",
    "PMC-04": "https://pmc-oa-opendata.s3.amazonaws.com/README.txt",
    "PMC-05": PMC_INVENTORY,
}

TEXT_ANCHORS = {
    "CARD-01": {
        "dataset_doi_database_format": 'on zenodo (DOI <a href="https://doi.org/10.5281/zenodo.3890034">',
        "two_resolutions_within_record": "Each folder contains the coarse and the finer versions of the same mesh",
    },
    "CARD-05": {
        "new_version_has_own_pid": "a completely new record with separate metadata, files and persistent identifier",
    },
    "PMC-01": {"per_article_rights": "License terms vary. Please refer to the license statement in each article"},
    "PMC-02": {"legacy_distribution_removed": "All legacy PMC Article Dataset files on the FTP and Cloud Services were removed"},
    "PMC-03": {
        "per_article_version_rights": "License information is available per article version in the JSON metadata object",
        "daily_lag": "The S3 Inventory is generated once per day. The inventory always lags the current state",
    },
    "PMC-04": {"retention_days": "Inventory reports are retained for 30 days"},
}


def get_public_metadata(ident, url):
    row = {
        "method": "GET",
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    limit = 512 * 1024
    request = Request(url, headers={"User-Agent": "LifeScience-AI4S public metadata research"})
    try:
        with urlopen(request, timeout=16) as response:
            row.update(status=response.status, final_url=response.url)
            data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Documentation or catalogue response exceeded limit")
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        record_fields(ident, row, data)
    except HTTPError as error:
        row.update(status=error.code, error=str(error))
    except (URLError, OSError, IndexError, KeyError, TypeError, ValueError) as error:
        row["error"] = str(error)
    return ident, row


def record_fields(ident, row, data):
    if ident in TEXT_ANCHORS:
        text = data.decode("utf-8")
        row["locators_found"] = {key: value in text for key, value in TEXT_ANCHORS[ident].items()}
    elif ident == "CARD-02":
        record = json.loads(data)
        fields = record["metadata"]
        row.update(
            doi=record["doi"], concept_doi=record["conceptdoi"], record_revision=record["revision"],
            title=fields["title"], creator_version=fields.get("version"), published=fields["publication_date"],
            rights=fields["license"]["id"], file_listing=[
                {key: entry[key] for key in ("key", "size", "checksum")}
                for entry in sorted(record["files"], key=lambda entry: entry["key"])
            ],
        )
    elif ident == "CARD-03":
        hits = json.loads(data)["hits"]["hits"]
        row["records"] = [
            {"doi": entry["doi"], "version": entry["metadata"].get("version"), "revision": entry["revision"]}
            for entry in hits
        ]
    elif ident == "CARD-04":
        fields = json.loads(data)["data"]["attributes"]
        row.update(doi=fields["doi"], version=fields["version"], related=fields["relatedIdentifiers"],
                   resource_type=fields["types"]["resourceTypeGeneral"], issued=fields["dates"])
    elif ident == "CARD-06":
        row["query_result_count"] = len(json.loads(data))
    elif ident == "PMC-05":
        manifest = json.loads(data)
        created = datetime.fromtimestamp(int(manifest["creationTimestamp"]) / 1000, timezone.utc)
        row.update(
            source_bucket=manifest["sourceBucket"], created_at=created.isoformat(),
            inventory_schema_version=manifest["version"], file_schema=manifest["fileSchema"],
            inventory_component_count=len(manifest["files"]),
        )


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(get_public_metadata, ident, url) for ident, url in SOURCES.items()]
        reports = dict(future.result() for future in futures)
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
