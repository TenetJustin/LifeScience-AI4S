#!/usr/bin/env python3
"""Capture public land category definitions and official publication headings."""

import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

OPEN = "https://openknowledge.fao.org/server/api/core/bitstreams/"
SOURCES = {
    "NASS-CENSUS-2022-TABLE-37": (
        "https://www.nass.usda.gov/publications/agcensus/2022/full-report/volume-1-chapter-1-us",
        {"edition":r"2022 Census of Agriculture - Volume 1, Chapter 1: U\.S\. National Level Data",
         "table_37":r"Table 37\. Specified Fruits and Nuts by Acres: 2022 and 2017"},
    ),
    "FAO-FRA-2025-REPORT": (
        OPEN + "2dee6e93-1988-4659-aa89-30dd20b43b15/content/cd6709en.html",
        {"edition":r"Global Forest Resources Assessment 2025",
         "forest_extent":r"Forest extent and change", "forest_area":r"Forest area",
         "distinct_woody_cover_category":r"Other land with tree cover"},
    ),
    "FAO-FRA-2025-TERMS": (OPEN + "a6e225da-4a31-4e06-818d-ca3aeadfd635/content",{}),
    "FAO-FRA-TERMS-LEGACY": ("https://www.fao.org/3/cc4691en/cc4691en.pdf",{}),
    "FAO-FRA-REPORT-MARKETING": ("https://www.fao.org/forest-resources-assessment/past-assessments/fra-2025/en",{}),
}
REQUIRED = {"NASS-CENSUS-2022-TABLE-37","FAO-FRA-2025-REPORT","FAO-FRA-2025-TERMS"}
LIMIT = 900_000


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fragments = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script","style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"script","style"}:
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.fragments.append(data)


def term_excerpts(content):
    output = subprocess.run(
        ["pdftotext","-f","9","-l","15","-layout","-","-"],input=content,capture_output=True,check=True,
    ).stdout.decode()
    pages = [" ".join(page.split()) for page in output.split("\f")]
    warranted = {
        "forest_agricultural_land_exclusion": (9,r"does not include land that is predominantly under agricultural or urban land use"),
        "forest_fruit_tree_exclusion": (9,r"Excludes tree stands in agricultural production systems, such as fruit tree plantations"),
        "other_tree_cover_section": (15,r"1e Other land with tree cover"),
        "other_tree_cover_fruit_tree_scope": (15,r"Includes tree stands in agricultural production systems, such as fruit tree plantations"),
    }
    results = {}
    for key, (page, expression) in warranted.items():
        item = re.search(expression,pages[page-9],re.I)
        results[key] = {"pdf_page":page,"excerpt":item.group() if item else None}
    return results


def capture(item):
    key,(url,expected) = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as source:
            receipt.update(http_status=source.status,effective_url=source.geturl(),content_type=source.headers.get_content_type())
            if key not in REQUIRED:
                return key, receipt | {"status":"route_reachable_scope_not_checked"}
            body = source.read(LIMIT+1)
    except HTTPError as error:
        return key, receipt | {"status":"unavailable","http_status":error.code,"detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key, receipt | {"status":"unavailable","http_status":None,"detail":str(error)}
    if len(body) > LIMIT:
        return key, receipt | {"status":"document_exceeds_limit"}
    receipt.update(response_sha256=sha256(body).hexdigest(),response_bytes=len(body))
    if key == "FAO-FRA-2025-TERMS":
        excerpts = term_excerpts(body)
        return key, receipt | {"status":"located" if all(x["excerpt"] for x in excerpts.values()) else "scope_unconfirmed",
                               "scope_excerpts":excerpts}
    page = Page()
    page.feed(body.decode("utf-8",errors="replace"))
    text = " ".join(" ".join(page.fragments).split())
    anchors = {name:bool(re.search(pattern,text,re.I)) for name,pattern in expected.items()}
    return key, receipt | {"status":"located" if all(anchors.values()) else "scope_unconfirmed","anchors":anchors}


def main():
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = dict(executor.map(capture,SOURCES.items()))
    print(json.dumps(results,ensure_ascii=False,indent=2))
    if any(results[key]["status"] != "located" for key in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
