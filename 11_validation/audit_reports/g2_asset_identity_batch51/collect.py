"""Collect public catalogue metadata for the registered USGS water-use case."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


DATA = "10.5066/f7tb15v5"
REPORT = "10.3133/cir1441"
SCIENCEBASE = "https://www.sciencebase.gov/catalog/item/get/5af3311be4b0da30c1b245d8"
LIMIT = 350000
SOURCES = {
    "U51-RELEASE": ("GET", "https://www.usgs.gov/data/estimated-use-water-united-states-county-level-data-2015"),
    "U51-REPORT": ("GET", "https://www.usgs.gov/publications/estimated-use-water-united-states-2015"),
    "U51-DATACITE": ("GET", "https://api.datacite.org/dois/" + DATA),
    "U51-CROSSREF": ("GET", "https://api.crossref.org/works/" + REPORT),
    "U51-SCIENCEBASE": ("HEAD", SCIENCEBASE),
    "U51-REPORT-PDF": ("HEAD", "https://pubs.usgs.gov/circ/1441/circ1441.pdf"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def releases(text):
    events = re.findall(r"\b(First posted|Revised) ([A-Z][a-z]+ \d{1,2}, \d{4}), ver\. (\d+\.\d+)", text)
    return [
        {"event": event, "date": datetime.strptime(date, "%B %d, %Y").date().isoformat(), "version": version}
        for event, date, version in events
    ]


def observe(key, body):
    if key == "U51-DATACITE":
        data = json.loads(body)["data"]["attributes"]
        fields = ("doi", "title", "titles", "publisher", "publicationYear", "version", "dates", "rightsList", "url", "types")
        return {
            **{field: data[field] for field in fields if field in data},
            "specific_report_relation": [
                item for item in data["relatedIdentifiers"]
                if item["relatedIdentifier"].lower().endswith(REPORT)
            ],
        }
    if key == "U51-CROSSREF":
        data = json.loads(body)["message"]
        fields = ("DOI", "type", "title", "publisher", "published", "license")
        return {
            **{field: data.get(field) for field in fields},
            "supplement_assertions": data.get("relation", {}).get("is-supplemented-by", []),
        }
    markup = body.decode("utf-8", "replace")
    text = " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())
    year = re.search(r"Citation Information Publication Year (\d{4})", text)
    if not year:
        year = re.search(r"\bPublication Year (\d{4})", text)
    details = {"citation_year": int(year.group(1)) if year else None}
    if key == "U51-RELEASE":
        return {
            **details,
            "contains_data_doi": ("https://doi.org/" + DATA) in markup.lower(),
            "links_separate_report": SOURCES["U51-REPORT"][1].removeprefix("https://www.usgs.gov") in markup,
            "version_history": releases(text),
            "v1_available_by_request": "Version 1.0 data are available upon request" in text,
            "v2_described_as_water_use_estimates_for_2015": bool(re.search(
                r"Version 2\.0: This version of the dataset contains .*? water-use estimates for 2015", text)),
            "includes_livestock_use": "livestock, and aquaculture" in text,
            "observation_scope_county_aggregate": "Data are aggregated to the county level" in text,
        }
    number = re.search(r"\bSeries Number (\d+)", text)
    return {
        **details,
        "contains_report_doi": ("https://doi.org/" + REPORT) in markup.lower(),
        "series_number": number.group(1) if number else None,
        "official_pdf_pointer": SOURCES["U51-REPORT-PDF"][1] in markup,
    }


def fetch(key):
    method, url = SOURCES[key]
    receipt = {
        "method": method,
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "followed_redirect": False,
    }
    req = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit", "Accept": "application/json",
    })
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            receipt.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    receipt["projection_error"] = "metadata response exceeded byte bound"
                else:
                    receipt.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        receipt["observed"] = observe(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        receipt["projection_error"] = str(error)
    except HTTPError as error:
        receipt.update(status=error.code, location=error.headers.get("Location"),
                       server=error.headers.get("Server"), retry_after=error.headers.get("Retry-After"),
                       proxy_reason=error.headers.get("X-Mitmproxy-Blocked-Reason"))
        error.close()
    except (URLError, OSError) as error:
        receipt.update(status=None, error=str(error))
    return receipt


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        receipts = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
