#!/usr/bin/env python3
"""Capture official summary scopes and metadata, without retaining tables or statistics."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

GOV = "https://www.gov.uk/government/statistics/"
SUPPLY = GOV + (
    "united-kingdom-food-security-report-2024/"
    "united-kingdom-food-security-report-2024-theme-2-uk-food-supply-sources"
)
FAMILY = GOV + "family-food-fye-2023/family-food-fye-2023"
SOURCES = {
    "DEFRA-UKFSR-2024-THEME-2": (
        SUPPLY, {
            "title":r"Theme 2: UK Food Supply Sources",
            "scope_locator":r"2\.1\.1 Overall sources of UK food",
            "ratio_locator":r"Figure 2\.1\.1a: UK food production to supply ratio, 2003 to 2023",
            "valuation_basis":r"farmgate value of raw food production divided by the value of raw food for human consumption",
            "cited_household_reference":r"Family Food Report, 2023",
        },
    ),
    "DEFRA-FAMILY-FOOD-FYE-2023": (
        FAMILY, {
            "title":r"Family Food FYE 2023",
            "reference_period":r"April 2022 to March 2023",
            "purchases_table":r"Table 2\.1: Quantities of household purchases of food and drink in the UK",
            "purchase_units":r"Grams per person per week, except for liquids in millilitres, and eggs \(number\)",
        },
    ),
    "FAMILY-FOOD-INITIAL-SLUG": (GOV + "family-food-202223/family-food-202223",{}),
}
REQUIRED = set(SOURCES)-{"FAMILY-FOOD-INITIAL-SLUG"}
CAP = 680_000


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = []
        self.publisher_metadata = {}
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script","style"}:
            self.hidden = True
        if tag == "meta":
            raw = dict(attrs)
            keys = {"govuk:first-published-at","govuk:public-updated-at","govuk:primary-publishing-organisation"}
            if raw.get("name") in keys:
                self.publisher_metadata[raw["name"]] = raw.get("content")

    def handle_endtag(self, tag):
        if tag in {"script","style"}:
            self.hidden = False

    def handle_data(self, text):
        if not self.hidden:
            self.sections.append(text)


def collect(item):
    key,(url,patterns) = item
    raw = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=10) as response:
            raw.update(http_status=response.status,effective_url=response.geturl(),
                       content_type=response.headers.get_content_type())
            if key not in REQUIRED:
                return key, raw | {"status":"route_reachable_scope_not_checked"}
            content = response.read(CAP+1)
    except HTTPError as error:
        return key, raw | {"http_status":error.code,"status":"unavailable","detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key, raw | {"http_status":None,"status":"unavailable","detail":str(error)}
    if len(content) > CAP:
        return key, raw | {"status":"metadata_response_exceeds_limit"}
    page = Document()
    page.feed(content.decode("utf-8",errors="replace"))
    text = " ".join(" ".join(page.sections).split())
    roles = {label:bool(re.search(phrase,text,re.I)) for label,phrase in patterns.items()}
    return key,raw | {
        "response_bytes":len(content),"response_sha256":sha256(content).hexdigest(),
        "public_metadata":page.publisher_metadata,"anchors":roles,
        "status":"scoped_source_located" if all(roles.values()) else "scope_unconfirmed",
    }


def main():
    with ThreadPoolExecutor(max_workers=3) as pool:
        result = dict(pool.map(collect,SOURCES.items()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if any(result[key]["status"] != "scoped_source_located" for key in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
