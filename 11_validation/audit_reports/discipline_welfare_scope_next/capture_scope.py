#!/usr/bin/env python3
"""Capture bibliographic and publication-role assertions without loading research data."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

DOI = "10.3389/fanim.2026.1807554"
FRONTIERS = f"https://www.frontiersin.org/journals/animal-science/articles/{DOI}/abstract"
SOURCES = {
    "WELFARE-PUBLISHER-CITATION": FRONTIERS,
    "WELFARE-PUBLISHER-DEPOSIT": f"https://api.crossref.org/works/{DOI}",
    "UK-AWC-ADVICE": "https://www.gov.uk/government/groups/animal-welfare-committee-awc",
    "USDA-MILK-PRODUCTION-SERIES": "https://esmis.nal.usda.gov/publication/milk-production",
    "USDA-MILK-PRODUCTION-EDITION": "https://esmis.nal.usda.gov/publication/milk-production/2026-11-20",
}
MAX_TEXT = 200_000
CITATION_PREFIX_BYTES = 65_536


class PublicMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = []
        self.citations = {}
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script","style"):
            self.hidden = True
        if tag == "meta":
            record = dict(attrs)
            key = record.get("name")
            if key in {"citation_title","citation_doi","citation_publication_date"}:
                self.citations[key] = record.get("content")

    def handle_endtag(self, tag):
        if tag in ("script","style"):
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.values.append(data)

    def text(self):
        return " ".join(" ".join(self.values).split())


def facts(key, blob):
    if key == "WELFARE-PUBLISHER-DEPOSIT":
        published = json.loads(blob)["message"]
        title = published["title"][0]
        document = PublicMetadata()
        document.feed(published["abstract"])
        abstract = document.text()
        safe_fields = {"doi":published["DOI"],"title":title,"issued":published["published"]["date-parts"],"type":published["type"]}
        checks = {
            "longitudinal_group_assessment": all(word in title.casefold() for word in ("group-level","behavioural assessment","longitudinal")),
            "observed_group": bool(re.search(r"dairy cattle were monitored",abstract,re.I)),
            "reported_scores_change": bool(re.search(r"component scores varied over time",abstract,re.I)),
            "reported_results": "These results suggest" in abstract,
        }
        return safe_fields,checks
    html = PublicMetadata()
    html.feed(blob.decode("utf-8",errors="replace"))
    if key == "WELFARE-PUBLISHER-CITATION":
        title = html.citations.get("citation_title","")
        return html.citations,{
            "stable_doi":html.citations.get("citation_doi") == DOI,
            "published_date_present":html.citations.get("citation_publication_date") == "2026/04/17",
            "group_level_title":"group-level" in title.casefold() and "longitudinal" in title.casefold(),
        }

    body = html.text().casefold()
    if key == "UK-AWC-ADVICE":
        return {},{"committee":"animal welfare committee" in body,"advisory_role":"advises" in body}
    if key == "USDA-MILK-PRODUCTION-SERIES":
        return {},{"production_series":"milk production" in body,"production_unit":"production per cow" in body,
                   "inventory_unit":"number of milk cows" in body}
    return {"issue_date":"2026-11-20"},{"dated_issue":"nov 20 2026" in body and "milk production" in body}


def fetch(item):
    key,url = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as response:
            receipt.update(http_status=response.status,effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            citation_only = key == "WELFARE-PUBLISHER-CITATION"
            content = response.read(CITATION_PREFIX_BYTES if citation_only else MAX_TEXT+1)
    except HTTPError as error:
        return key,receipt | {"status":"unavailable","http_status":error.code,"error":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key,receipt | {"status":"unavailable","http_status":None,"error":str(error)}
    if not citation_only and len(content) > MAX_TEXT:
        return key,receipt | {"status":"metadata_too_large"}
    receipt.update(response_sha256=sha256(content).hexdigest(),bytes_read=len(content),
                   hash_scope="citation_prefix_bytes" if citation_only else "complete_metadata_response")
    fields, checks = facts(key,content)
    return key,receipt | {"status":"located" if all(checks.values()) else "scope_pending","safe_fields":fields,"markers":checks}


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        collection = dict(pool.map(fetch,SOURCES.items()))
    print(json.dumps(collection,ensure_ascii=False,indent=2))
    if any(receipt["status"] != "located" for receipt in collection.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
