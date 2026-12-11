"""Collect NCI release catalogues and HEAD only for archived report components."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "a691ee78eeceeec18eac2111050a41e596e02d50"
SEER = "https://seer.cancer.gov"
PRIOR = SEER + "/archive/csr/1975_2017/"
LATEST_CSR = SEER + "/archive/csr/1975_2018/"
SOURCES = {
    "CSR_2017_EDITION": ("GET", PRIOR + "index.html"),
    "CSR_2018_EDITION": ("GET", LATEST_CSR + "index.html"),
    "SEER_INPUT_NOV2020": ("GET", SEER + "/data-software/documentation/seerstat/nov2020/"),
    "SEER_DATABASE_ACCESS": ("GET", SEER + "/data/access.html"),
    "CSR_2017_OVERVIEW": ("HEAD", PRIOR + "results_merged/sect_01_overview.pdf"),
    "CSR_2017_PREVALENCE_TOPIC": ("HEAD", PRIOR + "results_merged/topic_prevalence.pdf"),
    "CSR_2018_OVERVIEW": ("HEAD", LATEST_CSR + "results_merged/sect_01_overview.pdf"),
    "CSR_2018_CASE_DEATH_COUNT_APPENDIX": ("HEAD", LATEST_CSR + "results_merged/topic_apxcount.pdf"),
    "CSR_2018_STANDARD_ERROR_APPENDIX": ("HEAD", LATEST_CSR + "results_merged/topic_apxse.pdf"),
    "CSR_2018_CANONICAL_ALIAS": ("HEAD", SEER + "/csr/1975_2018/"),
    "SEER_EXPLORER_LANDING": ("HEAD", SEER + "/statistics-network/explorer/"),
}
COMPONENTS = {
    "CSR_2017_EDITION": ("CSR_2017_OVERVIEW", "CSR_2017_PREVALENCE_TOPIC"),
    "CSR_2018_EDITION": ("CSR_2018_OVERVIEW", "CSR_2018_CASE_DEATH_COUNT_APPENDIX",
                         "CSR_2018_STANDARD_ERROR_APPENDIX", "CSR_2018_CANONICAL_ALIAS", "SEER_EXPLORER_LANDING"),
}
PUBLIC_DOMAIN = "All material in this report is in the public domain and may be reproduced or copied without permission"
ANCHORS = {
    "CSR_2017_EDITION": {
        "publication_day": "Released April 15, 2020",
        "submission_month": "based on November 2019 SEER data submission",
        "scope_of_report_reuse": PUBLIC_DOMAIN,
        "citation_appreciated": "citation as to source, however, is appreciated",
    },
    "CSR_2018_EDITION": {
        "publication_day": "Released April 15, 2021",
        "submission_month": "based on November 2020 SEER data submission",
        "prior_site_structure": "previously presented statistics on 29 primary sites and subsites, organized into site-specific chapters",
        "site_specific_output_moves_to_explorer": "Starting from April 15, 2021, the site-specific cancer statistics are only available within SEER*Explorer",
        "remaining_chapter_count": "The five chapters that are currently available with this year’s CSR are:",
        "scope_of_report_reuse": PUBLIC_DOMAIN,
        "citation_appreciated": "citation as to source, however, is appreciated",
    },
    "SEER_INPUT_NOV2020": {
        "fixed_submission_documentation": "SEER*Stat Databases: SEER November 2020 Submission",
        "multiple_database_tiers_in_documentation": "availability in the Research, Research Plus, and SEER 21 Limited-Field databases",
    },
    "SEER_DATABASE_ACCESS": {
        "separate_requests_and_agreements": "Each person who will access the data must submit a separate request and acknowledge the data agreements and limitations",
    },
}
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
MAX_CATALOGUE_BYTES = 500_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Catalogue(HTMLParser):
    def __init__(self, raw, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.parts = []
        self.current_link = None
        self.link_parts = []
        self.links = {}
        self.feed(raw.decode("utf-8", errors="replace"))

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current_link = dict(attrs).get("href")
            self.link_parts = []

    def handle_endtag(self, tag):
        if tag == "a" and self.current_link:
            target = urljoin(self.url, self.current_link)
            label = " ".join(" ".join(self.link_parts).split())
            self.links.setdefault(target, []).append(label)
            self.current_link = None

    def handle_data(self, data):
        self.parts.append(data)
        if self.current_link:
            self.link_parts.append(data)


def extract(key, raw, url):
    page = Catalogue(raw, url)
    text = " ".join(" ".join(page.parts).split())
    observed = {"anchors": {label: phrase in text for label, phrase in ANCHORS[key].items()}}
    if key in COMPONENTS:
        observed["issuer_links"] = {
            item: {"url": SOURCES[item][1], "labels": page.links.get(SOURCES[item][1], [])}
            for item in COMPONENTS[key]
        }
    return observed


def collect(item):
    key, (method, url) = item
    opener = build_opener(NoRedirect())
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = opener.open(req, timeout=16)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code,
            "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != "text/html":
                raise ValueError(f"Expected catalogue HTML: {key}")
            raw = response.read(MAX_CATALOGUE_BYTES + 1)
            if len(raw) > MAX_CATALOGUE_BYTES:
                raise ValueError(f"Catalogue size bound exceeded: {key}")
            row.update({
                "catalogue_sha256": sha256(raw).hexdigest(), "catalogue_bytes": len(raw),
                "observed": extract(key, raw, response.geturl()),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as executor:
        rows = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "database_and_report_file_bodies_requested": 0,
        "sources": rows,
    }, ensure_ascii=False, indent=2))
