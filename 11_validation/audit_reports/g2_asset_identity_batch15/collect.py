#!/usr/bin/env python3
"""Read public metadata, one license text, and headers for two existing cases."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

Z = "https://zenodo.org/api/records/"
DC = "https://api.datacite.org/dois/10.5281/zenodo."
FAO = "https://openknowledge.fao.org/server/api/core/"
ITEM = "090d2fbb-32a6-412b-a3b8-1ce5c5905df2"
BUNDLE = "8184393e-6387-4a7a-b683-b82e930d7b62"
PDF = "12322cae-5b20-4be2-927a-72a86fd319e9"
HTML = "2dee6e93-1988-4659-aa89-30dd20b43b15"
SOURCES = {
    "AT-01": ("GET", Z + "6354650"),
    "AT-02": ("GET", Z + "6468938"),
    "AT-03": ("GET", DC + "6354650"),
    "AT-04": ("GET", DC + "6468938"),
    "AT-05": ("GET", Z + "6468938/files/LICENSE/content"),
    "AT-06": ("HEAD", Z + "6354650/files/observations.csv/content"),
    "AT-07": ("HEAD", Z + "6468938/files/observations.csv/content"),
    "FRA-01": ("GET", "https://api.crossref.org/works/10.4060/cd6709en"),
    "FRA-02": ("GET", FAO + "items/" + ITEM),
    "FRA-03": ("GET", FAO + "items/" + ITEM + "/bundles?size=8"),
    "FRA-04": ("GET", FAO + "bundles/" + BUNDLE + "/bitstreams?size=8"),
    "FRA-05": ("HEAD", FAO + "bitstreams/" + PDF + "/content"),
    "FRA-06": ("HEAD", FAO + "bitstreams/" + HTML + "/content"),
    "FRA-07": ("GET", "https://www.fao.org/forest-resources-assessment/data/en"),
    "FRA-08": ("GET", "https://fra-data.fao.org/assessments/fra/2025/"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_fields(ident, data):
    if ident == "AT-05":
        return {
            "cc0_title_present": b"CC0 1.0 Universal" in data,
            "waiver_present": b"Waiver." in data and b"Copyright and Related Rights" in data,
            "license_document_md5": hashlib.md5(data).hexdigest(),
        }
    if ident == "FRA-07":
        return {"public_table_download_guidance": b"Data for individual reporting tables can be downloaded" in data}
    if ident == "FRA-08":
        return {"portal_page_title": b"FRA Platform | Global Forest Resources Data" in data}

    document = json.loads(data)
    if ident in {"AT-01", "AT-02"}:
        meta = document["metadata"]
        return {
            "doi": document["doi"], "concept_doi": document["conceptdoi"],
            "license_id": meta["license"]["id"], "version": meta["version"],
            "declared_publication_date": meta["publication_date"], "record_created": document["created"],
            "names_scientific_scope": "body mass, metabolic rate and brain size" in meta["description"],
            "files": [{key: file[key] for key in ("key", "size", "checksum", "links")} for file in document["files"]],
        }
    if ident in {"AT-03", "AT-04"}:
        record = document["data"]["attributes"]
        return {key: record[key] for key in ("doi", "version", "rightsList", "relatedIdentifiers")}
    if ident == "FRA-01":
        record = document["message"]
        return {key: record[key] for key in ("DOI", "title", "type", "published")}
    if ident == "FRA-02":
        return {
            "uuid": document["uuid"], "handle": document["handle"], "name": document["name"],
            "doi": document["metadata"]["fao.identifier.doi"][0]["value"],
            "license": document["metadata"]["dc.rights.license"][0]["value"],
            "resource_kind": document["metadata"]["dc.type"][0]["value"],
        }
    if ident == "FRA-03":
        return {"original_bundle_ids": [entry["uuid"] for entry in document["_embedded"]["bundles"]
                                        if entry["name"] == "ORIGINAL"]}
    return {"declared_files": [
        {key: entry[key] for key in ("uuid", "name", "sizeBytes", "checkSum")}
        for entry in document["_embedded"]["bitstreams"]
    ]}


def capture(ident, method, url):
    receipt = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public version audit"})
    opener = build_opener(NoRedirect())
    limit = 16 * 1024 if ident == "AT-05" else 256 * 1024
    try:
        with opener.open(request, timeout=16) as response:
            receipt.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                receipt.update(response_headers={
                    name: response.headers[name]
                    for name in ("Content-Length", "Content-Type", "Last-Modified", "ETag")
                    if name in response.headers
                })
                return ident, receipt
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("public metadata or license response exceeds configured size bound")
        receipt.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **read_fields(ident, body))
    except HTTPError as error:
        receipt.update(status=error.code, error=error.reason)
        location = urlsplit(error.headers.get("Location", ""))
        if ident == "FRA-06" and location.scheme == "https" and location.netloc == "openknowledge.fao.org":
            receipt["redirect_target"] = location._replace(query="", fragment="").geturl()
    except (URLError, OSError, KeyError, IndexError, TypeError, ValueError) as error:
        receipt["error"] = str(error)
    return ident, receipt


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
