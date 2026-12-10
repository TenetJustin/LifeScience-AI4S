#!/usr/bin/env python3
"""Locate official SDG indicator definitions without opening any underlying data."""

import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "UNSD-1231A": "https://unstats.un.org/sdgs/metadata/files/Metadata-12-03-01A.pdf",
    "UNSD-1231B": "https://unstats.un.org/sdgs/metadata/files/Metadata-12-03-01B.pdf",
    "FAO-INDICATOR-PAGE": "https://www.fao.org/sustainable-development-goals-data-portal/data/indicators/1231-global-food-losses/en",
    "UNEP-2024-LANDING": "https://www.unep.org/resources/publication/food-waste-index-report-2024",
}
LOCKED = {
    "UNSD-1231A": {
        "series": (1, r"AG_FLS_INDEX - Global food loss index"),
        "custodian": (1, r"Food and Agriculture Organization"),
        "percentages_distinguished": (1, r"ratio of Food Loss Percentages"),
        "before_retail": (2, r"up to but not including the retail level"),
        "postharvest_boundary": (2, r"starts on the production site with postharvest/slaughter/catch"),
        "preharvest_excluded": (2, r"Pre-harvest losses are out of scope"),
        "country_exception": (2, r"Harvest losses can be included in the index at the country level only"),
        "base_index": (3, r"comparison to a base 100, it therefore no unit of"),
    },
    "UNSD-1231B": {
        "per_capita_series": (1, r"AG_FOOD_WST_PC - Food waste per capita"),
        "custodian": (3, r"The United Nations Environment Programme"),
        "sector_retail": (1, r"retail and other distribution of food"),
        "sector_food_service": (1, r"food service"),
        "sector_household": (1, r"and households"),
        "associated_inedible_parts": (1, r"Food waste is food and associated inedible parts"),
        "packaging_excluded": (2, r"Inedible parts” do not include packaging"),
        "index_relative_to_baseline": (5, r"divided by food waste per capita in a baseline year"),
    },
}
MAX_BYTES = 650_000


def scope_pdf(key, body):
    conversion = subprocess.run(
        ["pdftotext", "-f", "1", "-l", "5", "-layout", "-", "-"],
        input=body, capture_output=True, check=True,
    )
    pages = [" ".join(text.split()) for text in conversion.stdout.decode("utf-8").split("\f")]
    matches = {}
    for field, (page_number, expression) in LOCKED[key].items():
        match = re.search(expression, pages[page_number-1], flags=re.I)
        matches[field] = {"page": page_number, "found": bool(match)}
    version_date = re.search(r"Last updated:\s*(\d{4}-\d{2}-\d{2})", pages[0], flags=re.I)
    return matches, version_date.group(1) if version_date else None


def capture(item):
    key, url = item
    receipt = {"requested_url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=10) as response:
            receipt.update(http_status=response.status, effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            if key not in LOCKED:
                return key, receipt | {"status": "companion_page_reachable", "scope": "No report body or underlying data opened."}
            body = response.read(MAX_BYTES + 1)
    except HTTPError as error:
        return key, receipt | {"http_status": error.code, "status": "http_unavailable", "detail": str(error.reason)}
    except (URLError, TimeoutError) as error:
        return key, receipt | {"http_status": None, "status": "unavailable", "detail": str(error)}
    if len(body) > MAX_BYTES:
        return key, receipt | {"status": "metadata_pdf_exceeds_limit"}
    markers, updated = scope_pdf(key, body)
    status = "official_definition_located" if updated and all(item["found"] for item in markers.values()) else "scope_pending"
    return key, receipt | {"status": status, "document_last_updated": updated, "response_bytes": len(body),
                           "response_sha256": sha256(body).hexdigest(), "scope_markers": markers,
                           "retention": "Public indicator definition only; original PDF bytes not retained here."}


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        receipts = dict(executor.map(capture, SOURCES.items()))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
    if any(receipts[key]["status"] != "official_definition_located" for key in LOCKED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
