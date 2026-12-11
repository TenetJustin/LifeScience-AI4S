"""Capture only fixed public classifications and report metadata in memory."""

import hashlib
import io
import json
import re
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


BASE = "https://www.epa.gov/national-aquatic-resource-surveys/"
URLS = {
    "anzsrc": "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx",
    "epa_report": "https://nationallakesassessment.epa.gov/webreport/",
    "epa_findings": BASE + "national-lakes-assessment-2022-key-findings",
    "epa_catalog": BASE + "reports-and-data-national-lakes-assessment-2022",
    "unsd": "https://unstats.un.org/sdgs/metadata/files/Metadata-06-04-02.pdf",
}


class Page(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.tag = None
        self.text = []
        self.headings = []
        self.links = []
        self.description = ""
        self.feed(body.decode("utf-8", errors="replace"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6", "script", "style"}:
            self.tag = tag
        if tag == "a":
            self.links.append(values.get("href", ""))
        if tag == "meta" and values.get("name") == "description":
            self.description = values.get("content", "")

    def handle_endtag(self, tag):
        if tag == self.tag:
            self.tag = None

    def handle_data(self, data):
        value = " ".join(data.split())
        if value and self.tag not in {"script", "style"}:
            self.text.append(value)
            if self.tag:
                self.headings.append(value)


def anchors(key, body):
    if key == "anzsrc":
        workbook = load_workbook(io.BytesIO(body), read_only=True, data_only=True)
        return {
            "release": workbook["Contents"]["A4"].value.strip(),
            "field_code": str(workbook["Table 3"]["C148"].value),
            "field_label": workbook["Table 3"]["D148"].value.strip(),
            "group_code": str(workbook["Table 4"]["B24"].value),
            "group_definition": workbook["Table 4"]["D24"].value.strip(),
        }
    if key == "unsd":
        text = subprocess.run(
            ["pdftotext", "-f", "1", "-l", "2", "-layout", "-", "-"],
            input=body, capture_output=True, check=True,
        ).stdout.decode()
        page_one, page_two, *_ = text.split("\f")
        first = " ".join(page_one.split())
        second = " ".join(page_two.split()).casefold()
        return {
            "revision": re.search(r"Last updated: (\d{4}-\d{2}-\d{2})", first)[1],
            "indicator": "6.4.2" if "Indicator 6.4.2: Level of water stress" in first else None,
            "series": "ER_H2O_STRESS" if "ER_H2O_STRESS" in first else None,
            "withdrawal_relative_to_resources": "freshwater withdrawal as a proportion of available freshwater resources" in first.casefold(),
            "environmental_flow_adjustment": "after taking into account environmental flow requirements" in second,
        }
    page = Page(body)
    text = " ".join(page.text)
    lower = text.casefold()
    if key == "epa_report":
        return {
            "title_confirmed": "The Fourth Collaborative Survey of Lakes in the United States" in text,
            "citation": re.search(r"EPA\s+841-R-24-006", text)[0],
            "survey_year": 2022 if "2022 condition" in lower else None,
            "public_citation_year": 2024 if "Environmental Protection Agency. 2024." in text else None,
            "page_date_label": "08/14/2024" if "08/14/2024" in text else None,
            "benthic_and_habitat_roles": "benthic macroinvertebrates" in lower and "physical habitat" in lower,
        }
    return {
        "visible_title_current": any("National Lakes Assessment 2022" in item for item in page.headings),
        "head_description_has_2017": "2017" in page.description,
        "links_report": URLS["epa_report"] in page.links,
        "public_findings_distinguish_habitat_and_benthos": (
            "benthic macroinvertebrate communities" in lower and "physical habitat" in lower
        ) if key == "epa_findings" else None,
    }


def fetch(item):
    key, url = item
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S scope verification"})
    with urllib.request.urlopen(request, timeout=16) as response:
        source = response.read()
        return key, {
            "url": url,
            "effective_url": response.url,
            "http_status": response.status,
            "retrieved_at": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
            "bytes": len(source),
            "sha256": hashlib.sha256(source).hexdigest(),
            "anchors": anchors(key, source),
        }


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        result = dict(pool.map(fetch, URLS.items()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
