"""Capture NEON edition and documentation metadata without file retrieval."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 525000
P = "DP1.10055.001"
NEON = "https://data.neonscience.org"
DOIS = {"2025": "10.48443/6e2g-9e81", "2026": "10.48443/p75s-7p48"}
GUIDES = {edition: f"NEON_phenology_userGuide_v{edition}" for edition in ("F", "G")}
QUICK_START = "NEON.QSG.DP1.10055.001v2"
SOURCES = {"P60-PRODUCT": ("GET", f"{NEON}/api/v0/products/{P}", "application/json")}
for year, doi in DOIS.items():
    release = "RELEASE-" + year
    SOURCES[f"P60-ISSUE-{year}"] = ("GET", f"{NEON}/api/v0/releases/{release}", "application/json")
    SOURCES[f"P60-DATACITE-{year}"] = ("GET", "https://api.datacite.org/dois/" + doi, "application/json")
    SOURCES[f"P60-PAGE-{year}"] = ("GET", f"{NEON}/data-products/{P}/{release}", "text/html")
for letter, title in GUIDES.items():
    SOURCES[f"P60-GUIDE-{letter}"] = ("HEAD", f"{NEON}/api/v0/documents/{title}", "application/pdf")


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pick(record, keys):
    return {key: record.get(key) for key in keys}


def project(key, body):
    if key.startswith("P60-PAGE-"):
        markup = body.decode("utf-8", "replace")
        pattern = r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>'
        rows = [json.loads(match.group(1)) for match in re.finditer(pattern, markup, re.S)]
        return {
            "dataset_rows": [pick(row, ("@type", "identifier", "name", "version", "license"))
                             for row in rows if isinstance(row, dict) and row.get("@type") == "Dataset"],
        }
    data = json.loads(body)["data"]
    if key.startswith("P60-DATACITE-"):
        return pick(data["attributes"], ("doi", "version", "identifiers", "dates", "rightsList", "relatedIdentifiers", "url"))
    if key.startswith("P60-ISSUE-"):
        rows = [item for item in data["dataProducts"] if item["productCode"] == P]
        return {
            **pick(data, ("release", "generationDate")),
            "release_artifact_types": [row["type"] for row in data["artifacts"]],
            "product_rows": [pick(row, ("productCode", "productName", "productDoi")) for row in rows],
            "selected_product_entry_keys": sorted(rows[0]) if len(rows) == 1 else None,
        }
    wanted_specs = set(GUIDES.values()) | {QUICK_START}
    return {
        **pick(data, ("productCode", "productName", "productCategory")),
        "release_records": [pick(row, ("release", "generationDate", "productDoi")) for row in data["releases"]
                            if row["release"] in {"RELEASE-" + year for year in DOIS}],
        "selected_specs": [
            {**pick(row, ("specNumber", "specId", "specType", "specSize")), "keys": sorted(row)}
            for row in data["specs"] if row["specNumber"] in wanted_specs
        ],
    }


def fetch(key):
    method, url, accept = SOURCES[key]
    receipt = {"method": method, "url": url, "redirect_followed": False,
               "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": accept})
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            receipt.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "HEAD":
                receipt["headers"] = {field: response.headers.get(field) for field in (
                    "Content-Length", "Content-Disposition", "ETag", "Last-Modified",
                )}
            else:
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    receipt["projection_error"] = "metadata exceeded response byte bound"
                else:
                    receipt.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        receipt["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        receipt["projection_error"] = str(error)
    except HTTPError as error:
        receipt.update(status=error.code, location=error.headers.get("Location"), server=error.headers.get("Server"))
        error.close()
    except (URLError, OSError) as error:
        receipt.update(status=None, error=str(error))
    return receipt


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        receipts = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
