"""Collect fixed public GFZ and Dryad release metadata without scientific file bodies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "9a815858aaa8d81b9b147bb6d9b4c5402e891561"
DATACITE = "https://api.datacite.org/dois/"
CROSSREF = "https://api.crossref.org/works/"
GFZ_PAGE = "https://dataservices.gfz.de/10.5880/gfz.1.4.2016.001/supplement-to-the-new-world-atlas-of-artificial"
GFZ_INDEX = "https://datapub.gfz.de/download/10.5880.GFZ.1.4.2016.001/"
GFZ_FILENAME = "World_Atlas_2015.zip"
DRYAD = "https://datadryad.org"
DRYAD_VERSION = "/api/v2/versions/92694"
SOURCES = {
    "GFZ_REGISTRY": ("GET", DATACITE + "10.5880/GFZ.1.4.2016.001", "doi"),
    "GFZ_OWNER": ("GET", GFZ_PAGE, "gfz_owner"),
    "GFZ_OWNER_METADATA": ("GET", GFZ_PAGE + "/metadata/datacite.json", "doi"),
    "GFZ_ARTICLE": ("GET", CROSSREF + "10.1126/sciadv.1600377", "paper"),
    "GFZ_PRIMARY": ("HEAD", "https://dataservices.gfz.de/landing-page-downloads/3/primary", "headers"),
    "GFZ_DATA_REDIRECT": ("HEAD", GFZ_INDEX.rstrip("/"), "headers"),
    "GFZ_INDEX": ("GET", GFZ_INDEX, "gfz_index"),
    "GFZ_FILE": ("HEAD", GFZ_INDEX + GFZ_FILENAME, "headers"),
    "DRYAD_REGISTRY": ("GET", DATACITE + "10.5061/dryad.dbrv15dzc", "doi"),
    "DRYAD_DATASET": ("GET", DRYAD + "/api/v2/datasets/doi%3A10.5061%2Fdryad.dbrv15dzc", "dryad_dataset"),
    "DRYAD_VERSION": ("GET", DRYAD + DRYAD_VERSION, "dryad_version"),
    "DRYAD_FILES": ("GET", DRYAD + DRYAD_VERSION + "/files", "dryad_files"),
    "BIRD_ARTICLE": ("GET", CROSSREF + "10.1038/s41586-020-2903-7", "bird_paper"),
    "DRYAD_GUIDE_WEB": ("HEAD", DRYAD + "/downloads/file_stream/489216", "headers"),
    "DRYAD_TRAITS_WEB": ("HEAD", DRYAD + "/downloads/file_stream/489215", "headers"),
    "DRYAD_GUIDE_API": ("HEAD", DRYAD + "/api/v2/files/489216/download", "headers"),
    "DRYAD_TRAITS_API": ("HEAD", DRYAD + "/api/v2/files/489215/download", "headers"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def extract(kind, body):
    if kind in {"gfz_owner", "gfz_index"}:
        html = unescape(body.decode("utf-8")).replace(r"\/", "/")
        if kind == "gfz_owner":
            return {"publisher_download_url_in_record": GFZ_INDEX.rstrip("/") in html,
                    "publisher_primary_link_present": "https://dataservices.gfz.de/landing-page-downloads/3/primary" in html}
        links = re.findall(r'href="([^"<>]+)"', html)
        return {"listed_exact_file": GFZ_FILENAME in links}
    raw = json.loads(body)
    if kind == "doi":
        attrs = raw["data"]["attributes"]
        fields = ("doi", "titles", "version", "dates", "rightsList", "relatedIdentifiers")
        return {field: attrs[field] for field in fields}
    if kind in {"paper", "bird_paper"}:
        article = raw["message"]
        fields = ("DOI", "title", "type", "published")
        selected_dois = {"10.1126/sciadv.1600377", "10.5880/gfz.1.4.2016.001"}
        selected = [entry for entry in article.get("reference", [])
                    if entry.get("DOI", "").casefold() in selected_dois]
        return {field: article[field] for field in fields} | {
            "exact_selected_references": [{"doi": entry["DOI"], "citation_key": entry["key"]} for entry in selected],
        }
    if kind == "dryad_dataset":
        fields = ("identifier", "versionNumber", "versionStatus", "publicationDate", "visibility", "license", "relatedWorks")
        return {field: raw[field] for field in fields} | {"official_version_path": raw["_links"]["stash:version"]["href"]}
    if kind == "dryad_version":
        fields = ("versionNumber", "versionStatus", "publicationDate", "lastModificationDate", "visibility")
        return {field: raw[field] for field in fields} | {"official_file_list": raw["_links"]["stash:files"]["href"]}
    rows = raw["_embedded"]["stash:files"]
    return {"total": raw["total"], "files": [{"name": entry["path"], "size": entry["size"], "digest": entry["digest"],
                                             "digest_type": entry["digestType"],
                                             "metadata_path": entry["_links"]["self"]["href"],
                                             "official_download_path": entry["_links"]["stash:download"]["href"],
                                             "version_path": entry["_links"]["stash:version"]["href"]} for entry in rows]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(req, timeout=16) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in
                                  ("Content-Length", "Content-Type", "Content-Disposition", "ETag", "Last-Modified")
                                  if field in response.headers}
            if method == "GET":
                content_type = response.headers.get("Content-Type", "").lower()
                expected_type = (content_type.startswith("text/html") if kind in {"gfz_owner", "gfz_index"}
                                 else "json" in content_type)
                if not expected_type:
                    receipt["note"] = "Unexpected public metadata media type; body unread"
                    return receipt
                body = response.read(150001)
                if len(body) > 150000:
                    raise ValueError(f"Oversize public metadata response at {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        loc = urlsplit(error.headers.get("Location", ""))
        if 300 <= error.code < 400 and loc.hostname in {"dataservices.gfz.de", "datapub.gfz.de"}:
            receipt["redirect_host_path"] = [loc.hostname, loc.path]
        error.close()
    except (URLError, TimeoutError) as error:
        receipt["status"] = None
        receipt["network_error"] = type(error).__name__
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as executor:
        result = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0,
                     "observation_location_or_window_records_retained": 0,
                     "sources": result}, ensure_ascii=False, indent=2))
