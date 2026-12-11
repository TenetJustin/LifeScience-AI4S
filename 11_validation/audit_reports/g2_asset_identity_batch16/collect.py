#!/usr/bin/env python3
"""Capture official public metadata for HRS-HCAP and NYC Street Tree Census."""

import hashlib
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

HRS = "https://hrsdata.isr.umich.edu/data-products/"
CR = "https://api.crossref.org/works/"
DC = "https://api.datacite.org/dois/"
NYC = "https://data.cityofnewyork.us/api/views/"
NYC_KEY = "uvpi-gqnh"
NYC_FIELDS = {"tree_id", "tree_dbh", "health", "spc_latin"}
SOURCES = {
    "HCAP-01": ("GET", HRS + "2016-harmonized-cognitive-assessment-protocol-hcap-respondent-and-informant-data"),
    "HCAP-02": ("GET", HRS + "2016-harmonized-cognitive-assessment-protocol-hcap-summary-cognitive-and-functional"),
    "HCAP-03": ("GET", CR + "10.7826/CAQJ5681"),
    "HCAP-04": ("GET", CR + "10.7826/CVDB3973"),
    "HCAP-05": ("HEAD", "https://doi.org/10.7826/CAQJ5681"),
    "HCAP-06": ("HEAD", "https://doi.org/10.7826/CVDB3973"),
    "HCAP-07": ("GET", CR + "10.1001/jamaneurol.2022.3543"),
    "HCAP-08": ("GET", DC + "10.7826/CAQJ5681"),
    "HCAP-09": ("GET", DC + "10.7826/CVDB3973"),
    "TREE-01": ("GET", NYC + NYC_KEY + ".json"),
    "TREE-02": ("GET", NYC + "metadata/v1/" + NYC_KEY),
    "TREE-03": ("GET", NYC + NYC_KEY + "/files/8705bfd6-993c-40c5-8620-0c81191c7e25"),
    "TREE-04": ("HEAD", NYC + NYC_KEY + "/rows.csv?accessType=DOWNLOAD"),
    "TREE-05": ("GET", "https://www.nyc.gov/site/doitt/data/open-data-terms-of-use.page"),
}
RESPONSE_HEADERS = ("Content-Length", "Content-Type", "ETag", "Last-Modified", "X-SODA2-Truth-Last-Modified")
ANCHORS = {
    "HCAP-01": {
        "respondent_release": "Sep 2024 (Final V2.0)",
        "respondent_doi": "10.7826/CAQJ5681",
        "scope": "diagnostic categorizations based on a diagnostic algorithm, sampling weights",
        "requires_granted_access": "Log in to download data files if you have been granted access",
    },
    "HCAP-02": {
        "summary_release": "Sep 2024 (Final V1.0)",
        "summary_doi": "10.7826/CVDB3973",
        "scope": "factor scores and additional cognitive performance and functional performance measures",
        "linked_diagnostic_field": "dementia algorithm diagnostic variable found in the HCAP 2016 Respondent and Informant data file",
        "requires_granted_access": "Log in to download data files if you have been granted access",
    },
    "TREE-03": {
        "direct_tree_measurements": "Tree data collected includes tree species, diameter and perception of health.",
        "observer_assessment": "Indicates the user's perception of tree health.",
        "not_assessed_for_dead_or_stumps": "Field left blank if the tree is dead or stump.",
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fields(ident, data):
    if ident in ANCHORS:
        if ident == "TREE-03":
            data = subprocess.run(
                ["pdftotext", "-layout", "-", "-"], input=data, capture_output=True, check=True
            ).stdout
        value = data.decode("utf-8", errors="replace")
        if ident.startswith("HCAP"):
            value = html.unescape(re.sub(r"<[^>]*>", " ", value))
        value = " ".join(value.split())
        return {"locators_found": {key: phrase in value for key, phrase in ANCHORS[ident].items()}}
    document = json.loads(data)
    if ident in {"HCAP-03", "HCAP-04", "HCAP-07"}:
        record = document["message"]
        return {key: record.get(key) for key in ("DOI", "title", "type", "license", "published", "relation", "resource")}
    if ident == "TREE-01":
        output = {key: document.get(key) for key in ("id", "name", "provenance", "publicationStage", "attribution",
                                                       "createdAt", "rowsUpdatedAt", "viewLastModified", "licenseId")}
        output["attachments"] = document["metadata"]["attachments"]
        output["field_metadata"] = [
            {"field": col["fieldName"], "type": col["dataTypeName"], "description": col.get("description"),
             "non_null_count": col.get("cachedContents", {}).get("non_null")}
            for col in document["columns"] if col["fieldName"] in NYC_FIELDS
        ]
        return output
    if ident == "TREE-02":
        return {key: document.get(key) for key in ("name", "dataUri", "createdAt", "dataUpdatedAt", "metadataUpdatedAt", "license")}
    return {}


def capture_tree(ident, method, row):
    arguments = ["curl", "--silent", "--show-error", "--max-time", "18", "--max-filesize", "131072",
                 "--write-out", "\n%{http_code}\n%{num_redirects}"]
    if ident == "TREE-03":
        arguments.extend(["--location", "--max-redirs", "2", "--proto-redir", "=https"])
    if method == "HEAD":
        arguments.append("--head")
    response = subprocess.run(arguments + [row["url"]], capture_output=True, check=True)
    data, status, redirects = response.stdout.rsplit(b"\n", 2)
    row["status"] = int(status)
    row["redirects_followed"] = int(redirects)
    if row["status"] != 200:
        return
    if not row["redirects_followed"]:
        row["resolved_url"] = row["url"]
    if method == "HEAD":
        fields_by_name = {}
        for line in data.decode("ascii", errors="replace").splitlines():
            name, separator, value = line.partition(":")
            if separator:
                fields_by_name[name.casefold()] = value.strip()
        row["headers"] = {name: fields_by_name[name.casefold()]
                          for name in RESPONSE_HEADERS if name.casefold() in fields_by_name}
        return
    row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), **fields(ident, data))


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public catalogue audit"})
    opener = build_opener(NoRedirect())
    limit = 128 * 1024
    try:
        if ident in {"TREE-01", "TREE-02", "TREE-03", "TREE-04"}:
            capture_tree(ident, method, row)
            return ident, row
        with opener.open(request, timeout=18) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row["headers"] = {key: response.headers[key] for key in RESPONSE_HEADERS if key in response.headers}
                return ident, row
            data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("documentation or metadata length exceeds the configured limit")
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), **fields(ident, data))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
        location = urlsplit(error.headers.get("Location", ""))
        if ident in {"HCAP-05", "HCAP-06"} and location.scheme == "https" and location.netloc == "hrsdata.isr.umich.edu":
            row["redirect_target"] = location._replace(query="", fragment="").geturl()
    except (URLError, OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in futures), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
