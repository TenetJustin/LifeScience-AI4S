"""Capture publisher and registrar metadata for the fixed BBS analysis release."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


DOI = "10.5066/p13nu2pr"
SOURCE_DOI = "10.5066/p14snuv4"
ARTIFACT = "https://www.sciencebase.gov/catalog/item/692f0fa7d4be026ff273a98e"
PAGE = "https://www.usgs.gov/data/north-american-breeding-bird-survey-analysis-results-1966-2024"
LIMIT = 250000
SOURCES = {
    "B53-USGS": ("GET", PAGE),
    "B53-DATACITE": ("GET", "https://api.datacite.org/dois/" + DOI),
    "B53-DOI": ("HEAD", "https://doi.org/" + DOI),
    "B53-SCIENCEBASE": ("HEAD", ARTIFACT),
    "B53-SCIENCEBASE-JSON": ("GET", ARTIFACT + "?format=json"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def project(key, body):
    if key == "B53-DATACITE":
        attrs = json.loads(body)["data"]["attributes"]
        fields = (
            "doi", "titles", "types", "publisher", "version", "dates", "publicationYear", "registered",
            "rightsList", "relatedIdentifiers", "url", "formats",
        )
        return {field: attrs.get(field) for field in fields}
    if key == "B53-SCIENCEBASE-JSON":
        attrs = json.loads(body)
        return {field: attrs.get(field) for field in ("id", "title", "dates", "distributionStatement", "useConstraints")}
    markup = body.decode("utf-8", "replace")
    text = " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())
    date = re.search(r'\bAnalysis Results (\d{4})\s*-\s*(\d{4}) ([A-Z][a-z]+ \d{1,2}, \d{4}) View Data Release', text)
    year = re.search(r"Citation Information Publication Year (\d{4})", text)
    return {
        "edition_date": datetime.strptime(date.group(3), "%B %d, %Y").date().isoformat() if date else None,
        "analysis_year_span": [int(date.group(1)), int(date.group(2))] if date else None,
        "citation_year": int(year.group(1)) if year else None,
        "links_analysis_doi": ("https://doi.org/" + DOI) in markup.lower(),
        "links_survey_input_doi": ("https://doi.org/" + SOURCE_DOI) in markup.lower(),
        "states_population_change_and_abundance_estimates": "population change and abundance estimates" in text.lower(),
        "states_estimated_from_bbs_data": "estimated from north american breeding bird survey (bbs) data" in text.lower(),
    }


def fetch(key):
    method, url = SOURCES[key]
    receipt = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "followed_redirect": False,
    }
    request = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit",
        "Accept": "text/html" if key in {"B53-USGS", "B53-DOI"} else "application/json",
    })
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=10) as response:
            receipt.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    receipt["projection_error"] = "metadata exceeded request limit"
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
    with ThreadPoolExecutor(max_workers=4) as pool:
        receipts = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
