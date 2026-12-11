#!/usr/bin/env python3
"""Read selected authority cells and safe public records, without data distributions."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from openpyxl import load_workbook

SOURCES = {
    "ABS-ANZSRC": (
        "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx",{}
    ),
    "GEESE-DOI": ("https://api.datacite.org/dois/10.5281/zenodo.17691992",{}),
    "UK-AWC": (
        "https://www.gov.uk/government/groups/animal-welfare-committee-awc",
        {"heading":r"Animal Welfare Committee", "advice_role":r"advises"},
    ),
    "USGS-LIVESTOCK-WATER": (
        "https://www.usgs.gov/water-science-school/science/livestock-water-use",
        {"heading":r"Livestock Water Use","aggregate_scope":r"water withdrawals","reporting_year_context":r"2015"},
    ),
    "EUROBAROMETER-ALTERNATIVE": (
        "https://europa.eu/eurobarometer/surveys/detail/2999",
        {"survey_heading":r"Attitudes of Europeans towards animal welfare"},
    ),
    "WOAH-ALTERNATIVE": (
        "https://www.woah.org/en/what-we-do/animal-health-and-welfare/animal-welfare/",{}
    ),
}
REQUIRED = {"ABS-ANZSRC","GEESE-DOI","UK-AWC","USGS-LIVESTOCK-WATER"}
MAX_BYTES = 700_000


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.segments = []
        self.hide = False

    def handle_starttag(self, tag, attributes):
        if tag in {"script","style"}:
            self.hide = True

    def handle_endtag(self, tag):
        if tag in {"script","style"}:
            self.hide = False

    def handle_data(self, text):
        if not self.hide:
            self.segments.append(text)


def authority(content):
    workbook = load_workbook(BytesIO(content),data_only=True,read_only=True)
    try:
        selected = {
            "Contents":["A2","A4"],
            "Table 3":["B36","C36","C42","D42","C43","D43","B206","C206","C207","D207"],
            "Table 4":["B13","C13","B30","C30"],
        }
        cells = {f"{sheet}!{cell}":workbook[sheet][cell].value
                 for sheet, coordinates in selected.items() for cell in coordinates}
        excluded = workbook["Table 4"]["E30"].value
        cells["Table 4!E30"] = {
            "sha256":sha256(excluded.encode()).hexdigest(),
            "safe_excerpt": next(line.strip() for line in excluded.splitlines()
                                 if "purposes of primary production is included in Group 3003" in line),
        }
        return cells
    finally:
        workbook.close()


def capture(item):
    key, (url, rules) = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=10) as response:
            receipt.update(http_status=response.status,effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            if not rules and key not in REQUIRED:
                return key, receipt | {"status":"scope_unconfirmed"}
            content = response.read(MAX_BYTES+1)
    except HTTPError as error:
        return key, receipt | {"status":"unavailable","http_status":error.code,"detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key, receipt | {"status":"unavailable","http_status":None,"detail":str(error)}
    if len(content) > MAX_BYTES:
        return key, receipt | {"status":"source_oversize"}
    receipt.update(response_sha256=sha256(content).hexdigest(), response_bytes=len(content))
    if key == "ABS-ANZSRC":
        return key, receipt | {"status":"located","cells":authority(content)}
    if key == "GEESE-DOI":
        record = json.loads(content)["data"]["attributes"]
        safe = {"doi":record["doi"],"version":record["version"],"title":record["titles"][0]["title"]}
        found = {
            "data_catalogue":record["types"]["resourceTypeGeneral"] == "Dataset",
            "natural_group_movement": "group flight initiation" in safe["title"].casefold(),
        }
        return key, receipt | {"status":"located" if all(found.values()) else "scope_unconfirmed",
                               "identity":safe,"scope_markers":found}
    page = Page()
    page.feed(content.decode("utf-8",errors="replace"))
    text = " ".join(" ".join(page.segments).split())
    markers = {name:bool(re.search(regex,text,re.I)) for name,regex in rules.items()}
    return key, receipt | {"status":"located" if markers and all(markers.values()) else "scope_unconfirmed",
                           "scope_markers":markers}


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        receipts = dict(pool.map(capture,SOURCES.items()))
    print(json.dumps(receipts,ensure_ascii=False,indent=2))
    if any(receipts[key]["status"] != "located" for key in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
