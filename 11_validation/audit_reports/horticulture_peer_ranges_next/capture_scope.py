#!/usr/bin/env python3
"""Capture only two release catalogues and official horticulture references."""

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

NAL = "https://esmis.nal.usda.gov/publication/"
ABS = (
    "https://www.abs.gov.au/statistics/classifications/"
    "australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx"
)
SOURCES = {
    "VEGETABLE-ISSUE": (NAL + "vegetables-annual-summary/2025-02-12",
                        {"title": r"Vegetables Annual Summary", "issued": r"Release date Feb 12 2025"}),
    "VEGETABLE-SERIES": (NAL + "vegetables-annual-summary",
                         {"agricultural_totals": r"vegetable production, use, value, and pricing",
                          "cultivation_unit": r"planted acreage, harvested acreage, and yield per acre"}),
    "POTATO-ISSUE": (NAL + "potato-stocks/2025-12-17-0",
                     {"title": r"Potato Stocks", "issued": r"Release date Dec 17 2025"}),
    "POTATO-SERIES": (NAL + "potato-stocks",
                      {"on_hand_amount": r"quantity of potatoes stored as of the first of the month",
                       "series_also_mentions_loss": r"shrinkage and loss information"}),
    "TOMATO-GRADES": ("https://www.ams.usda.gov/grades-standards/tomato-grades-and-standards",
                      {"standard_title": r"Tomato Grades and Standards", "grade_label": r"U\.S\. No\. 1"}),
    "ABS-HORTICULTURE": (ABS, {}),
    "INITIAL-VEGETABLE-ISSUE": (NAL + "vegetables-annual-summary/2025-02-13", {}),
    "INITIAL-POTATO-ISSUE": (NAL + "potato-stocks/2025-12-15", {}),
}
LIMIT = 650_000


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.suppressed = False
        self.fragments = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.suppressed = True

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.suppressed = False

    def handle_data(self, data):
        if not self.suppressed:
            self.fragments.append(data)


def excel_cells(content):
    workbook = load_workbook(BytesIO(content), data_only=True, read_only=True)
    try:
        ids = {"Contents":("A2","A4"),"Table 3":("B91","C91","B68","C68"),
               "Table 4":("B18","C18","D18","B16","C16")}
        visible = {
            f"{sheet}!{cell}": workbook[sheet][cell].value
            for sheet, coordinates in ids.items() for cell in coordinates
        }
        cell = workbook["Table 4"]["E18"].value
        exclusion = next(line for line in cell.splitlines() if "Group 3006 Food sciences" in line)
        visible["Table 4!E18"] = {"body_sha256":sha256(cell.encode()).hexdigest(), "bounded_clause":exclusion.strip()}
        return visible
    finally:
        workbook.close()


def acquire(item):
    key, (url, expectations) = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=9) as response:
            data = response.read(LIMIT + 1)
            receipt.update(http_status=response.status, effective_url=response.geturl(),
                           content_type=response.headers.get_content_type(), response_bytes=len(data))
    except HTTPError as error:
        return key, receipt | {"status":"unavailable","http_status":error.code,"detail":str(error.reason)}
    except (URLError, TimeoutError) as error:
        return key, receipt | {"status":"unavailable","http_status":None,"detail":str(error)}
    if len(data) > LIMIT:
        return key, receipt | {"status":"too_large"}
    receipt["response_sha256"] = sha256(data).hexdigest()
    if key == "ABS-HORTICULTURE":
        return key, receipt | {"status":"located","cells":excel_cells(data)}
    page = PageText()
    page.feed(data.decode("utf-8", errors="replace"))
    text = " ".join(" ".join(page.fragments).split())
    markers = {name:bool(re.search(pattern,text,re.I)) for name,pattern in expectations.items()}
    return key, receipt | {"status":"located" if markers and all(markers.values()) else "pending",
                           "markers":markers}


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        receipts = dict(executor.map(acquire, SOURCES.items()))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
    if any(row["status"] != "located" for key,row in receipts.items() if not key.startswith("INITIAL-")):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
