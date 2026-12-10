#!/usr/bin/env python3
"""Read public metadata and archive headers for the two registered pressure cases."""

import hashlib
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

ARCHIVE = "https://hosted-datasets.gbif.org/datasets/backbone/"
GBIF_KEY = "d7dddbf4-2cf0-4f39-9b2a-bb099caae36c"
RW_SHA = "9ec8af5b5b63970280e0614fbe18fd793e67b25b"
RW_PROJECT = "https://gitlab.com/api/v4/projects/61336882"
RW_RAW = f"https://gitlab.com/crossref/retraction-watch-data/-/raw/{RW_SHA}/"
SOURCES = {
    "GB-01": ("GET", "https://api.gbif.org/v1/dataset/" + GBIF_KEY),
    "GB-02": ("GET", "https://api.datacite.org/dois/10.15468/39omei"),
    "GB-03": ("GET", ARCHIVE + "2023-08-28/"),
    "GB-04": ("GET", ARCHIVE + "2023-08-28/README.html"),
    "GB-05": ("HEAD", ARCHIVE + "2023-08-28/backbone.zip"),
    "GB-06": ("HEAD", ARCHIVE + "current/backbone.zip"),
    "RW-01": ("GET", "https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/"),
    "RW-02": ("GET", "https://www.crossref.org/blog/news-crossref-and-retraction-watch/"),
    "RW-03": ("GET", "https://www.crossref.org/pdfs/retraction-watch-crossref-fully-executed-23-08-2023.pdf"),
    "RW-04": ("GET", RW_PROJECT),
    "RW-05": ("GET", RW_PROJECT + "/repository/branches/main"),
    "RW-06": ("GET", RW_PROJECT + f"/repository/tree?ref={RW_SHA}&per_page=20"),
    "RW-07": ("GET", RW_RAW + "README.md"),
    "RW-08": ("HEAD", RW_PROJECT + f"/repository/files/retraction_watch.csv?ref={RW_SHA}"),
    "RW-09": ("HEAD", RW_RAW + "retraction_watch.csv"),
}
ANCHORS = {
    "GB-03": {
        "dwc_archive_listing": 'href="backbone.zip"',
        "name_change_file_listing": 'href="deleted.txt.gz"',
        "dated_release_readme": 'href="README.html"',
    },
    "GB-04": {"publisher_named_edition": "2023-08-28 edition", "name_matching": "the name matching software"},
    "RW-01": {
        "csv_dataset": "The Retraction Watch database is available in csv format from a git repository",
        "page_footer_applies_to_site_content": "The content of this site is licensed under a Creative Commons Attribution 4.0 International License",
        "other_notice_types_less_complete": "but these are not as comprehensive",
    },
    "RW-02": {
        "public_distribution": "the Retraction Watch database has been acquired by Crossref and made a public resource",
        "public_agreement_link": "retraction-watch-crossref-fully-executed-23-08-2023.pdf",
    },
    "RW-03": {
        "open_under_licensing_terms": "openly available to the public generally under all appropriate licensing terms",
        "as_determined_by_crossref": "if and as determined by Crossref",
    },
    "RW-07": {
        "snapshot_date": "generated on 2026-12-09",
        "retraction_doi": "_RetractionDOI_:",
        "original_paper_doi": "_OriginalPaperDOI_:",
        "assertion_kind": "_RetractionNature_:",
    },
}
RESPONSE_HEADERS = (
    "Content-Length", "Content-Type", "ETag", "Last-Modified", "X-Gitlab-Size",
    "X-Gitlab-Commit-Id", "X-Gitlab-Last-Commit-Id", "X-Gitlab-Blob-Id", "X-Gitlab-Content-Sha256",
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def anchors(ident, body):
    if ident == "RW-03":
        body = subprocess.run(
            ["pdftotext", "-f", "3", "-l", "3", "-layout", "-", "-"], input=body, check=True, capture_output=True
        ).stdout
    text = body.decode("utf-8", errors="replace")
    if ident in {"GB-04", "RW-01", "RW-02"}:
        text = html.unescape(re.sub(r"<[^>]*>", " ", text))
    text = " ".join(text.split())
    locators = {key: phrase in text for key, phrase in ANCHORS[ident].items()}
    if ident == "RW-02":
        locators["public_agreement_link"] = ANCHORS[ident]["public_agreement_link"] in body.decode("utf-8")
    return {"locators_found": locators}


def extract(ident, body):
    if ident in ANCHORS:
        return anchors(ident, body)
    data = json.loads(body)
    if ident == "GB-01":
        return {key: data[key] for key in ("key", "type", "subtype", "doi", "title", "license",
                                           "pubDate", "modified", "endpoints")}
    if ident == "GB-02":
        info = data["data"]["attributes"]
        return {key: info[key] for key in ("doi", "version", "types", "rightsList", "dates")}
    if ident == "RW-04":
        return {key: data[key] for key in ("id", "default_branch", "web_url", "path_with_namespace")}
    if ident == "RW-05":
        return {key: data["commit"][key] for key in ("id", "committed_date", "title")}
    return {"repository_files": [
        {key: entry[key] for key in ("name", "id", "type")} for entry in data
    ]}


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    opener = build_opener(NoRedirect())
    limit = 768 * 1024
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public asset identity audit"})
    try:
        with opener.open(request, timeout=17) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row["headers"] = {key: response.headers[key] for key in RESPONSE_HEADERS if key in response.headers}
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("public documentation exceeds read limit")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **extract(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
    except (URLError, OSError, IndexError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(future.result() for future in futures), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
