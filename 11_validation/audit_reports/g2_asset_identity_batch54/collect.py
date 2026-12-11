"""Capture only Dryad catalogue and publication metadata for the fixed record."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


DATA = "10.5061/dryad.53p48"
COMPONENT = DATA + "/1"
ARTICLE = "10.1111/ecog.02306"
DRYAD = "https://datadryad.org"
DATA_PATH = "/api/v2/datasets/doi%3A10.5061%2Fdryad.53p48"
VERSION_PATH = "/api/v2/versions/16285"
FILE_PATH = "/api/v2/files/56821"
LIMIT = 120000
SOURCES = {
    "D54-REGISTRY-DATA": ("GET", "https://api.datacite.org/dois/" + DATA),
    "D54-REGISTRY-COMPONENT": ("GET", "https://api.datacite.org/dois/" + COMPONENT),
    "D54-DRYAD-DATA": ("GET", DRYAD + DATA_PATH),
    "D54-DRYAD-VERSION": ("GET", DRYAD + VERSION_PATH),
    "D54-DRYAD-LIST": ("GET", DRYAD + VERSION_PATH + "/files"),
    "D54-DRYAD-FILE": ("GET", DRYAD + FILE_PATH),
    "D54-ARTICLE": ("GET", "https://api.crossref.org/works/" + ARTICLE),
    "D54-COMPONENT-DOI": ("HEAD", "https://doi.org/" + COMPONENT),
    "D54-COMPONENT-HTTPS": ("HEAD", DRYAD + "/resource/doi:" + COMPONENT),
    "D54-WILEY": ("HEAD", "https://nsojournals.onlinelibrary.wiley.com/doi/" + ARTICLE),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fields_of(source, names):
    return {name: source.get(name) for name in names}


def project_file(source):
    result = fields_of(source, ("path", "size", "digest", "digestType", "mimeType", "status"))
    result["record_links"] = {name: source["_links"][name]["href"] for name in ("self", "stash:dataset", "stash:version")}
    return result


def project(key, body):
    source = json.loads(body)
    if key.startswith("D54-REGISTRY-"):
        return fields_of(source["data"]["attributes"], (
            "doi", "titles", "types", "publisher", "version", "publicationYear", "url",
            "relatedIdentifiers", "rightsList", "dates", "sizes",
        ))
    if key == "D54-ARTICLE":
        return fields_of(source["message"], (
            "DOI", "title", "type", "published-online", "published-print", "volume", "issue", "page", "license", "resource",
        ))
    if key == "D54-DRYAD-LIST":
        return {"total": source["total"], "records": [project_file(row) for row in source["_embedded"]["stash:files"]]}
    if key == "D54-DRYAD-FILE":
        return project_file(source)
    result = fields_of(source, (
        "identifier", "versionNumber", "publicationDate", "lastModificationDate", "versionStatus",
        "license", "storageSize", "relatedWorks",
    ))
    result["record_links"] = {
        name: link["href"] for name, link in source["_links"].items()
        if name in {"self", "stash:dataset", "stash:version", "stash:files"}
    }
    return result


def fetch(key):
    method, url = SOURCES[key]
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirect_followed": False,
    }
    request = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit",
        "Accept": "text/html" if method == "HEAD" else "application/json",
    })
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
        receipts = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
