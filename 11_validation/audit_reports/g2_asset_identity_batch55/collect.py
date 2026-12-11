"""Capture only published catalogue metadata for one NEON product in two releases."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


PRODUCT = "DP1.10003.001"
NEON = "https://data.neonscience.org"
BLOG = "https://www.neonscience.org/impact/observatory-blog/"
DOIS = {"2025": "10.48443/3nka-yg96", "2026": "10.48443/v6hs-mx57"}
LIMIT = 170000
SOURCES = {
    "N55-PRODUCT": ("GET", NEON + "/api/v0/products/" + PRODUCT, "application/json"),
    "N55-POLICY": ("GET", BLOG + "logins-required-and-data-licensing-updated", "text/html"),
    "N55-PRIOR-COPY": ("GET", BLOG + "getting-started-what-new-users-should-know-about-neon-data", "text/html"),
}
for year, doi in DOIS.items():
    version = f"RELEASE-{year}"
    SOURCES[f"N55-RELEASE-{year}"] = ("GET", f"{NEON}/api/v0/releases/{version}", "application/json")
    SOURCES[f"N55-REGISTRY-{year}"] = ("GET", "https://api.datacite.org/dois/" + doi, "application/json")
    SOURCES[f"N55-PAGE-{year}"] = ("GET", f"{NEON}/data-products/{PRODUCT}/{version}", "text/html")
    SOURCES[f"N55-DOI-{year}"] = ("HEAD", "https://doi.org/" + doi, "text/html")


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pick(value, keys):
    return {key: value.get(key) for key in keys}


def project(key, body):
    if key == "N55-PRODUCT":
        data = json.loads(body)["data"]
        return {
            **pick(data, ("productCode", "productName", "productCategory")),
            "mentions_counts": "count" in data["productDescription"].lower(),
            "selected_releases": [pick(row, ("release", "generationDate", "productDoi"))
                                  for row in data["releases"] if row["release"] in {f"RELEASE-{year}" for year in DOIS}],
        }
    if key.startswith("N55-RELEASE-"):
        release = json.loads(body)["data"]
        return {
            **pick(release, ("release", "generationDate")),
            "product_rows": [pick(product, ("productCode", "productName", "productDoi"))
                             for product in release["dataProducts"] if product["productCode"] == PRODUCT],
        }
    if key.startswith("N55-REGISTRY-"):
        registration = json.loads(body)["data"]["attributes"]
        return {
            **pick(registration, (
                "doi", "titles", "version", "identifiers", "dates", "rightsList", "relatedIdentifiers",
                "url", "formats", "sizes",
            )),
            "describes_species_identification": any("species identification" in row["description"].lower()
                                                       for row in registration["descriptions"]),
        }
    raw = body.decode("utf-8", "replace")
    if key.startswith("N55-PAGE-"):
        pattern = r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>'
        records = [json.loads(match.group(1)) for match in re.finditer(pattern, raw, re.S)]
        return {"dataset_rows": [pick(row, ("@type", "identifier", "name", "version", "license", "url"))
                                 for row in records if isinstance(row, dict) and row.get("@type") == "Dataset"]}
    text = " ".join(unescape(re.sub(r"<[^>]+>", " ", raw)).split())
    if key == "N55-POLICY":
        return {
            "published_date_june_30_2026": "June 30, 2026" in text,
            "sign_in_or_token_for_download": "either sign in or use an API token to download NEON data" in text,
            "change_from_cc0_to_cc_by": "have moved from a CC0 license to a Creative Commons Attribution 4.0 International (CC BY 4.0) license" in text,
        }
    return {
        "older_downloaded_copies_retain_cc0": "Data downloaded before this change remain under the previous Creative Commons Zero (CC0) license." in text,
        "new_downloads_require_attribution": "Going forward, downloaded data will require attribution" in text,
    }


def fetch(key):
    method, url, expected = SOURCES[key]
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirect_followed": False,
    }
    request = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit", "Accept": expected,
    })
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "metadata exceeded response byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        row["projection_error"] = str(error)
    except HTTPError as error:
        row.update(status=error.code, location=error.headers.get("Location"), server=error.headers.get("Server"))
        error.close()
    except (URLError, OSError) as error:
        row.update(status=None, error=str(error))
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        receipts = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
