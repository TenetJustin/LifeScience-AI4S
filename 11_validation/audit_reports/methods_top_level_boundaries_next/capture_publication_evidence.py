#!/usr/bin/env python3
"""Capture public publication metadata for the two fixed method/tool examples."""

import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit

PUBLICATIONS = (
    {
        "key": "EDDY4R",
        "doi": "10.5194/gmd-10-3189-2017",
        "publisher_url": "https://gmd.copernicus.org/articles/10/3189/2017/",
        "binding_markers": {
            "release_in_title": r"eddy4R.{0,20}0\.2\.0",
            "method_development": r"systematic development of portable",
            "evaluation_is_part_of_article": r"evaluated for three test applications",
        },
        "declared_scope": "版本化生态观测数据处理方法及测试案例。论文仅用于核定位和主要目的。",
    },
    {
        "key": "TARGETS",
        "doi": "10.21105/joss.02959",
        "publisher_url": "https://joss.theoj.org/papers/10.21105/joss.02959",
        "binding_markers": {
            "pipeline_toolkit": r"function-oriented pipeline toolkit",
            "reproducibility_in_title": r"reproducibility and high.performance computing",
        },
        "declared_scope": "通用 R 流水线工具论文。论文定位未绑定具体生命科学任务的版本或运行评测。",
    },
)
LIMIT = 600_000


class CitationDoi(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = set()

    def handle_starttag(self, tag, attrs):
        metadata = dict(attrs)
        if tag != "meta" or metadata.get("name", "").casefold() != "citation_doi":
            return
        content = metadata.get("content", "").strip()
        address = urlsplit(content)
        value = address.path.removeprefix("/") if address.netloc.casefold() == "doi.org" else content
        self.values.add(value.casefold())


def fetch(url):
    obtained = datetime.now(timezone.utc).isoformat()
    attempt = {"requested_url": url, "retrieved_utc": obtained}
    try:
        with urllib.request.urlopen(url, timeout=12) as response:
            content = response.read(LIMIT + 1)
            attempt |= {
                "http_status": response.status,
                "final_url": response.geturl(),
                "response_bytes": len(content),
                "content_type": response.headers.get_content_type(),
            }
    except urllib.error.HTTPError as error:
        return attempt | {"http_status": error.code, "error": "HTTP error"}, None
    except urllib.error.URLError as error:
        return attempt | {"http_status": None, "error": str(error.reason)}, None
    if len(content) > LIMIT:
        return attempt | {"error": "public metadata response exceeds configured limit"}, None
    return attempt | {"response_sha256": sha256(content).hexdigest()}, content


def capture(publication):
    publisher, body = fetch(publication["publisher_url"])
    registry_url = f"https://api.crossref.org/works/{publication['doi']}"
    crossref, deposit = fetch(registry_url)
    publisher_text = body.decode("utf-8", errors="replace") if body is not None else ""
    checks = {
        name: bool(re.search(pattern, publisher_text, flags=re.I))
        for name, pattern in publication["binding_markers"].items()
    }
    citation = CitationDoi()
    citation.feed(publisher_text)
    checks["citation_doi"] = publication["doi"] in citation.values
    deposited_fields = None
    if deposit is not None:
        record = json.loads(deposit)["message"]
        deposited_fields = {
            "doi": record.get("DOI"),
            "title": record.get("title"),
            "publication_date_parts": record.get("published", {}).get("date-parts"),
            "article_type": record.get("type"),
        }
    established = bool(all(checks.values()) and deposited_fields and deposited_fields["doi"] == publication["doi"])
    return {
        "status": "publication_metadata_verified" if established else "pending",
        "publisher": publisher | {"locator": "Article citation metadata and article title or abstract"},
        "deposit": crossref | {"locator": "Crossref DOI record deposited by the publisher", "fields": deposited_fields},
        "article_markers": checks,
        "declared_scope": publication["declared_scope"],
    }


def main():
    with ThreadPoolExecutor(max_workers=2) as pool:
        captures = list(pool.map(capture, PUBLICATIONS))
    receipts = {publication["key"]: receipt for publication, receipt in zip(PUBLICATIONS, captures)}
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
    if any(receipt["status"] != "publication_metadata_verified" for receipt in receipts.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
