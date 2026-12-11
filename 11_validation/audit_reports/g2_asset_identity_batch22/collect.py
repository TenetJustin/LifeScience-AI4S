"""Collect two published ecological archive manifests, not their data files."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "d05e2d69328a0627fbbcd667012827f329df6fb9"
ZENODO = "https://zenodo.org"
DATACITE = "https://api.datacite.org/dois/10.5281/zenodo."
CROSSREF = "https://api.crossref.org/works/"
ARCHIVE_IDS = {"BIOTIME": 15222193, "DOPI1": 15224385, "DOPI2": 22876365}
SOURCES = {
    "BIOTIME_PROJECT": ("GET", "https://biotime.st-andrews.ac.uk/", "project"),
    "BIOTIME_TERMS": ("GET", "https://biotime.st-andrews.ac.uk/usageGuidelines.php", "terms"),
    "BIOTIME_CRAN": ("GET", "https://cran.r-project.org/web/packages/BioTIMEr/index.html", "cran"),
    "BIOTIME_HISTORY": ("GET", f"{ZENODO}/api/records/15222193/versions", "history"),
    "BIOTIME_CONCEPT": ("GET", DATACITE + "10932823", "doi"),
    "BIOTIME_ARTICLE": ("GET", CROSSREF + "10.1111/geb.70003", "article"),
    "BIOTIME_PUBLISHER": ("GET", "https://onlinelibrary.wiley.com/doi/10.1111/geb.70003", "landing"),
    "BIOTIME_CSV_HEAD": ("HEAD", f"{ZENODO}/api/records/15222193/files/biotime_v2_metadata_15April25.csv/content", "headers"),
    "BIOTIME_SQL_HEAD": ("HEAD", f"{ZENODO}/api/records/15222193/files/biotime_v2_sql_15April25.sql/content", "headers"),
    "DOPI_HISTORY": ("GET", f"{ZENODO}/api/records/15224385/versions", "history"),
    "DOPI_CONCEPT": ("GET", DATACITE + "15224384", "doi"),
    "DOPI_ARTICLE": ("GET", CROSSREF + "10.1002/ecy.3801", "article"),
    "DOPI_PUBLISHER": ("GET", "https://esajournals.onlinelibrary.wiley.com/doi/10.1002/ecy.3801", "landing"),
    "DOPI_ZIP_HEAD": ("HEAD", f"{ZENODO}/api/records/15224385/files/ecy3801-sup-0001-data_s1(3).zip/content", "headers"),
}
for label, archive_id in ARCHIVE_IDS.items():
    SOURCES[f"{label}_ARCHIVE"] = ("GET", f"{ZENODO}/api/records/{archive_id}", "archive")
    SOURCES[f"{label}_NATIVE"] = ("GET", f"{ZENODO}/records/{archive_id}", "native")
    SOURCES[f"{label}_DOI"] = ("GET", DATACITE + str(archive_id), "doi")
for archive_id in (10932824, 14513937, 14514183):
    SOURCES[f"BIOTIME_PRIOR_{archive_id}"] = ("GET", f"{ZENODO}/records/{archive_id}", "native")


class SameHostRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        origin, target = urlsplit(request.full_url), urlsplit(new_url)
        if request.get_method() == "HEAD" or target.scheme != "https" or target.hostname != origin.hostname:
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def plain(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def archive_fields(record):
    metadata = record["metadata"]
    return {
        "title": metadata["title"], "doi": record["doi"], "concept": record["conceptdoi"],
        "metadata_version": metadata.get("version"), "internal_revision": record["revision"],
        "issued": metadata["publication_date"], "license": metadata["license"]["id"],
        "access": metadata["access_right"],
        "files": [{"name": item["key"], "bytes": item["size"],
                   "repository_md5": item["checksum"], "url": item["links"]["self"]} for item in record["files"]],
    }


def observed(kind, body):
    if kind == "archive":
        record = json.loads(body)
        description = plain(record["metadata"]["description"])
        anchors = (
            "abundance estimates for species in sample events of ecological assemblages through time",
            "second version of the BioTIME database", "SQL file of the database",
            "RDS file of the query combining raw data with species names", "csv file for metadata information",
            "csv file of citations", "text file of BIB text citations", "R package (BioTIMEr)",
            "Both direct observations and inferred observations via pollen analysis",
            "strength of evidence that the floral visitor was a pollinator (rather than a flower visitor)",
            "Each record in the database is associated with a source publication",
        )
        return archive_fields(record) | {"description_anchors": [term for term in anchors if term in description]}
    if kind == "history":
        return {"releases": [archive_fields(record) for record in json.loads(body)["hits"]["hits"]]}
    if kind == "doi":
        attrs = json.loads(body)["data"]["attributes"]
        return {field: attrs[field] for field in ("doi", "version", "dates", "rightsList", "types", "relatedIdentifiers")}
    if kind == "article":
        fields = ("DOI", "title", "type", "published-online", "published-print", "license", "relation")
        attrs = json.loads(body)["message"]
        return {field: attrs.get(field) for field in fields}
    text = plain(body.decode("utf-8"))
    if kind == "native":
        publication = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (\S+)", text)
        return {"label": publication[0], "version_label": publication[2]}
    terms = {
        "project": ("Global database of assemblage time series", "BioTIME 2.0", "10.1111/geb.70003"),
        "terms": ("Cite our database as well as the relevant citations for the individual studies you use",
                  "you will find the licences for each study in the metadata table",
                  "Each individual study is associated with a specific Open Data or Creative Commons licences"),
        "cran": ("BioTIMEr", "Version: 0.3.2", "DOI: 10.32614/CRAN.package.BioTIMEr",
                 "License: MIT + file LICENSE", "It also includes a sample subset of both the query and meta data"),
    }
    return {"anchors": [term for term in terms.get(kind, ()) if term.lower() in text.lower()]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(SameHostRedirect()).open(request, timeout=18) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in ("Content-Type", "Content-Length", "ETag")
                                  if field in response.headers}
            if method == "GET":
                body = response.read(900001)
                if len(body) > 900000:
                    raise ValueError(f"Oversize metadata response: {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = observed(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        items = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "form_submissions": 0, "sources": items},
                     ensure_ascii=False, indent=2))
