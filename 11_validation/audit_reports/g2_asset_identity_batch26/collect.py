"""Capture fixed palaeo-archive metadata and headers without reading dataset bodies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "1810b2fb54ee49c1b11b1025b86486a59a20442c"
NEOGENE = "https://zenodo.org/api/records/24168231"
DATACITE = "https://api.datacite.org/dois/"
PANGAEA = "https://doi.pangaea.de/10.1594/PANGAEA."
PANGAEA_HEAD_PREFIX = 10 * 1024
PANGAEA_IDS = {"COUNTS": 898389, "PERCENTAGES": 898397, "DATING": 909360}
SOURCES = {
    "NEO_ARCHIVE": ("GET", NEOGENE, "archive"),
    "NEO_HISTORY": ("GET", NEOGENE + "/versions", "history"),
    "NEO_NATIVE": ("GET", "https://zenodo.org/records/24168231", "native"),
    "NEO_RELEASE": ("GET", DATACITE + "10.5281/zenodo.24168231", "doi"),
    "NEO_CONCEPT": ("GET", DATACITE + "10.5281/zenodo.24168230", "doi"),
    "PANGAEA_COLLECTION": ("GET", DATACITE + "10.1594/pangaea.898616", "doi"),
    "PANGAEA_ARTICLE": ("GET", "https://api.crossref.org/works/10.5194/essd-12-119-2020", "article"),
}
for name, archive_member in {
    "NEO_OCCURRENCE_HEAD": "TableS1_occurrences.csv",
    "NEO_AGE_HEAD": "TableS1_age_references.csv",
    "NEO_WORKBOOK_HEAD": "TableS1_HernandezMora_et_al.xlsx",
}.items():
    SOURCES[name] = ("HEAD", f"{NEOGENE}/files/{archive_member}/content", "header")
for prefix, id_number in PANGAEA_IDS.items():
    SOURCES[f"{prefix}_DOI"] = ("GET", DATACITE + f"10.1594/pangaea.{id_number}", "doi")
    SOURCES[f"{prefix}_LINKS"] = ("GET", PANGAEA + str(id_number), "html_prefix")
    SOURCES[f"{prefix}_HEAD"] = ("HEAD", PANGAEA + str(id_number) + "?format=textfile", "header")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def file_fields(record):
    meta = record["metadata"]
    return {"version_doi": record["doi"], "concept_doi": record["conceptdoi"], "version": meta["version"],
            "archive_license": meta["license"]["id"], "issued": meta["publication_date"],
            "filename_manifest": [{"name": item["key"], "size_bytes": item["size"], "repository_md5": item["checksum"],
                                   "url": item["links"]["self"]} for item in record["files"]]}


def extract(kind, body):
    if kind == "archive":
        record = json.loads(body)
        description = plain(record["metadata"]["description"])
        terms = ("minimum and maximum age estimates (Ma)", "published stratigraphic correlations and radiometric age constraints",
                 "README, Occurrences, and Age references sheets", "the same tables as UTF-8 CSV files", "Paleobiology Database (PBDB)")
        return file_fields(record) | {"author_anchors": [term for term in terms if term in description]}
    if kind == "history":
        return {"releases": [file_fields(record) for record in json.loads(body)["hits"]["hits"]]}
    if kind == "doi":
        state = json.loads(body)["data"]["attributes"]
        fields = ("doi", "titles", "version", "dates", "types", "publicationYear", "rightsList")
        return {key: state[key] for key in fields} | {
            "doi_relationships": [item for item in state["relatedIdentifiers"] if item["relatedIdentifierType"] == "DOI"],
        }
    if kind == "article":
        state = json.loads(body)["message"]
        return {field: state[field] for field in ("title", "type", "DOI", "published-online")}
    raw_html = body.decode("utf-8", errors="replace")
    if kind == "native":
        result = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (\S+)", plain(raw_html))
        return {"version_label": result[2], "title_bar": result[0]}
    item = re.search(r'<link\b[^>]*rel="item"[^>]*href="([^"<>]+)"[^>]*type="([^"<>]+)"', raw_html)
    license_link = re.search(r'<link\b[^>]*rel="license"[^>]*href="([^"<>]+)"', raw_html)
    return {"official_attachment_link": unescape(item[1]), "media_type": item[2], "license_uri": license_link[1]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "url": url, "method": method, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=18) as response:
            receipt["status"] = response.status
            receipt["headers"] = {name: response.headers[name] for name in ("Content-Type", "Content-Length", "Content-Disposition", "ETag")
                                  if name in response.headers}
            if method == "GET":
                prefix_only = kind == "html_prefix"
                content_type = response.headers.get("Content-Type", "").lower()
                allowed = ("text/html",) if prefix_only or kind == "native" else ("application/json",)
                if not content_type.startswith(allowed) or (response.headers.get("Content-Disposition") and prefix_only):
                    receipt["reason"] = "Unexpected response media; no body was read"
                    return receipt
                body = response.read(PANGAEA_HEAD_PREFIX if prefix_only else 300001)
                if not prefix_only and len(body) > 300000:
                    raise ValueError(f"Oversize public metadata at {key}")
                scope = "metadata_prefix" if prefix_only else "metadata_response"
                receipt[f"{scope}_bytes"] = len(body)
                receipt[f"{scope}_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as executor:
        receipts = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "site_detail_rows_retained": 0,
                     "sources": receipts}, ensure_ascii=False, indent=2))
