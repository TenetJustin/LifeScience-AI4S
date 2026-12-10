#!/usr/bin/env python3
"""Capture safe, public bibliographic and population-table metadata only."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

LIMIT = 500_000
DOI = "10.1073/pnas.1903844116"
SOURCES = {
    "NOAA-MATRILINE": "https://www.fisheries.noaa.gov/species/killer-whale",
    "PMC-ARTICLE": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6936675/",
    "CROSSREF-ARTICLE": f"https://api.crossref.org/works/{DOI}",
    "PNAS-ARTICLE": f"https://www.pnas.org/doi/{DOI}",
    "CENSUS-ACS-B11001": "https://api.census.gov/data/2023/acs/acs5/groups/B11001.json",
}
REQUIRED = {"NOAA-MATRILINE", "PMC-ARTICLE", "CROSSREF-ARTICLE", "CENSUS-ACS-B11001"}


class PublicText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, value):
        if not self.skip:
            self.parts.append(value)

    def matches(self, expressions):
        cleaned = " ".join(" ".join(self.parts).split())
        return {key: bool(re.search(pattern, cleaned, re.I)) for key, pattern in expressions.items()}


def markers(key, content, receipt):
    if key == "CENSUS-ACS-B11001":
        group = json.loads(content)["variables"]
        field = group["B11001_001E"]
        receipt["safe_fields"] = {name: field[name] for name in ("concept", "label", "group")}
        return {
            "aggregate_estimate": field["label"] == "Estimate!!Total:",
            "household_type": field["concept"] == "Household Type (Including Living Alone)",
            "table_code": field["group"] == "B11001",
        }
    if key == "CROSSREF-ARTICLE":
        record = json.loads(content)["message"]
        receipt["safe_fields"] = {
            "doi": record["DOI"],
            "published": record["published"]["date-parts"],
            "type": record["type"],
        }
        return {"article_doi": record["DOI"] == DOI,
                "outcome_title": "survival" in " ".join(record["title"]).casefold()}
    html = PublicText()
    html.feed(content.decode("utf-8", errors="replace"))
    if key == "NOAA-MATRILINE":
        return html.matches({"group_scope": r"matrilineal groups", "dependent_group_type": r"Pods typically consist"})
    return html.matches({
        "article_doi": re.escape(DOI),
        "referenced_annual_census": r"collected annually using photographic censuses",
        "family_relationship_role": r"mother of that daughter",
        "article_outcome": r"improve the survival of their grandoffspring",
    })


def fetch(item):
    key, url = item
    receipt = {"url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=10) as response:
            content = response.read(LIMIT + 1)
            receipt.update(http_status=response.status, effective_url=response.geturl(),
                           response_bytes=len(content), content_type=response.headers.get_content_type())
    except HTTPError as error:
        return key, receipt | {"http_status": error.code, "state": "source_unavailable", "error": error.reason}
    except (URLError, TimeoutError) as error:
        return key, receipt | {"http_status": None, "state": "source_unavailable", "error": str(error)}
    if len(content) > LIMIT:
        return key, receipt | {"state": "oversized_source_response"}
    receipt["response_sha256"] = sha256(content).hexdigest()
    receipt["metadata_checks"] = markers(key, content, receipt)
    receipt["state"] = "located" if all(receipt["metadata_checks"].values()) else "metadata_pending"
    return key, receipt


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        receipts = dict(pool.map(fetch, SOURCES.items()))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
    if any(receipts[source]["state"] != "located" for source in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
