#!/usr/bin/env python3
"""Capture two public release descriptions, never distributions or table values."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "NASS-IWMS-2023": (
        "https://www.nass.usda.gov/publications/agcensus/2022/online-resources/farm-and-ranch-irrigation-survey",
        {
            "publication_edition": r"2023 Irrigation and Water Management Survey",
            "survey_unit_area": r"Farms by Acres Irrigated: 2023 and 2018",
            "table7_estimated_use": r"Table 7\. Estimated Quantity of Water Applied By Source: 2023 and 2018",
        },
    ),
    "NOAA-2023-ANNUAL-REVIEW": (
        "https://www.noaa.gov/news/2023-was-worlds-warmest-year-on-record-by-far",
        {
            "expressed_reporting_year": r"2023 was the world[’']s warmest year on record",
            "published_date": r"January 12, 2024",
            "global_physical_result": r"average land and ocean surface temperature in 2023",
        },
    ),
    "NCEI-ANNUAL-ALTERNATIVE": (
        "https://www.ncei.noaa.gov/access/monitoring/monthly-report/national/202313",
        {"visible_annual_subject":r"National Climate Report", "visible_physical_metric":r"temperature"},
    ),
    "NASS-UNCONFIRMED-NEWSROUTE": ("https://www.nass.usda.gov/Newsroom/2024/11-14-2024.php", {}),
    "USGS-WATER-ALTERNATIVE": ("https://pubs.usgs.gov/publication/cir1441", {}),
}
BASIS = {"NASS-IWMS-2023","NOAA-2023-ANNUAL-REVIEW"}
LIMIT = 650_000


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script","style"):
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in ("script","style"):
            self.hidden = False

    def handle_data(self, text):
        if not self.hidden:
            self.parts.append(text)

    def check(self, expressions):
        value = " ".join(" ".join(self.parts).split())
        return {name:bool(re.search(regex,value,re.I)) for name,regex in expressions.items()}


def fetch(item):
    key, (url, expressions) = item
    receipt = {"requested_url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as response:
            receipt.update(http_status=response.status,effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            if not expressions:
                return key, receipt | {"status":"route_reachable_scope_not_verified"}
            data = response.read(LIMIT + 1)
    except HTTPError as error:
        return key, receipt | {"http_status":error.code,"status":"unavailable","error":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key, receipt | {"http_status":None,"status":"unavailable","error":str(error)}
    if len(data) > LIMIT:
        return key, receipt | {"status":"public_response_exceeds_limit"}
    page = VisibleText()
    page.feed(data.decode("utf-8",errors="replace"))
    marks = page.check(expressions)
    status = "scope_located" if marks and all(marks.values()) else "scope_unconfirmed"
    return key, receipt | {"status":status,"response_bytes":len(data),"response_sha256":sha256(data).hexdigest(),
                           "markers":marks,"retention":"Table and subject metadata only; no data values retained."}


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        records = dict(executor.map(fetch,SOURCES.items()))
    print(json.dumps(records,ensure_ascii=False,indent=2))
    if any(records[key]["status"] != "scope_located" for key in BASIS):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
