"""Fetch three public document types and HEAD the two fixed file locations only."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
import subprocess
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

BASELINE = "96996f798fe87b2084173d50d47d2631647c6aa2"
ONS = "https://www.ons.gov.uk"
ONS_DATASET = "/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/deathsregisteredinenglandandwalesseriesdrreferencetables"
ONS_FILENAME = "annualdeathregistrations2023.xlsx"
SOURCES = {
    "ESA_PVR": ("GET", "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf"),
    "ESA_OLD_PVR_HEAD": ("HEAD", "https://worldcover2020.esa.int/data/docs/WorldCover_PVR_V1.1.pdf"),
    "CGLS_CROSSREF": ("GET", "https://api.crossref.org/works/10.1016/j.rse.2021.112686"),
    "ONS_BULLETIN": ("GET", ONS + "/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/bulletins/deathsregistrationsummarytables/2023"),
    "ONS_EDITION": ("GET", ONS + ONS_DATASET + "/2023"),
    "ONS_XLSX_HEAD": ("HEAD", ONS + "/file?uri=" + ONS_DATASET + "/2023/" + ONS_FILENAME),
    "ONS_TERMS": ("GET", ONS + "/help/terms-conditions"),
}
PVR_ANCHORS = {
    "p9_independent_statistical_role": "statistically rigorous method which is based on independent validation data selected using probability sampling",
    "p9_cgls_citation": "operationally used and regularly updated as part of the Copernicus Global Land Service (CGLS) (Tsendbazar et al. 2021a)",
    "p13_private_points": "the dataset will not be released to the public",
    "p14_visual_role": "we compared the WorldCover 2021 v200 and 2020 v100 products visually with Google Earth VHR images as well as Sentinel-2 median composites accessed from the WorldCover viewer",
    "p17_five_regions": "Figure 7 depicts the visual comparison of five regions",
    "p23_change_warning": "cannot be compared to identify changes in land cover",
    "p23_change_mechanisms": "due to the improvements made in the classification algorithm as well as the dynamics between the two years",
    "p24_method_citation_title": "Towards operational validation of annual global land cover maps",
    "p24_old_report_locator": SOURCES["ESA_OLD_PVR_HEAD"][1],
}
MAX_DOCUMENT_BYTES = 4_000_000
HEADERS = ("Content-Type", "Content-Length", "Content-Disposition", "ETag", "Last-Modified")


def normalize(text):
    return " ".join(text.split())


class ONSPage(HTMLParser):
    def __init__(self, raw, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.parts = []
        self.links = []
        self.feed(raw.decode("utf-8"))

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))

    def findings(self):
        text = normalize(" ".join(self.parts))
        file_links = []
        for attrs in self.links:
            if attrs.get("data-gtm-download-file") == ONS_FILENAME:
                file_links.append({
                    "url": urljoin(self.url, attrs["href"]),
                    "edition_label": attrs.get("data-gtm-date"),
                })
        return {
            "displayed_release_date": release_date(text),
            "dataset_series_link": ONS + ONS_DATASET in {urljoin(self.url, link.get("href", "")) for link in self.links},
            "series_referenced_at_bulletin_release": "Deaths registered in England and Wales Dataset | Released 10 October 2024" in text,
            "latest_version_heading": "Latest version" in text,
            "previous_dates_purpose": "Provides files to download data as it existed for this dataset on previous dates." in text,
            "selected_workbook_links": file_links,
            "ogl_footer": "All content is available under the Open Government Licence v3.0 , except where otherwise stated" in text,
            "ogl_general_terms": "Most content on this website is available under the Open Government Licence (OGL)." in text,
            "ogl_footer_url": next((link.get("href") for link in self.links
                                     if "nationalarchives.gov.uk/doc/open-government-licence/version/3/" in link.get("href", "")), None),
        }


def release_date(text):
    result = re.search(r"Release date:\s+(\d{1,2} [A-Z][a-z]+ \d{4})", text)
    return result.group(1) if result else None


def extract(key, body, url):
    if key == "ESA_PVR":
        command = ["pdftotext", "-layout", "-", "-"]
        raw = subprocess.run(command, input=body, capture_output=True, check=True).stdout
        text = normalize(raw.decode("utf-8"))
        return {"anchor_present": {name: anchor.casefold() in text.casefold() for name, anchor in PVR_ANCHORS.items()}}
    if key == "CGLS_CROSSREF":
        message = json.loads(body)["message"]
        return {field: message.get(field) for field in ("DOI", "title", "type", "published", "relation", "publisher")}
    return ONSPage(body, url).findings()


def collect_one(item):
    key, (method, url) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    row = {"id": key, "method": method, "url": url}
    try:
        response = urlopen(request, timeout=20)
    except HTTPError as error:
        response = error
    with response:
        row.update({
            "status": response.code,
            "effective_url": response.geturl(),
            "headers": {name: response.headers.get(name) for name in HEADERS},
        })
        if method == "GET" and response.code == 200:
            body = response.read(MAX_DOCUMENT_BYTES + 1)
            if len(body) > MAX_DOCUMENT_BYTES:
                raise ValueError(f"Source exceeds document bound: {key}")
            row.update({
                "source_document_bytes": len(body),
                "source_document_sha256": sha256(body).hexdigest(),
                "observed": extract(key, body, response.geturl()),
            })
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(collect_one, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "research_payload_requests": 0,
        "authenticated_requests": 0,
        "sources": results,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
