#!/usr/bin/env python3
"""Capture public catalogue roles and journal identity without opening content."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "NLM-CATALOG": ("https://www.ncbi.nlm.nih.gov/nlmcatalog/",
                    {"bibliographic": r"bibliographic data for journals, books"}),
    "MESH-HOME": ("https://www.nlm.nih.gov/mesh/meshhome.html",
                  {"vocabulary": r"controlled and hierarchically-organized vocabulary",
                   "function": r"indexing, cataloging, and searching"}),
    "PLOS-ABOUT": ("https://journals.plos.org/plosone/s/journal-information",
                   {"original_research_submissions": r"welcomes original research submissions",
                    "broad_publisher_scope": r"Multidisciplinary and interdisciplinary research"}),
    "PLOS-ISSN": ("https://api.crossref.org/journals/1932-6203", {}),
    "CROSSREF-CATALOGUE-SCOPE": ("https://www.crossref.org/documentation/retrieve-metadata/rest-api/",
                                 {"scholarly_metadata": r"scholarly metadata"}),
    "EUROPE-PMC-ABOUT": ("https://europepmc.org/about", {}),
    "FAO-AGRIS-ABOUT": ("https://www.fao.org/agris/about", {}),
    "KEW-POWO-ABOUT": ("https://powo.science.kew.org/about", {}),
}
REQUIRED = {"NLM-CATALOG","MESH-HOME","PLOS-ABOUT","PLOS-ISSN","CROSSREF-CATALOGUE-SCOPE"}
CAP = 500_000


class RolesText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = False
        self.found = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.found.append(data)


def capture(item):
    key, (url, expressions) = item
    receipt = {"requested_url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=9) as response:
            receipt.update(http_status=response.status,effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            if key not in REQUIRED:
                return key, receipt | {"status":"route_available_scope_not_verified"}
            body = response.read(CAP + 1)
    except HTTPError as error:
        return key, receipt | {"http_status":error.code,"status":"unavailable","problem":str(error.reason)}
    except (URLError, TimeoutError) as error:
        return key, receipt | {"http_status":None,"status":"unavailable","problem":str(error)}
    if len(body) > CAP:
        return key, receipt | {"status":"metadata_response_oversize"}
    receipt.update(response_bytes=len(body),response_sha256=sha256(body).hexdigest())
    if key == "PLOS-ISSN":
        payload = json.loads(body)
        record = payload["message"]
        receipt["journal_fields"] = {field:record[field] for field in ("title","ISSN","publisher")}
        markers = {"journal_response":payload["message-type"] == "journal",
                   "issn_record": "1932-6203" in record["ISSN"]}
    else:
        page = RolesText()
        page.feed(body.decode("utf-8", errors="replace"))
        normalized = " ".join(" ".join(page.found).split())
        markers = {name: bool(re.search(expr,normalized,re.I)) for name,expr in expressions.items()}
    status = "role_located" if markers and all(markers.values()) else "role_pending"
    return key, receipt | {"status":status,"markers":markers}


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        result = dict(pool.map(capture,SOURCES.items()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if any(result[key]["status"] != "role_located" for key in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
