#!/usr/bin/env python3
"""Locate fixed public grade, nutrition-label, and food-description references."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "AMS-APPLE": ("https://www.ams.usda.gov/grades-standards/apple-grades-standards",
                  {"grade_listing": r"Apple Grades & Standards", "class_label": r"U\.S\. Extra Fancy"}),
    "FDA-LABEL": ("https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label",
                  {"label_purpose": r"How to Understand and Use the Nutrition Facts Label",
                   "serving_basis": r"Serving Size", "declared_daily_value": r"% Daily Value"}),
    "EFSA-LIVE": ("https://www.efsa.europa.eu/en/data/data-standardisation",
                  {"scheme": r"FoodEx2", "identity_function": r"classifying and describing"}),
    "EFSA-DOI": ("https://api.crossref.org/works/10.2903/sp.efsa.2015.EN-804", {}),
    "EFSA-ORIGINAL-LANDING": ("https://www.efsa.europa.eu/en/supporting/pub/en-804", {}),
    "AMS-SLUG-INITIAL": ("https://www.ams.usda.gov/grades-standards/apples-grades-standards", {}),
}
REQUIRED = ("AMS-APPLE", "FDA-LABEL", "EFSA-LIVE", "EFSA-DOI")
LIMIT = 500_000


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.suppressed = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.suppressed = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.suppressed = False

    def handle_data(self, content):
        if not self.suppressed:
            self.parts.append(content)


def fetch(item):
    key, (url, patterns) = item
    data = {"requested_url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=12) as response:
            content = response.read(LIMIT + 1)
            data.update(http_status=response.status, effective_url=response.geturl(),
                        response_bytes=len(content), content_type=response.headers.get_content_type())
    except HTTPError as error:
        return key, data | {"status": "http_unavailable", "http_status": error.code, "error": error.reason}
    except URLError as error:
        return key, data | {"status": "transport_unavailable", "http_status": None, "error": str(error.reason)}
    if len(content) > LIMIT:
        return key, data | {"status": "oversized_public_response"}
    data["sha256"] = sha256(content).hexdigest()
    if key == "EFSA-DOI":
        registration = json.loads(content)["message"]
        fields = {
            "doi": registration.get("DOI"), "title": registration.get("title"),
            "published": registration.get("published", {}).get("date-parts"),
            "publisher": registration.get("publisher"),
        }
        title = " ".join(fields["title"] or [])
        data["fields"] = fields
        data["markers"] = {
            "registered_doi": fields["doi"].casefold() == "10.2903/sp.efsa.2015.en-804",
            "classification_and_version": "classification and description" in title and "revision 2" in title,
        }
    else:
        page = VisibleText()
        page.feed(content.decode("utf-8", errors="replace"))
        text = re.sub(r"\s+", " ", " ".join(page.parts))
        data["markers"] = {name: bool(re.search(pattern, text, re.I)) for name, pattern in patterns.items()}
        if key == "FDA-LABEL":
            date = re.search(r"Content current as of:\s*(\d{2}/\d{2}/\d{4})", text)
            if date:
                data["page_content_date"] = date.group(1)
    data["status"] = "metadata_verified" if data["markers"] and all(data["markers"].values()) else "locator_pending"
    return key, data


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        acquisition = dict(executor.map(fetch, SOURCES.items()))
    print(json.dumps(acquisition, ensure_ascii=False, indent=2))
    if any(acquisition[source]["status"] != "metadata_verified" for source in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
