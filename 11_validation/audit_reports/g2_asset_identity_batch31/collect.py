"""Capture fixed public goose-study records without downloading listed attachments."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
from pathlib import PurePosixPath
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "cfc24599b84f6bec5853e3972e0f240607a267dd"
FLIGHT = "https://zenodo.org/api/records/17691992"
DATACITE = "https://api.datacite.org/dois/"
CROSSREF = "https://api.crossref.org/works/"
SOURCES = {
    "FLIGHT_ARCHIVE": ("GET", FLIGHT, "flight_archive"),
    "FLIGHT_NATIVE": ("GET", "https://zenodo.org/records/17691992", "flight_native"),
    "FLIGHT_HISTORY": ("GET", FLIGHT + "/versions", "flight_history"),
    "FLIGHT_DOI": ("GET", DATACITE + "10.5281/zenodo.17691992", "doi"),
    "FLIGHT_CONCEPT": ("GET", DATACITE + "10.5281/zenodo.15107001", "doi"),
    "FLIGHT_PREPRINT": ("GET", CROSSREF + "10.64898/2026.10.26.761644", "preprint"),
    "FLIGHT_README_HEAD": ("HEAD", FLIGHT + "/files/README.txt/content", "headers"),
    "ND_TERMS": ("GET", "https://creativecommons.org/licenses/by-nd/4.0/legalcode.en", "nd_terms"),
    "CALLS_FIGSHARE": ("GET", "https://api.figshare.com/v2/articles/34014629/versions/2", "calls_archive"),
    "CALLS_DOI": ("GET", DATACITE + "10.6084/m9.figshare.34014629.v2", "doi"),
    "CALLS_ALIAS": ("GET", DATACITE + "10.6084/m9.figshare.34014629", "doi"),
    "CALLS_ARTICLE": ("GET", CROSSREF + "10.1080/09524622.2026.2731373", "article"),
    "CALLS_DOCX_HEAD": ("HEAD", "https://ndownloader.figshare.com/files/69424655", "headers"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def extract(kind, data):
    if kind == "flight_native":
        label = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (\S+)", plain(data.decode("utf-8")))
        return {"publication_label": label[0], "version_label": label[2]}
    if kind == "nd_terms":
        text = plain(data.decode("utf-8"))
        expected = ("reproduce and Share the Licensed Material", "produce and reproduce, but not Share, Adapted Material",
                    "retain the following if it is supplied")
        return {"anchors": [phrase for phrase in expected if phrase in text]}
    raw = json.loads(data)
    if kind == "flight_archive":
        attrs = raw["metadata"]
        files = raw["files"]
        extensions = Counter(PurePosixPath(item["key"]).suffix.lower() for item in files)
        selected_names = {"Flight_masterfile.csv", "README.txt"}
        return {"doi": raw["doi"], "concept_doi": raw["conceptdoi"], "version": attrs["version"],
                "issued": attrs["publication_date"], "license": attrs["license"]["id"], "file_count": len(files),
                "file_type_counts": dict(sorted(extensions.items())),
                "selected_nongeographic_manifest_entries": [
                    {"name": item["key"], "bytes": item["size"], "archive_md5": item["checksum"],
                     "url": item["links"]["self"]} for item in files if item["key"] in selected_names
                ]}
    if kind == "flight_history":
        return {"records": [{"doi": item["doi"], "version_field": item["metadata"].get("version"),
                             "issued": item["metadata"]["publication_date"],
                             "license_label": (item["metadata"].get("license") or {}).get("id")}
                            for item in raw["hits"]["hits"]]}
    if kind == "doi":
        attrs = raw["data"]["attributes"]
        fields = ("doi", "titles", "version", "rightsList", "dates", "relatedIdentifiers")
        return {field: attrs[field] for field in fields}
    if kind == "calls_archive":
        fields = ("doi", "title", "version", "license", "published_date", "references")
        selected = ("id", "name", "size", "is_link_only", "download_url", "supplied_md5", "computed_md5", "mimetype")
        return {field: raw[field] for field in fields} | {"files": [{field: item[field] for field in selected} for item in raw["files"]]}
    attrs = raw["message"]
    fields = ("DOI", "title", "type", "published", "relation")
    output = {field: attrs[field] for field in fields}
    if kind == "preprint":
        abstract = plain(attrs.get("abstract", ""))
        output["author_natural_events_anchor"] = "naturally occurring flight initiation attempts" in abstract.lower()
        output["exact_zenodo_release_mentioned_in_registry_references"] = any(
            "17691992" in str(entry) for entry in attrs.get("reference", []))
    return output


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=16) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in
                                  ("Content-Type", "Content-Length", "Content-Disposition", "Last-Modified", "ETag")
                                  if field in response.headers}
            if method == "GET":
                expected = "text/html" if kind in {"flight_native", "nd_terms"} else "application/json"
                if not response.headers.get("Content-Type", "").lower().startswith(expected):
                    receipt["reason"] = "Unexpected media type; body unread"
                    return receipt
                data = response.read(250001)
                if len(data) > 250000:
                    raise ValueError(f"Oversize public metadata at {key}")
                receipt["metadata_bytes"] = len(data)
                receipt["metadata_sha256"] = sha256(data).hexdigest()
                receipt["observed"] = extract(kind, data)
    except HTTPError as error:
        receipt["status"] = error.code
        target = urlsplit(error.headers.get("Location", ""))
        if 300 <= error.code < 400 and target.hostname:
            receipt["redirect_host_only"] = target.hostname
        error.close()
    except (URLError, TimeoutError) as error:
        receipt["status"] = None
        receipt["network_error"] = type(error).__name__
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=7) as pool:
        result = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "archive_video_names_retained": 0,
                     "sensitive_observation_fields_retained": 0, "sources": result}, ensure_ascii=False, indent=2))
