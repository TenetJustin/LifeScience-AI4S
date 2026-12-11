"""Capture official USGS and NEON identity, component-role and license metadata."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "7a1759e7131953540e0ce4be7e1f23078ebbac43"
NEON_API = "https://data.neonscience.org/api/v0/"
NEON_PRODUCT = "DP1.20288.001"
DATA_ITEM = "59bff507e4b091459a5e0982"
DATACITE = "https://api.datacite.org/dois/"
SOURCES = {
    "USGS_DOI": ("GET", DATACITE + "10.5066/F70864KX", "doi"),
    "USGS_SCIENCEBASE": ("GET", f"https://www.sciencebase.gov/catalog/item/{DATA_ITEM}?format=json", "sciencebase"),
    "USGS_DATA_CATALOG": ("GET", f"https://data.usgs.gov/datacatalog/data/USGS:{DATA_ITEM}", "catalogue"),
    "USGS_ARTICLE_CROSSREF": ("GET", "https://api.crossref.org/works/10.1038/sdata.2018.292", "paper_registry"),
    "USGS_AUTHOR_RECORDS": ("GET", "https://www.nature.com/articles/sdata2018292", "data_records"),
    "NEON_DOI": ("GET", DATACITE + "10.48443/03mj-t174", "doi"),
    "NEON_RELEASE_PAGE": ("GET", "https://data.neonscience.org/data-products/DP1.20288.001/RELEASE-2025", "neon_page"),
    "NEON_PRODUCT_API": ("GET", NEON_API + f"products/{NEON_PRODUCT}", "neon_product"),
    "NEON_RELEASE_API": ("GET", NEON_API + "releases/RELEASE-2025", "neon_release"),
    "NEON_EFFECTIVE_NOTICE": ("GET", "https://www.neonscience.org/impact/observatory-blog/logins-required-and-data-licensing-updated", "new_policy"),
    "NEON_PRIOR_COPIES": ("GET", "https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data", "old_policy"),
}


class PublisherRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        origin, target = urlsplit(request.full_url), urlsplit(new_url)
        same_nature_site = {origin.hostname, target.hostname} == {"www.nature.com", "idp.nature.com"}
        if request.get_method() == "HEAD" or target.scheme != "https" or not (same_nature_site or origin.hostname == target.hostname):
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def extract(kind, body):
    if kind in {"doi", "paper_registry", "neon_product", "neon_release", "sciencebase"}:
        raw = json.loads(body)
        if kind == "doi":
            attrs = raw["data"]["attributes"]
            return {key: attrs[key] for key in ("doi", "titles", "dates", "version", "rightsList", "relatedIdentifiers", "url", "types")}
        if kind == "paper_registry":
            attrs = raw["message"]
            return {key: attrs[key] for key in ("DOI", "title", "published", "type", "relation")}
        if kind == "neon_product":
            product = raw["data"]
            release = next(entry for entry in product["releases"] if entry["release"] == "RELEASE-2025")
            return {"productCode": product["productCode"], "productName": product["productName"],
                    "format_label": product["productPublicationFormatType"], "matched_release": release}
        if kind == "neon_release":
            release = raw["data"]
            product = next(entry for entry in release["dataProducts"] if entry["productCode"] == NEON_PRODUCT)
            description = product["productDescription"]
            terms = ("In-situ, sensor-based measurements", "specific conductance", "dissolved oxygen", "pH", "turbidity")
            return {"release": release["release"], "generation_date": release["generationDate"],
                    "productCode": product["productCode"], "productDoi": product["productDoi"],
                    "observation_anchors": [term for term in terms if term in description]}
        return {key: raw.get(key) for key in ("id", "title")}
    html = body.decode("utf-8")
    if kind == "neon_page":
        match = re.search(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html,
                          re.DOTALL | re.IGNORECASE)
        data = json.loads(match[1])
        return {key: data[key] for key in ("@type", "identifier", "name", "version", "license", "temporalCoverage")}
    if kind == "data_records":
        start = html.index('id="Sec13"')
        section = html[start:html.index("</section>", start)]
        section_text = plain(section)
        groups = ("3. Timeseries data", "4. Model inputs", "6. Model outputs", "7. Model diagnostics",
                  "8. Metabolism estimates and predictors")
        return {"section_anchor": "Sec13", "separate_author_dataset_link": "https://doi.org/10.5066/F70864KX" in html,
                "author_record_groups": [group for group in groups if group in section_text]}
    phrases = {
        "new_policy": ("June 30, 2026", "sign in or use an API token to download NEON data",
                       "from a CC0 license to a Creative Commons Attribution 4.0 International (CC BY 4.0) license"),
        "old_policy": ("Data downloaded before this change remain under the previous Creative Commons Zero (CC0) license",),
        "catalogue": (),
    }
    text = plain(html)
    return {"anchors": [term for term in phrases[kind] if term.lower() in text.lower()]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(PublisherRedirect()).open(req, timeout=18) as response:
            receipt["status"] = response.status
            receipt["headers"] = {name: response.headers[name] for name in ("Content-Type", "Content-Length")
                                  if name in response.headers}
            content_type = response.headers.get("Content-Type", "").lower()
            json_product_metadata = kind == "neon_product" and content_type.startswith("application/json")
            if (not content_type.startswith(("text/html", "application/json"))
                    or (response.headers.get("Content-Disposition") and not json_product_metadata)):
                receipt["reason"] = "Unexpected type or attachment; no body was read"
                return receipt
            body = response.read(700001)
            if len(body) > 700000:
                raise ValueError(f"Oversize public metadata response at {key}")
            receipt["metadata_bytes"] = len(body)
            receipt["metadata_sha256"] = sha256(body).hexdigest()
            receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=7) as executor:
        results = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "site_coordinate_records_retained": 0,
                     "sources": results}, ensure_ascii=False, indent=2))
