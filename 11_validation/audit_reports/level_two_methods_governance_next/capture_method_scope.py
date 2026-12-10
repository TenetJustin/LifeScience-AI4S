#!/usr/bin/env python3
"""Locate public methodology recommendations and a published implementation report."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SHACL = "https://www.w3.org/TR/2017/REC-shacl-20170720/"
IMPL = "https://w3c.github.io/data-shapes/data-shapes-test-suite/"
RDA_DOI = "10.15497/rda00050"
SOURCES = {
    "SHACL-RECOMMENDATION": SHACL,
    "SHACL-IMPLEMENTATION-REPORT": IMPL,
    "RDA-RECOMMENDATION-REGISTRY": f"https://api.datacite.org/dois/{RDA_DOI}",
    "RDA-NATIVE-EDITION": "https://zenodo.org/api/records/3909563",
    "INITIAL-SHACL-REPORT-SLUG": "https://w3c.github.io/data-shapes/implementation-report/",
    "NIST-ADJACENT-DOI": "https://doi.org/10.6028/NIST.SP.1500-18r2",
}
OPTIONAL = {"INITIAL-SHACL-REPORT-SLUG","NIST-ADJACENT-DOI"}
CAP = 700_000


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = False
        self.parts = []
        self.current_href = None
        self.text_of_link = []
        self.link_by_title = {}

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = True
        if tag == "a":
            self.current_href = dict(attrs).get("href")
            self.text_of_link = []

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = False
        if tag == "a" and self.current_href:
            title = " ".join(" ".join(self.text_of_link).split()).casefold()
            self.link_by_title.setdefault(title, set()).add(self.current_href)
            self.current_href = None

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)
            if self.current_href:
                self.text_of_link.append(data)

    def checks(self, expressions):
        normalized = " ".join(" ".join(self.parts).split())
        return {key:bool(re.search(pattern,normalized,re.I)) for key,pattern in expressions.items()}


def record_scope(key, content):
    if key == "RDA-RECOMMENDATION-REGISTRY":
        raw = json.loads(content)["data"]["attributes"]
        description = " ".join(item["description"] for item in raw["descriptions"])
        fields = {
            "doi":raw["doi"],"version":raw["version"],"type":raw["types"]["resourceType"],
            "publisher":raw["publisher"],"publication_year":raw["publicationYear"],
        }
        checks = {
            "registered_recommendation":fields["type"] == "Recommendation" and fields["doi"] == RDA_DOI,
            "indicator_framework": all(word in description.casefold() for word in ("indicators","priorities","evaluation")),
        }
        return {"fields":fields,"scope_markers":checks}
    if key == "RDA-NATIVE-EDITION":
        raw = json.loads(content)["metadata"]
        fields = {k:raw[k] for k in ("doi","version","publication_date","title")}
        checks = {"native_doi":fields["doi"] == RDA_DOI,
                  "guidelines": "specification and guidelines" in fields["title"].casefold()}
        return {"fields":fields,"scope_markers":checks}

    parsed = Document()
    parsed.feed(content.decode("utf-8",errors="replace"))
    if key == "SHACL-RECOMMENDATION":
        checks = parsed.checks({
            "dated_recommendation":r"W3C Recommendation 20 July 2017",
            "validation_objects":r"validating RDF graphs against a set of conditions",
            "validation_report":r"Validation Report",
        })
        checks["linked_implementation_report"] = IMPL in parsed.link_by_title.get("implementation report",set())
        return {"fields":{"publication_date":"2017-07-20","publication_stage":"W3C Recommendation"},
                "scope_markers":checks}
    checks = parsed.checks({
        "implementation_report":r"SHACL Test Suite and Implementation Report",
        "actual_submitted_results":r"lists test results from implementations that have submitted their test results",
        "outcome_rows":r"passed passed passed passed failed",
        "validation_report_subject":r"produces a specified validation report",
    })
    return {"fields":{"edition":None,"snapshot_type":"official_markup_report"},"scope_markers":checks}


def acquire(item):
    key, url = item
    receipt = {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as response:
            receipt.update(http_status=response.status,effective_url=response.geturl(),
                           content_type=response.headers.get_content_type())
            if key in OPTIONAL:
                return key, receipt | {"status":"reachable_scope_not_checked"}
            body = response.read(CAP + 1)
    except HTTPError as error:
        return key, receipt | {"status":"unavailable","http_status":error.code,"detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key, receipt | {"status":"unavailable","http_status":None,"detail":str(error)}
    if len(body) > CAP:
        return key, receipt | {"status":"public_source_oversize"}
    scope = record_scope(key,body)
    return key, receipt | {
        "response_sha256":sha256(body).hexdigest(),"response_bytes":len(body),
        "status":"located" if all(scope["scope_markers"].values()) else "scope_pending",
        **scope,
    }


def main():
    with ThreadPoolExecutor(max_workers=5) as executor:
        captures = dict(executor.map(acquire,SOURCES.items()))
    print(json.dumps(captures,ensure_ascii=False,indent=2))
    if any(row["status"] != "located" for key,row in captures.items() if key not in OPTIONAL):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
