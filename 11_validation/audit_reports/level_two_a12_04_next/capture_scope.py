#!/usr/bin/env python3
"""Capture public bird census and agricultural production metadata only."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "NEON-RELEASE-2025": "https://api.datacite.org/dois/10.48443/3nka-yg96",
    "USDA-2024-ISSUE": "https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10",
    "USDA-CROP-SERIES": "https://esmis.nal.usda.gov/publication/crop-production-annual-summary",
}
MAX_SIZE = 150_000


class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script","style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"script","style"}:
            self.hidden = False

    def handle_data(self, value):
        if not self.hidden:
            self.values.append(value)


def extract(key, body):
    if key == "NEON-RELEASE-2025":
        source = json.loads(body)["data"]["attributes"]
        titles = [item["title"] for item in source["titles"]]
        fields = {
            "doi":source["doi"],
            "version":source["version"],
            "publication_year":source["publicationYear"],
            "primary_title":titles[0],
        }
        description = " ".join(item["description"] for item in source["descriptions"]).casefold()
        return fields,{
            "specific_release": fields["doi"] == "10.48443/3nka-yg96" and fields["version"] == "RELEASE-2025",
            "bird_point_counts": "breeding landbird point counts" in fields["primary_title"].casefold(),
            "observation_description": "point count" in description and "species" in description,
        }
    parser = Visible()
    parser.feed(body.decode("utf-8",errors="replace"))
    text = " ".join(" ".join(parser.values).split())
    if key == "USDA-2024-ISSUE":
        return {"publication_date":"2025-01-10"},{
            "series_title": bool(re.search(r"Crop Production Annual Summary",text,re.I)),
            "issue_date": bool(re.search(r"Release date Jan 10 2025",text,re.I)),
        }
    return {},{
        "series_title": bool(re.search(r"Crop Production Annual Summary",text,re.I)),
        "production_scope": all(term in text.casefold() for term in ("harvested","yield","production")),
    }


def collect(item):
    key, url = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as source:
            body = source.read(MAX_SIZE+1)
            receipt.update(http_status=source.status,effective_url=source.geturl(),
                           content_type=source.headers.get_content_type(),response_bytes=len(body))
    except HTTPError as error:
        return key,receipt | {"status":"unavailable","http_status":error.code,"detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key,receipt | {"status":"unavailable","http_status":None,"detail":str(error)}
    if len(body) > MAX_SIZE:
        return key,receipt | {"status":"metadata_size_exceeded"}
    fields, checks = extract(key,body)
    return key,receipt | {
        "status":"scope_located" if all(checks.values()) else "scope_pending",
        "response_sha256":sha256(body).hexdigest(),"safe_fields":fields,"markers":checks,
    }


def main():
    with ThreadPoolExecutor(max_workers=3) as executor:
        sources = dict(executor.map(collect,SOURCES.items()))
    print(json.dumps(sources,ensure_ascii=False,indent=2))
    if any(record["status"] != "scope_located" for record in sources.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
