"""Collect a fixed fossil morphology archive manifest and two attachment HEADs."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "f9e5a9112345180d4f1115c71a9680a7bbe7130b"
ARCHIVE = "https://zenodo.org/api/records/7979718"
SOURCES = {
    "V5_ARCHIVE": ("GET", ARCHIVE, "archive"),
    "V5_NATIVE": ("GET", "https://zenodo.org/records/7979718", "native"),
    "V4_NATIVE": ("GET", "https://zenodo.org/records/7945723", "native"),
    "HISTORY": ("GET", ARCHIVE + "/versions", "history"),
    "V5_DOI": ("GET", "https://api.datacite.org/dois/10.5281/zenodo.7979718", "doi"),
    "CONCEPT_DOI": ("GET", "https://api.datacite.org/dois/10.5281/zenodo.7648235", "doi"),
    "PAPER": ("GET", "https://api.crossref.org/works/10.1038/s41598-023-35784-3", "paper"),
    "PAPER_NATIVE_HEAD": ("HEAD", "https://www.nature.com/articles/s41598-023-35784-3", "head"),
    "PREPRINT": ("GET", "https://api.biorxiv.org/details/biorxiv/10.1101/2023.01.25.525612", "preprint"),
    "MATRIX_HEAD": ("HEAD", ARCHIVE + "/files/baron.nex/content", "head"),
    "COMPARISON_HEAD": ("HEAD", ARCHIVE + "/files/Tree_comparisons.zip/content", "head"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def archive_metadata(item):
    data = item["metadata"]
    return {"doi": item["doi"], "concept_doi": item["conceptdoi"], "title": data["title"],
            "version_field": data.get("version"), "issued": data["publication_date"], "license": data["license"]["id"],
            "files": [{"name": row["key"], "size_bytes": row["size"], "archive_md5": row["checksum"],
                       "url": row["links"]["self"]} for row in item["files"]]}


def extract(kind, body):
    if kind == "native":
        text = plain(body.decode("utf-8"))
        title_row = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (v\d+)", text)
        return {"archive_publication_label": title_row[0], "version_label": title_row[2]}
    raw = json.loads(body)
    if kind == "archive":
        abstract = plain(raw["metadata"]["description"])
        anchors = ("a large new character matrix and its extensively modified revision",
                   "the global support for alternative hypotheses", "in both the original and rescored dataset",
                   "to be statistically indistinguishable and supported by nearly equal numbers of characters in both matrices")
        return archive_metadata(raw) | {"author_description_anchors": [phrase for phrase in anchors if phrase in abstract]}
    if kind == "history":
        return {"version_records": [archive_metadata(record) for record in raw["hits"]["hits"]]}
    if kind == "doi":
        meta = raw["data"]["attributes"]
        return {field: meta[field] for field in ("doi", "titles", "version", "dates", "rightsList", "relatedIdentifiers")}
    if kind == "paper":
        meta = raw["message"]
        fields = ("DOI", "type", "title", "published-online", "relation")
        return {field: meta[field] for field in fields} | {
            "archive_release_doi_stated_in_crossref_references": any(
                "10.5281/zenodo.7979718" in str(item) for item in meta.get("reference", [])),
        }
    return {"preprint_records": [{field: row[field] for field in ("doi", "title", "version", "date", "published")}
                                 for row in raw["collection"]]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "url": url, "method": method, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=18) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in
                                  ("Content-Type", "Content-Length", "Content-Disposition", "Last-Modified", "ETag")
                                  if field in response.headers}
            if method == "GET":
                content_type = response.headers.get("Content-Type", "").lower()
                expected = "text/html" if kind == "native" else "application/json"
                if not content_type.startswith(expected):
                    receipt["note"] = "Unexpected response media; body unread"
                    return receipt
                body = response.read(400001)
                if len(body) > 400000:
                    raise ValueError(f"Oversize public metadata response: {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        result = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "site_coordinates_retained": 0,
                     "sources": result}, ensure_ascii=False, indent=2))
