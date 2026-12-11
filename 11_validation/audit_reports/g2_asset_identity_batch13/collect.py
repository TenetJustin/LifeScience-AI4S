#!/usr/bin/env python3
"""Collect cardiac release and relationship metadata; only HEAD the three archive objects."""

import hashlib
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

Z = "https://zenodo.org/api/records/"
DC = "https://api.datacite.org/dois/"
STEM = "10.5281/zenodo."
QUERY = urlencode({"query": "relatedIdentifiers.relatedIdentifier:10.5281/zenodo.3890034", "page[size]": 12})
SOURCES = {
    "CARD-13-01": ("GET", DC + "?" + QUERY),
    "CARD-13-02": ("GET", Z + "3890034"),
    "CARD-13-03": ("GET", DC + STEM + "3890034"),
    "CARD-13-04": ("GET", DC + STEM + "3890033"),
    "CARD-13-05": ("GET", Z + "3890034/versions"),
    "CARD-13-06": ("GET", Z + "20871242"),
    "CARD-13-07": ("GET", Z + "24987600"),
    "CARD-13-08": ("GET", DC + STEM + "20871242"),
    "CARD-13-09": ("GET", DC + STEM + "24987600"),
    "CARD-13-10": ("GET", DC + STEM + "20871241"),
    "CARD-13-11": ("GET", Z + "24987600/versions"),
    "CARD-13-12": ("GET", "https://api.github.com/repos/msucompbiolab/heArt"),
    "CARD-13-13": ("HEAD", Z + "3890034/files/01.tar.gz/content"),
    "CARD-13-14": ("HEAD", Z + "20871242/files/fch-remesh.tar.gz/content"),
    "CARD-13-15": ("HEAD", Z + "24987600/files/fch-remesh.tar.gz/content"),
}
SOFTWARE_DOIS = {STEM + ident for ident in ("20871241", "20871242", "24987600")}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def archive_data(document):
    meta = document["metadata"]
    chosen = {"01.tar.gz", "fch-remesh.tar.gz"}
    description = " ".join(html.unescape(re.sub(r"<[^>]+>", "", meta["description"])).split())
    return {
        "doi": document["doi"],
        "concept_doi": document["conceptdoi"],
        "record_revision": document["revision"],
        "repository_record_created": document["created"],
        "declared_version": meta.get("version"),
        "declared_publication_date": meta.get("publication_date"),
        "resource_type": meta["resource_type"]["title"],
        "maintainers": [person["name"] for person in meta["creators"]],
        "license_id": meta["license"]["id"],
        "registered_file_count": len(document["files"]),
        "selected_archives": [
            {"name": item["key"], "bytes": item["size"], "registered_checksum": item["checksum"],
             "content_locator": item["links"]["self"]}
            for item in document["files"] if item["key"] in chosen
        ],
        "states_source_geometry_separate": "is not redistributed here" in description,
        "states_1_1_0_software_relationship": (
            "Version 1.1.0 is the copy of the pipeline deployed with the simulation code" in description
        ),
    }


def extract(ident, body):
    data = json.loads(body)
    if ident == "CARD-13-01":
        return {
            "matches_reported": data["meta"]["total"],
            "retained_exact_software_results": [
                {"doi": obj["attributes"]["doi"], "related": obj["attributes"]["relatedIdentifiers"]}
                for obj in data["data"] if obj["attributes"]["doi"] in SOFTWARE_DOIS
            ],
        }
    if ident in {"CARD-13-02", "CARD-13-06", "CARD-13-07"}:
        return archive_data(data)
    if ident in {"CARD-13-03", "CARD-13-04", "CARD-13-08", "CARD-13-09", "CARD-13-10"}:
        fields = data["data"]["attributes"]
        return {key: fields[key] for key in ("doi", "titles", "types", "version", "rightsList",
                                              "relatedIdentifiers", "dates")}
    if ident in {"CARD-13-05", "CARD-13-11"}:
        return {"versions": [
            {"doi": item["doi"], "version": item["metadata"].get("version")} for item in data["hits"]["hits"]
        ]}
    return {"repository": data["html_url"], "license": data["license"]["spdx_id"], "description": data["description"]}


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public DOI audit"})
    opener = build_opener(NoRedirect())
    limit = 256 * 1024
    try:
        with opener.open(request, timeout=17) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row.update(content_length=response.headers.get("Content-Length"),
                           content_type=response.headers.get("Content-Type"))
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("metadata response exceeded read limit")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **extract(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
    except (URLError, OSError, KeyError, TypeError, ValueError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
