"""Take scoped receipts for four official publication pages and one authority file."""

import hashlib
import io
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


EPA_BASE = "https://www.epa.gov/national-aquatic-resource-surveys/"
URLS = {
    "fws_release": "https://www.fws.gov/media/status-and-trends-wetlands-conterminous-united-states-2009-2019",
    "epa_2016_results": EPA_BASE + "national-wetland-condition-assessment-2016-results",
    "epa_2016_catalog": EPA_BASE + "reports-and-data-national-wetland-condition-assessment-2016",
    "epa_2016_findings": EPA_BASE + "national-wetlands-condition-assessment-2016-key-findings",
    "anzsrc": "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx",
    "fws_alternate": "https://www.fws.gov/story/2024-03/us-wetlands-diminishing-new-report-shows",
}


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.ignore = False
        self.parts = []
        self.links = []
        self.feed(raw.decode("utf-8", errors="replace"))

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.ignore = True
        if tag == "a":
            self.links.append(dict(attrs).get("href", ""))

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.ignore = False

    def handle_data(self, value):
        if not self.ignore:
            self.parts.extend(value.split())


def anchors(key, raw):
    if key == "anzsrc":
        workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        return {
            "release": workbook["Contents"]["A4"].value.strip(),
            "group_id": str(workbook["Table 3"]["B1034"].value),
            "group": workbook["Table 3"]["C1034"].value.strip(),
            "group_definition": workbook["Table 4"]["D128"].value.strip(),
            "field_id": str(workbook["Table 3"]["C1040"].value),
            "field": workbook["Table 3"]["D1040"].value.strip(),
        }
    page = Page(raw)
    text = " ".join(page.parts)
    lower = text.casefold()
    updated = re.search(r"Last updated on ([A-Z][a-z]+ \d+, \d{4})", text)
    if key == "fws_release":
        return {
            "fixed_title": "Status and Trends of Wetlands in the Conterminous United States 2009 to 2019" in text,
            "publication_date": re.search(r"Publication date (Mar 22, 2024)", text)[1],
            "extent_and_type_change": "changes in wetland area and type between 2009 and 2019" in lower,
            "document_type_report": "type of document report" in lower,
            "media_page_license_label": "media usage rights/license public domain" in lower,
        }
    result = {"page_updated": updated[1] if updated else None}
    if key == "epa_2016_results":
        result.update({
            "fixed_title": "National Wetland Condition Assessment 2016 Results" in text,
            "links_findings": URLS["epa_2016_findings"] in page.links,
            "links_catalog": URLS["epa_2016_catalog"] in page.links,
        })
    if key == "epa_2016_catalog":
        result.update({
            "fixed_title": "Reports and Data - National Wetland Condition Assessment 2016" in text,
            "report_lists_biological_and_physical_condition": (
                "biological, chemical, physical and recreational condition" in lower
            ),
        })
    if key == "epa_2016_findings":
        result.update({
            "fixed_title": "National Wetlands Condition Assessment 2016 Key Findings" in text,
            "vegetation_index_named": "vegetation multimetric indexes" in lower,
            "wetland_area_rated": "wetland area was rated" in lower,
        })
    return result


def fetch(item):
    key, url = item
    fetched_at = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S scope verification"})
    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            raw = response.read()
            return key, {
                "url": url,
                "effective_url": response.url,
                "http_status": response.status,
                "retrieved_at": fetched_at,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "anchors": anchors(key, raw),
            }
    except urllib.error.HTTPError as error:
        return key, {"url": url, "http_status": error.code, "retrieved_at": fetched_at, "message": error.reason}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        result = dict(pool.map(fetch, URLS.items()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
