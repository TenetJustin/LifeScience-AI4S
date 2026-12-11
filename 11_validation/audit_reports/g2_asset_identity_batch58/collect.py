"""Capture catalogue entries and document response headers without fetching PDFs."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 170000
S3 = "https://esa-worldcover.s3.eu-central-1.amazonaws.com"
REPORT = S3 + "/v200/2021/docs/WorldCover_PVR_V2.0.pdf"
HISTORICAL = S3 + "/v100/2020/docs/WorldCover_PVR_V1.1.pdf"
DATACITE_SUBJECT = 'titles.title:"WorldCover Product Validation Report"'
CROSSREF_SUBJECT = "WorldCover Product Validation Report V2.0"
DOI = "10.5281/zenodo.7254221"
SOURCES = {
    "W58-ESA": ("GET", "https://esa-worldcover.org/en/data-access", "text/html"),
    "W58-VITO-TERMS": ("GET", "https://vito.be/en/terms-and-conditions-use", "text/html"),
    "W58-PVR2": ("HEAD", REPORT, "application/pdf"),
    "W58-PVR1-CURRENT": ("HEAD", HISTORICAL, "application/pdf"),
    "W58-PVR1-OLD": ("HEAD", "https://worldcover2020.esa.int/data/docs/WorldCover_PVR_V1.1.pdf", "application/pdf"),
    "W58-MAP-DOI": ("GET", "https://api.datacite.org/dois/" + DOI, "application/json"),
    "W58-REPORT-DATACITE": ("GET", "https://api.datacite.org/dois?" + urlencode({
        "query": DATACITE_SUBJECT, "page[size]": 6,
    }), "application/json"),
    "W58-REPORT-CROSSREF": ("GET", "https://api.crossref.org/works?" + urlencode({
        "query.title": CROSSREF_SUBJECT, "rows": 4, "select": "DOI,title,type,relation",
    }), "application/json"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def normal_title(value):
    return " ".join(re.findall(r"[a-z0-9]+", value.casefold()))


def project(key, body):
    if key == "W58-MAP-DOI":
        info = json.loads(body)["data"]["attributes"]
        return {field: info.get(field) for field in ("doi", "titles", "version", "types", "dates", "rightsList", "relatedIdentifiers")}
    if key == "W58-REPORT-DATACITE":
        info = json.loads(body)
        return {"query": DATACITE_SUBJECT, "total": info["meta"]["total"], "returned_count": len(info["data"])}
    if key == "W58-REPORT-CROSSREF":
        rows = json.loads(body)["message"]["items"]
        return {
            "query": CROSSREF_SUBJECT,
            "returned_count": len(rows),
            "matching_dois": [row["DOI"] for row in rows
                              if any(normal_title(name) == normal_title(CROSSREF_SUBJECT) for name in row.get("title", []))],
        }
    markup = body.decode("utf-8", "replace")
    text = text_of(markup)
    if key == "W58-VITO-TERMS":
        return {
            "website_intellectual_property_clause": "the exclusive property of VITO or its licensors" in text,
            "mentions_worldcover": "worldcover" in text.casefold(),
            "mentions_named_report": CROSSREF_SUBJECT.casefold() in text.casefold(),
        }
    links = re.findall(r'<a[^>]*?href\s*=\s*[\'"]([^\'"]+)[\'"][^>]*>(.*?)</a>', markup, re.I | re.S)
    return {
        "validation_report_links": [{"href": unescape(href), "label": text_of(label)} for href, label in links
                                    if href in {REPORT, HISTORICAL}],
        "has_worldcover_2021_v200_label": "WorldCover 2021 v200" in text,
        "states_independent_statistical_and_spatial_roles": (
            "independently validated by Wageningen University (statistical accuracy) and IIASA (spatial accuracy)" in text
        ),
        "links_dataset_license": any("creativecommons.org/licenses/by/4.0/" in href for href, _ in links),
        "dataset_acknowledgement_required": "Publications, models and data products that make use of these datasets" in text,
        "footer_terms_links": [href for href, label in links if text_of(label) == "Terms and conditions"],
    }


def fetch(key):
    method, url, expected = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": expected})
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "HEAD":
                row["headers"] = {name: response.headers.get(name) for name in (
                    "Content-Length", "Last-Modified", "ETag", "x-amz-checksum-sha256", "x-amz-version-id", "x-amz-meta-license",
                )}
            else:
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
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
