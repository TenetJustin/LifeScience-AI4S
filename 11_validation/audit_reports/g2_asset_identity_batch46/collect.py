"""Capture product and release evidence without NEON site or file requests."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "a7e434fe8f1184a7651a98f993ca2a2826a3c628"
NEON = "https://data.neonscience.org"
OFFICIAL = "https://www.neonscience.org/impact/observatory-blog/"
BUNDLE = "DP4.00200.001"
COMPONENT = "DP4.00067.001"
DOIS = {"2025": "10.48443/r7zp-y487", "2026": "10.48443/xymh-2v16"}
SOURCES = {
    "COMPONENT_PRODUCT": ("GET", NEON + "/api/v0/products/" + COMPONENT, "application/json"),
    "BUNDLE_PRODUCT": ("GET", NEON + "/api/v0/products/" + BUNDLE, "application/json"),
    "ACCESS_AND_PERMISSION_CHANGE": ("GET", OFFICIAL + "logins-required-and-data-licensing-updated", "text/html"),
    "PRE_CHANGE_COPY_SCOPE": ("GET", OFFICIAL + "getting-started-what-new-users-should-know-about-neon-data", "text/html"),
}
for year, doi in DOIS.items():
    suffix = "/RELEASE-" + year
    SOURCES["RELEASE_" + year] = ("GET", NEON + "/api/v0/releases" + suffix, "application/json")
    SOURCES["REGISTRY_" + year] = ("GET", "https://api.datacite.org/dois/" + doi, "application/json")
    SOURCES["BUNDLE_PAGE_" + year] = ("GET", NEON + "/data-products/" + BUNDLE + suffix, "text/html")
    candidate = NEON + "/data-products/" + COMPONENT + suffix
    SOURCES["COMPONENT_PAGE_" + year] = ("GET", candidate, "text/html")
    SOURCES["COMPONENT_HEAD_" + year] = ("HEAD", candidate, None)
    SOURCES["DOI_HEAD_" + year] = ("HEAD", "https://doi.org/" + doi, None)
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
LIMIT = 1_500_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PublicText(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.feed(raw)

    def handle_data(self, text):
        self.text.append(text)


def pick(row, fields):
    return {name: row.get(name) for name in fields}


def json_fields(key, raw):
    data = json.loads(raw)["data"]
    if key.startswith("REGISTRY_"):
        detail = data["attributes"]
        return pick(detail, ("doi", "titles", "version", "dates", "rightsList", "relatedIdentifiers", "url"))
    if key.startswith("RELEASE_"):
        return {
            "release": data["release"], "generationDate": data["generationDate"],
            "selected_products": [pick(row, ("productCode", "productName", "productDoi"))
                                  for row in data["dataProducts"] if row["productCode"] in (BUNDLE, COMPONENT)],
        }
    observed = pick(data, ("productCode", "productName", "productStatus"))
    observed["selected_frozen_releases"] = [
        pick(row, ("release", "generationDate", "productDoi"))
        for row in data["releases"] if row["release"] in {"RELEASE-" + year for year in DOIS}
    ]
    if key == "COMPONENT_PRODUCT":
        observed["all_reported_release_count"] = len(data["releases"])
        observed["publisher_estimated_flux"] = "Carbon dioxide flux of CO2 is estimated" in data["productDescription"]
        observed["publisher_identifies_bundle"] = "bundled into DP4.00200" in data["productDescription"]
        observed["publisher_says_no_standalone_download"] = "not available as a stand-alone download" in data["productDescription"]
    return observed


def html_fields(key, body):
    raw = body.decode("utf-8")
    if "_PAGE_" in key:
        pattern = r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>'
        datasets = [json.loads(match.group(1)) for match in re.finditer(pattern, raw, re.S)]
        return {"datasets": [pick(data, ("@type", "identifier", "name", "version", "license", "url"))
                             for data in datasets if data.get("@type") == "Dataset"]}
    text = " ".join(" ".join(PublicText(raw).text).split())
    if key == "ACCESS_AND_PERMISSION_CHANGE":
        return {
            "published_on_june_30_2026": "June 30, 2026" in text,
            "sign_in_or_token_for_download": "either sign in or use an API token to download NEON data" in text,
            "cc0_changes_to_cc_by_4": "have moved from a CC0 license to a Creative Commons Attribution 4.0 International (CC BY 4.0) license" in text,
        }
    return {
        "old_obtained_copies_retain_cc0": "Data downloaded before this change remain under the previous Creative Commons Zero (CC0) license." in text,
        "downloaded_copies_new_attribution": "Going forward, downloaded data will require attribution" in text,
    }


def fetch(item):
    key, (method, url, expected) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=14)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected catalogue type: {key}")
            blob = response.read(LIMIT + 1)
            if len(blob) > LIMIT:
                raise ValueError(f"Catalogue size exceeds bound: {key}")
            row.update({
                "metadata_bytes": len(blob), "metadata_sha256": sha256(blob).hexdigest(),
                "observed": json_fields(key, blob) if expected == "application/json" else html_fields(key, blob),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=7) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "site_collection_or_file_body_requests": 0,
        "sources": records,
    }, ensure_ascii=False, indent=2))
