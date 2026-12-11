"""Capture Dryad component identity and licence metadata without file retrieval."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 110000
DATA = "10.5061/dryad.nc95n"
COMPONENT = DATA + "/1"
ARTICLE = "10.1111/btp.12421"
DRYAD = "https://datadryad.org"
DATA_PATH = "/api/v2/datasets/doi%3A10.5061%2Fdryad.nc95n"
VERSION_PATH = "/api/v2/versions/13369"
FILE_PATH = "/api/v2/files/51074"
SOURCES = {
    "D63-PARENT-REGISTRY": ("GET", "https://api.datacite.org/dois/" + DATA, "application/json"),
    "D63-COMPONENT-REGISTRY": ("GET", "https://api.datacite.org/dois/" + COMPONENT, "application/json"),
    "D63-PARENT-DDS": ("GET", DRYAD + DATA_PATH, "application/json"),
    "D63-FROZEN-VERSION": ("GET", DRYAD + VERSION_PATH, "application/json"),
    "D63-VERSION-FILE-INDEX": ("GET", DRYAD + VERSION_PATH + "/files", "application/json"),
    "D63-FILE-META": ("GET", DRYAD + FILE_PATH, "application/json"),
    "D63-COMPONENT-AS-DATASET": ("GET", DRYAD + DATA_PATH + "%2F1", "application/json"),
    "D63-PARENT-DOI": ("HEAD", "https://doi.org/" + DATA, "text/html"),
    "D63-COMPONENT-DOI": ("HEAD", "https://doi.org/" + COMPONENT, "text/html"),
    "D63-LEGACY-HTTPS": ("HEAD", DRYAD + "/resource/doi:" + COMPONENT, "text/html"),
    "D63-ARTICLE-CROSSREF": ("GET", "https://api.crossref.org/works/" + ARTICLE, "application/json"),
    "D63-WILEY": ("HEAD", "https://onlinelibrary.wiley.com/doi/" + ARTICLE, "text/html"),
    "D63-CC0-DEED": ("GET", "https://creativecommons.org/publicdomain/zero/1.0/deed.en", "text/html"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pick(row, keys):
    return {key: row.get(key) for key in keys}


def file_record(data):
    return {
        **pick(data, ("size", "digest", "digestType", "mimeType", "status")),
        "record_links": {key: data["_links"][key]["href"] for key in ("self", "stash:dataset", "stash:version")},
    }


def project(key, body):
    if key == "D63-CC0-DEED":
        markup = body.decode("utf-8", "replace")
        text = " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())
        return {"copy_distribute_without_asking": "without asking permission" in text,
                "commercial_purposes_covered": "even for commercial purposes" in text}
    data = json.loads(body)
    if key.endswith("-REGISTRY"):
        return pick(data["data"]["attributes"], (
            "doi", "version", "dates", "types", "rightsList", "relatedIdentifiers", "sizes", "url",
        ))
    if key == "D63-ARTICLE-CROSSREF":
        return pick(data["message"], ("DOI", "type", "published-online", "published-print", "license", "resource"))
    if key == "D63-FILE-META":
        return file_record(data)
    if key == "D63-VERSION-FILE-INDEX":
        return {"total": data["total"], "records": [file_record(row) for row in data["_embedded"]["stash:files"]]}
    return {
        **pick(data, ("identifier", "versionNumber", "publicationDate", "lastModificationDate", "license", "storageSize", "relatedWorks")),
        "record_links": {key: row["href"] for key, row in data["_links"].items()
                         if key in {"self", "stash:dataset", "stash:version", "stash:files"}},
    }


def fetch(key):
    method, url, accept = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": accept})
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "metadata exceeded response byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        row["projection_error"] = str(error)
    except HTTPError as error:
        row.update(status=error.code, location=error.headers.get("Location"), server=error.headers.get("Server"))
        error.close()
    except (URLError, OSError) as error:
        row.update(status=None, error=str(error))
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
