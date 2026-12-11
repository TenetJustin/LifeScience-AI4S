"""Read official ERA5 catalogue, correction and permission statements."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "8a125893bb43afdc23e9fa00577d64372306365a"
CDS = "https://cds.climate.copernicus.eu"
CKB = "https://confluence.ecmwf.int"
CATALOGUES = {"SINGLE": "single", "PRESSURE": "pressure"}
DATA_DOIS = {"SINGLE": "10.24381/cds.adbb2d47", "PRESSURE": "10.24381/cds.bd0915c6"}
PAPER = "10.1002/qj.3803"
SOURCES = {
    "ECMWF_HISTORICAL_DOC_HEAD": ("HEAD", CKB + "/pages/viewpage.action?pageId=76414402", None),
    "ECMWF_CURRENT_DOCUMENT": ("GET", CKB + "/spaces/CKB/pages/76414402/ERA5+data+documentation", "text/html"),
    "CDS_LICENCE_PAGE": ("GET", CDS + "/licences/cc-by", "text/html"),
    "CDS_LICENCE_TEXT": ("GET", "https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/licences/cc-by/cc-byv1_2b61eb0b42e053566cb9447c1d2847a69a275c095e00fca00bad1bf5326a9432.md", "application/octet-stream"),
    "PRIMARY_ARTICLE": ("GET", "https://api.crossref.org/works/" + PAPER, "application/json"),
}
for label, segment in CATALOGUES.items():
    doi = DATA_DOIS[label]
    SOURCES[label + "_CATALOGUE"] = ("GET", CDS + f"/datasets/reanalysis-era5-{segment}-levels?tab=overview", "text/html")
    SOURCES[label + "_REGISTRY"] = ("GET", "https://api.datacite.org/dois/" + doi, "application/json")
    SOURCES[label + "_DOI_HEAD"] = ("HEAD", "https://doi.org/" + doi, None)

ANCHORS = {
    "2021_final_differs": "from 1 September to 13 December 2021, the final ERA5 product is different to ERA5T",
    "2024_final_differs": "from 1 July to 17 November 2024, the final ERA5 product is different to ERA5T",
    "correction_type": "due to the correction of the assimilation of incorrect snow observations",
    "old_count_wording": "it has only occurred once",
    "replacement": "ERA5T data for a month is overwritten with the final ERA5 data",
    "older_provisional_access_boundary": "access to the original CDS disk, ERA5T product is not possible after it has been overwritten.",
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
LIMIT = 1_750_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Metadata(HTMLParser):
    def __init__(self, raw, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.text = []
        self.hrefs = set()
        self.feed(raw.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.hrefs.add(urljoin(self.url, href))

    def handle_data(self, data):
        self.text.append(data)


def extract(key, body, url, kind):
    if kind == "application/json":
        doc = json.loads(body)
        if key == "PRIMARY_ARTICLE":
            row = doc["message"]
            return {field: row.get(field) for field in ("DOI", "type", "published", "title", "license")}
        row = doc["data"]["attributes"]
        return {field: row.get(field) for field in ("doi", "version", "rightsList", "dates", "titles", "url", "relatedIdentifiers")}
    if key == "CDS_LICENCE_TEXT":
        text = body.decode("utf-8")
        return {
            "released_under_cc_by": "This dataset is released for use under the CC-BY licence." in text,
            "links_legalcode_for_version_four": "https://creativecommons.org/licenses/by/4.0/legalcode" in text,
        }
    page = Metadata(body, url)
    text = " ".join(" ".join(page.text).split())
    if key == "ECMWF_CURRENT_DOCUMENT":
        return {
            "correction_and_access_anchors": {label: phrase in text for label, phrase in ANCHORS.items()},
            "links_both_cds_products": all(SOURCES[k + "_CATALOGUE"][1] in page.hrefs for k in CATALOGUES),
            "links_publication": any(href.endswith("/doi/" + PAPER) for href in page.hrefs),
        }
    if key == "CDS_LICENCE_PAGE":
        return {
            "declares_revision_one": "CC-BY licence (rev. 1)" in text,
            "pinned_licence_text_link": SOURCES["CDS_LICENCE_TEXT"][1] in text,
        }
    doi = DATA_DOIS[key.removesuffix("_CATALOGUE")]
    return {
        "lists_own_doi": "DOI: " + doi in text,
        "catalogue_published_2018_06_14": "Publication date 2018-06-14" in text,
        "catalogue_updated_2026_12_10": "Update date 2026-12-10" in text,
        "declares_cc_by_4_0": "https://spdx.org/licenses/CC-BY-4.0" in text and "Licence CC-BY licence" in text,
    }


def fetch(item):
    key, (method, url, expected) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=16)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected metadata type: {key}")
            body = response.read(LIMIT + 1)
            if len(body) > LIMIT:
                raise ValueError(f"Metadata exceeds bound for {key}")
            row.update({
                "metadata_sha256": sha256(body).hexdigest(), "metadata_bytes": len(body),
                "observed": extract(key, body, url, expected),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "science_payload_requests": 0,
        "sources": results,
    }, ensure_ascii=False, indent=2))
