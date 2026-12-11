"""Collect the fixed public citation and catalogue receipts for P03-27."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 524288
DATACITE = "https://api.datacite.org/dois"
TRY = "https://www.try-db.org/TryWeb/"
ARTICLE_DOI = "10.1111/gcb.14904"
QUERIES = {
    "T49-TITLE": 'titles.title:"TRY Plant Trait Database"',
    "T49-DATASET": 'titles.title:"TRY Plant Trait Database" AND types.resourceTypeGeneral:Dataset',
    "T49-V7": 'titles.title:("TRY Plant Trait Database" AND "Version 7")',
}
SOURCES = {
    "T49-HOME": ("GET", TRY + "Home.php"),
    "T49-REQUEST": ("GET", TRY + "Prop0.php"),
    "T49-ARCHIVE": ("GET", TRY + "Data.php"),
    "T49-IPG": ("HEAD", TRY + "TRY_Intellectual_Property_Guidelines.pdf"),
    "T49-CROSSREF": ("GET", "https://api.crossref.org/works/" + ARTICLE_DOI),
    "T49-PROBE-6": ("GET", DATACITE + "/10.17871/TRY.6"),
    "T49-PROBE-7": ("GET", DATACITE + "/10.17871/TRY.7"),
    "T49-RESOLVER-PROBE-7": ("HEAD", "https://doi.org/10.17871/TRY.7"),
    **{
        key: ("GET", DATACITE + "?" + urlencode({"query": query, "page[size]": 10}))
        for key, query in QUERIES.items()
    },
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def project_registry_row(row):
    attr = row["attributes"]
    return {
        key: attr.get(key)
        for key in (
            "doi", "titles", "publisher", "publicationYear", "version", "types",
            "rightsList", "relatedIdentifiers",
        )
    }


def project_response(key, body):
    if key in QUERIES:
        data = json.loads(body)
        return {
            "query": QUERIES[key],
            "meta": data["meta"],
            "rows": [project_registry_row(row) for row in data["data"]],
        }
    if key.startswith("T49-PROBE-"):
        return project_registry_row(json.loads(body)["data"])
    if key == "T49-CROSSREF":
        msg = json.loads(body)["message"]
        return {
            field: msg.get(field)
            for field in (
                "DOI", "title", "type", "publisher", "published-online", "journal-issue",
                "container-title", "volume", "issue", "page", "relation", "license",
            )
        }
    source = body.decode("utf-8", "replace")
    if key == "T49-HOME":
        announcement = re.search(r"TRY Version 7 Released</b> \((\d{4}-\d\d-\d\d)\)", source)
        citation_link = re.search(r"https://[^'\"\s<>]+/doi/full/10\.1111/gcb\.14904", source)
        return {
            "announcement_heading_date": announcement.group(1) if announcement else None,
            "article_doi_link": citation_link.group() if citation_link else None,
        }
    normalized = " ".join(re.sub(r"<[^>]+>", " ", source).split()).lower()
    return {
        "mentions_file_archive": "file archive" in normalized,
        "mentions_registration": "regist" in normalized,
        "mentions_request": "request" in normalized,
    }


def fetch(key, method, url):
    item = {
        "method": method,
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "followed_redirect": False,
    }
    request = Request(
        url,
        headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": "application/json"},
        method=method,
    )
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=10) as response:
            item.update(
                status=response.status,
                content_type=response.headers.get("Content-Type"),
                reported_content_length=response.headers.get("Content-Length"),
            )
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    item["projection_error"] = "public metadata exceeded byte bound"
                else:
                    item.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        item["metadata"] = project_response(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        item["projection_error"] = str(error)
    except HTTPError as error:
        item.update(
            status=error.code,
            location=error.headers.get("Location"),
            server=error.headers.get("Server"),
            proxy_reason=error.headers.get("X-Mitmproxy-Blocked-Reason"),
        )
        error.close()
    except (URLError, TimeoutError, OSError) as error:
        item.update(status=None, error=str(error))
    return item


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        work = {key: pool.submit(fetch, key, *request) for key, request in SOURCES.items()}
        receipts = {key: future.result() for key, future in work.items()}
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
