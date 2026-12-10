#!/usr/bin/env python3
"""Record public definitions of food claims and survey scope without loading data files."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "CDC-DR1TOT": (
        "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/P_DR1TOT.htm",
        {"document": r"Dietary Interview - Total Nutrient Intakes, First Day \(P_DR1TOT\)",
         "observation_unit": r"from NHANES participants", "reference_period": r"2017-March 2020"},
    ),
    "USDA-WWEIA-TABLES": (
        "https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/food-surveys-research-group/docs/wweia-data-tables/",
        {"archive_page": r"WWEIA Data Tables", "table_group": r"Nutrient Intakes: From Food and Beverages",
         "cycle": r"2017-\s*March 2020 Prepandemic"},
    ),
    "FDA-FOOD-CLAIMS": (
        "https://www.fda.gov/food/food-labeling-nutrition/label-claims-conventional-foods-and-dietary-supplements",
        {"claim_about_quantity": r"characterize the level of a nutrient in a food",
         "claim_about_role": r"structure/function claims may describe the role",
         "claim_unit_basis": r"per serving"},
    ),
    "ISO-SENSORY-LANDING": ("https://www.iso.org/standard/58042.html", {}),
}
MAX_BYTES = 650_000


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = False
        self.words = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = False

    def handle_data(self, text):
        if not self.hidden:
            self.words.append(text)


def capture(item):
    key, (url, checks) = item
    receipt = {"url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=10) as response:
            body = response.read(MAX_BYTES + 1)
            receipt.update(http_status=response.status, effective_url=response.geturl(),
                           response_bytes=len(body), content_type=response.headers.get_content_type())
    except HTTPError as error:
        return key, receipt | {"status": "blocked", "http_status": error.code, "detail": str(error.reason)}
    except (URLError, TimeoutError) as error:
        return key, receipt | {"status": "blocked", "http_status": None, "detail": str(error)}
    if len(body) > MAX_BYTES:
        return key, receipt | {"status": "too_large"}
    page = VisibleText()
    page.feed(body.decode("utf-8", errors="replace"))
    content = " ".join(" ".join(page.words).split())
    receipt["response_sha256"] = sha256(body).hexdigest()
    anchors = {name: bool(re.search(expression, content, re.I)) for name, expression in checks.items()}
    receipt["anchors"] = anchors
    receipt["status"] = "located" if anchors and all(anchors.values()) else "unverified"
    return key, receipt


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        result = dict(executor.map(capture, SOURCES.items()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if any(result[key]["status"] != "located" for key in SOURCES if key != "ISO-SENSORY-LANDING"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
