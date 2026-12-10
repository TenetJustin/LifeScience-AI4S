"""Capture fixed public release metadata and header evidence for two ecology assets."""

from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "a364f96041fac73aa6243c76449e7aaca91ff4a3"
WOOD_BASE = "https://zenodo.org/api/records/20815517"
CHECKLIST = "https://api.checklistbank.org/dataset/2000"
DATACITE = "https://api.datacite.org/dois/"
SOURCES = {
    "WOOD_ARCHIVE": ("GET", WOOD_BASE, "wood_archive"),
    "WOOD_NATIVE": ("GET", "https://zenodo.org/records/20815517", "wood_native"),
    "WOOD_HISTORY": ("GET", WOOD_BASE + "/versions", "wood_history"),
    "WOOD_VERSION_DOI": ("GET", DATACITE + "10.5281/zenodo.20815517", "doi"),
    "WOOD_CONCEPT_DOI": ("GET", DATACITE + "10.5281/zenodo.16919509", "doi"),
    "WOOD_ARTICLE": ("GET", "https://api.crossref.org/works/10.1111/nph.70860", "article"),
    "WOOD_PREDECESSOR": ("GET", DATACITE + "10.5061/dryad.234", "doi"),
    "WOOD_SPECIES_HEAD": ("HEAD", WOOD_BASE + "/files/gwddagg_v2.2_species.csv/content", "head"),
    "WOOD_COLUMNS_HEAD": ("HEAD", WOOD_BASE + "/files/columns_gwdd_v2.2.csv/content", "head"),
    "WCVP_PROJECT": ("GET", CHECKLIST, "wcvp_project"),
    "WCVP_IMPORT": ("GET", CHECKLIST + "/import/246", "wcvp_import"),
    "WCVP_FRONT": ("GET", "https://www.checklistbank.org/dataset/2000/imports/246", "public_front"),
    "WCVP_VERSION_DOI": ("GET", DATACITE + "10.48580/d4dz.v246", "doi"),
    "WCVP_CONCEPT_DOI": ("GET", DATACITE + "10.48580/d4dz", "doi"),
    "WCVP_UPSTREAM_HEAD": ("HEAD", "https://storage.googleapis.com/powop-content/backbone/powoNames.zip", "head"),
    "KEW_VERSION10": ("GET", DATACITE + "10.34885/nswv-8994", "doi"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def archive_fields(record):
    m = record["metadata"]
    return {"archive_id": record["id"], "doi": record["doi"], "concept_doi": record["conceptdoi"],
            "title": m["title"], "version": m.get("version"), "issued": m["publication_date"],
            "license": m["license"]["id"], "access": m["access_right"],
            "files": [{"name": item["key"], "bytes": item["size"], "repository_md5": item["checksum"],
                       "url": item["links"]["self"]} for item in record["files"]]}


def extract(kind, raw):
    if kind in {"wood_archive", "wood_history", "doi", "article", "wcvp_project", "wcvp_import"}:
        item = json.loads(raw)
        if kind == "wood_archive":
            terms = ("Data include measurements at different levels of aggregation (individual, species)",
                     "wood density estimates at species, binomial species and genus level",
                     "Wood density estimates are derived from hierarchical (random effects) models",
                     "In addition, we also provide the underlying raw wood density database", "metadata for all the columns",
                     "https://doi.org/10.1111/nph.70860", "10.5281/zenodo.16919509", "10.5061/dryad.234")
            description = plain(item["metadata"]["description"])
            return archive_fields(item) | {"author_anchors": [term for term in terms if term in description]}
        if kind == "wood_history":
            return {"releases": [archive_fields(record) for record in item["hits"]["hits"]]}
        if kind == "doi":
            data = item["data"]["attributes"]
            fields = ("doi", "titles", "version", "dates", "rightsList", "relatedIdentifiers", "url", "types", "publicationYear")
        elif kind == "article":
            data = item["message"]
            fields = ("DOI", "title", "type", "published-online")
        elif kind == "wcvp_project":
            data = item
            fields = ("key", "type", "title", "attempt", "issued", "version", "doi", "versionDoi", "license", "imported")
        else:
            data = item
            fields = ("datasetKey", "attempt", "job", "status", "started", "finished", "format", "downloadUri", "download", "md5")
        return {field: data[field] for field in fields}
    if kind == "wood_native":
        match = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (v2\.2 \(with metadata\))", plain(raw.decode("utf-8")))
        return {"label": match[0], "version_label": match[2]}
    return {"role": "publisher public landing page"}


def digest_headers(headers):
    result = {field: headers[field] for field in ("Content-Type", "Content-Length", "ETag", "Last-Modified", "x-goog-generation")
              if field in headers}
    go_hashes = headers.get_all("x-goog-hash", [])
    if go_hashes:
        result["x-goog-hash"] = go_hashes
        for field in ",".join(go_hashes).split(","):
            if field.strip().startswith("md5="):
                result["provider_md5_hex"] = b64decode(field.strip()[4:], validate=True).hex()
    return result


def collect(item):
    key, (method, url, kind) = item
    result = {"id": key, "url": url, "method": method, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=19) as response:
            result["status"] = response.status
            result["headers"] = digest_headers(response.headers)
            if method == "GET":
                data = response.read(700001)
                if len(data) > 700000:
                    raise ValueError(f"Oversize public metadata at {key}")
                result["metadata_bytes"] = len(data)
                result["metadata_sha256"] = sha256(data).hexdigest()
                result["observed"] = extract(kind, data)
    except HTTPError as error:
        result["status"] = error.code
        redirect = urlsplit(error.headers.get("Location", ""))
        if 300 <= error.code < 400 and redirect.hostname in {"www.checklistbank.org", "checklistbank.org"}:
            result["redirect_target"] = {"host": redirect.hostname, "path": redirect.path}
        error.close()
    except (TimeoutError, URLError) as error:
        result["status"] = None
        result["network_error"] = type(error).__name__
    return result


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as executor:
        receipts = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "sources": receipts},
                     ensure_ascii=False, indent=2))
