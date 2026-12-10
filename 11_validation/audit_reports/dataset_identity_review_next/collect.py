"""Capture the official identifier and link evidence for a fixed Phase 14 sample."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import md5, sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree


BASELINE = "21890db6a9d2ee24143896adfbdd0717abe16a60"
BUCKET = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/"
NEON_PRODUCT = "DP1.10058.001"
NEON_DATA = "https://data.neonscience.org/api/v0/"
DATA_CITE = "https://api.datacite.org/dois/"
ZENODO = "https://zenodo.org/api/records/"
WORLD_BASE = "v200/2021"
RECORD_IDS = {"WC_V100": 5571936, "WC_V200": 7254221, "AT_V106": 6354650, "AT_V107": 6468938}
DOIS = {key: f"10.5281/zenodo.{number}" for key, number in RECORD_IDS.items()}
DOIS |= {"NEON_V2025": "10.48443/zp67-s364", "NEON_V2026": "10.48443/9g4s-hq52", "AT_CONCEPT": "10.5281/zenodo.5565641"}


def world_key(tile, kind):
    prefix = "map" if kind == "Map" else "inputquality"
    return f"{WORLD_BASE}/{prefix}/ESA_WorldCover_10m_2021_v200_{tile}_{kind}.tif"


ENDPOINTS = {
    "WC_OWNER": ("GET", "https://esa-worldcover.org/en/data-access", "world"),
    "WC_IQ_N00_LIST": ("GET", BUCKET + "?" + urlencode({"list-type": 2, "prefix": world_key("N00E006", "InputQuality"), "max-keys": 2}), "listing"),
    "WC_IQ_S51_LIST": ("GET", BUCKET + "?" + urlencode({"list-type": 2, "prefix": world_key("S51W066", "InputQuality"), "max-keys": 2}), "listing"),
    "NEON_PRODUCT": ("GET", f"{NEON_DATA}products/{NEON_PRODUCT}", "neon_product"),
    "NEON_POLICY": ("GET", "https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data", "policy"),
    "AT_PAPER": ("GET", "https://www.nature.com/articles/s41597-022-01364-9", "paper"),
    "AT_V107_LICENSE": ("GET", f"{ZENODO}6468938/files/LICENSE/content", "license"),
}
for tile, short in (("N00E006", "N00"), ("S51W066", "S51")):
    ENDPOINTS[f"WC_MAP_{short}"] = ("HEAD", BUCKET + world_key(tile, "Map"), "headers")
    ENDPOINTS[f"WC_IQ_{short}"] = ("HEAD", BUCKET + world_key(tile, "InputQuality"), "headers")
for label, number in RECORD_IDS.items():
    ENDPOINTS[f"{label}_ARCHIVE"] = ("GET", ZENODO + str(number), "archive")
for label, doi in DOIS.items():
    ENDPOINTS[f"{label}_DOI"] = ("GET", DATA_CITE + doi, "doi")
for year in (2025, 2026):
    ENDPOINTS[f"NEON_{year}_PAGE"] = ("GET", f"https://data.neonscience.org/data-products/{NEON_PRODUCT}/RELEASE-{year}", "neon_page")
    ENDPOINTS[f"NEON_{year}_FILE"] = ("HEAD", f"{NEON_DATA}data/{NEON_PRODUCT}/HARV/2021-07?release=RELEASE-{year}", "headers")


class PublisherRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        origin = urlsplit(request.full_url)
        target = urlsplit(new_url)
        same_site = (origin.hostname == target.hostname or
                     {origin.hostname, target.hostname} == {"www.nature.com", "idp.nature.com"})
        if request.get_method() == "HEAD" or not same_site or target.scheme != "https":
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def extract(kind, body):
    if kind == "doi":
        attributes = json.loads(body)["data"]["attributes"]
        fields = ("doi", "titles", "version", "dates", "url", "types", "rightsList", "relatedIdentifiers")
        return {key: attributes[key] for key in fields}
    if kind == "archive":
        data = json.loads(body)
        metadata = data["metadata"]
        return {"doi": data["doi"], "concept": data["conceptdoi"], "title": metadata["title"],
                "version": metadata["version"], "archive_date": metadata["publication_date"],
                "license": metadata["license"]["id"], "access": metadata["access_right"],
                "cites_worldcover_v100": DOIS["WC_V100"] in metadata["description"],
                "files": [{"name": entry["key"], "bytes": entry["size"], "archive_md5": entry["checksum"],
                           "url": entry["links"]["self"]} for entry in data["files"]]}
    if kind == "listing":
        tree = ElementTree.fromstring(body)
        return {"prefix": tree.findtext("{*}Prefix"), "truncated": tree.findtext("{*}IsTruncated"),
                "objects": [{"key": file.findtext("{*}Key"), "bytes": int(file.findtext("{*}Size")),
                             "etag": file.findtext("{*}ETag")} for file in tree.findall("{*}Contents")]}
    if kind == "neon_product":
        data = json.loads(body)["data"]
        harv = next(site for site in data["siteCodes"] if site["siteCode"] == "HARV")
        releases = [release for release in data["releases"] if release["release"] in {"RELEASE-2025", "RELEASE-2026"}]
        return {"product": data["productCode"], "title": data["productName"], "releases": releases,
                "harv_releases": [item["release"] for item in harv["availableReleases"]],
                "harv_releases_with_2021_07": [item["release"] for item in harv["availableReleases"]
                                              if "2021-07" in item["availableMonths"]],
                "harv_month_is_catalogued": "2021-07" in harv["availableMonths"]}
    text = body.decode("utf-8")
    if kind == "neon_page":
        match = re.search(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', text,
                          re.DOTALL | re.IGNORECASE)
        fields = ("@type", "identifier", "name", "version", "license", "temporalCoverage")
        data = json.loads(match[1])
        return {key: data[key] for key in fields}
    plain = " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())
    if kind == "world":
        terms = (DOIS["WC_V100"], DOIS["WC_V200"], "Three band GeoTIFF providing three per pixel quality indicators")
        return {"anchors": [term for term in terms if term.lower() in plain.lower()],
                "public_license_link": "creativecommons.org/licenses/by/4.0" in text}
    if kind == "paper":
        reference_match = re.search(r'<p[^>]*id="ref-CR20"[^>]*>(.*?)</p>', text, re.DOTALL)
        reference = " ".join(unescape(re.sub(r"<[^>]+>", " ", reference_match[1])).split())
        return {"reference_anchor": "ref-CR20", "reference": reference,
                "publisher_article_doi": "10.1038/s41597-022-01364-9"}
    if kind == "license":
        return {"document_md5_for_archive_match": md5(body, usedforsecurity=False).hexdigest(),
                "cc0_text": "CC0 1.0 Universal" in plain or "CC0 1.0 Universal" in text}
    terms = ("June 30, 2026", "Going forward, downloaded data will require attribution",
             "Data downloaded before this change remain under the previous Creative Commons Zero (CC0) license",
             "users will need to log in to download data")
    return {"anchors": [term for term in terms if term.lower() in plain.lower()]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
        with build_opener(PublisherRedirect()).open(request, timeout=18) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in ("Content-Type", "Content-Length", "ETag")
                                  if field in response.headers}
            if method == "GET":
                body = response.read(1200001)
                if len(body) > 1200000:
                    raise ValueError(f"Oversize public metadata response: {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        receipts = list(pool.map(collect, ENDPOINTS.items()))
    print(json.dumps({"baseline": BASELINE, "data_payload_requests": 0, "form_submissions": 0, "sources": receipts},
                     ensure_ascii=False, indent=2))
