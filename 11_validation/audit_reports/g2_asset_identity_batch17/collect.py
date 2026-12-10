#!/usr/bin/env python3
"""Fetch public HCAP correction documentation, evidence identifiers and code refs only."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

HRS_DOCS = "https://hrsdata.isr.umich.edu/sites/default/files/documentation/data-descriptions/"
SUMMARY = (
    HRS_DOCS + "1684418934/"
    "HRS-HCAP-Summary-Cognitive-Functional-Measures-Data-Documentation%20Report.pdf"
)
RESPONDENT = HRS_DOCS + "1789588776/hc16_dd_finalv2_RM.pdf"
API = "https://api.github.com/repos/rnj0nes/"
SOURCES = {
    "HC-01": ("GET", SUMMARY),
    "HC-02": ("GET", RESPONDENT),
    "HC-03": ("GET", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9593315/"),
    "HC-04": ("GET", "https://hrsonline.isr.umich.edu/index.php?p=shoavail&iyear=ZU"),
    "HC-05": ("HEAD", "https://hrsdata.isr.umich.edu/data-products/2016-harmonized-cognitive-assessment-protocol-hcap"),
    "HC-06": ("GET", API + "HCAP22"),
    "HC-07": ("GET", API + "HCAP23"),
    "HC-08": ("GET", API + "HCAP22/git/ref/heads/main"),
    "HC-09": ("GET", API + "HCAP23/git/ref/heads/main"),
    "HC-10": ("HEAD", SUMMARY),
    "HC-11": ("HEAD", RESPONDENT),
}
PDF_PAGES = {"HC-01": ("3", "4"), "HC-02": ("9", "10")}
ANCHORS = {
    "HC-01": {
        "original_paper_doi": "10.1001/jamaneurol.2022.3543",
        "explicit_early_wave": "analysis made use of an early version of the data collected for the 2016 wave",
        "later_release_differs": "current (2024) public release of the HCAP data contains some differences",
        "listed_changes": "updates imputations for informant data, and incorporates updates in computation of the sampling weights",
        "authors_aggregate_statement": "key findings of the manuscript are unchanged",
        "original_code_repo": "https://github.com/rnj0nes/HCAP22",
        "corrected_code_repo": "https://github.com/rnj0nes/HCAP23 Repository using corrected HCAP data.",
    },
    "HC-02": {
        "diagnostic_field_correction": "HCAP 2016 Final Version 2.0 Correction note",
        "older_version_existed": "2016 HCAP Final Version 1.0 data contain diagnostic categorizations",
        "respondent_update_informant_unchanged": "the Informant file remains unchanged",
    },
    "HC-03": {
        "paper_doi": "10.1001/jamaneurol.2022.3543",
        "protocol_reference": "2016 Harmonized Cognitive Assessment Protocol (HCAP) study protocol summary",
        "paper_original_legacy_citation": "hrsonline.isr.umich.edu/index.php?p=shoavail&amp;iyear=ZU",
        "supplement_link": "jamaneurol-e223543-s001.pdf",
    },
    "HC-04": {
        "publisher_migration_alias": "https://hrsdata.isr.umich.edu/data-products/2016-harmonized-cognitive-assessment-protocol-hcap",
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fields(ident, data):
    if ident in ANCHORS:
        if ident in PDF_PAGES:
            start, end = PDF_PAGES[ident]
            data = subprocess.run(
                ["pdftotext", "-f", start, "-l", end, "-layout", "-", "-"],
                input=data, capture_output=True, check=True,
            ).stdout
        text = " ".join(data.decode("utf-8", errors="replace").split())
        return {"locators_found": {key: phrase in text for key, phrase in ANCHORS[ident].items()}}

    document = json.loads(data)
    if ident in {"HC-06", "HC-07"}:
        return {
            "repository": document["full_name"], "branch": document["default_branch"],
            "license": document["license"]["spdx_id"], "private": document["private"],
        }
    return {"ref": document["ref"], "object_type": document["object"]["type"],
            "commit_sha": document["object"]["sha"]}


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public provenance audit"})
    opener = build_opener(NoRedirect())
    limit = 640 * 1024
    try:
        with opener.open(request, timeout=18) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row["headers"] = {key: response.headers[key] for key in (
                    "Content-Length", "Content-Type", "Last-Modified", "ETag"
                ) if key in response.headers}
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("public provenance document exceeds read bound")
        row.update(sha256=hashlib.sha256(body).hexdigest(), bytes=len(body), **fields(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
        location = error.headers.get("Location", "")
        uri = urlsplit(location)
        if ident == "HC-05" and (uri.netloc == "hrsdata.isr.umich.edu" or (not uri.netloc and location.startswith("/"))):
            row["redirect_target"] = location
    except (URLError, OSError, IndexError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
