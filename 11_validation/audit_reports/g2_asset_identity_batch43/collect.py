"""Inspect the fixed ordinary-water standard and its article without PDF bodies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
import subprocess
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "522949b5f52a1d10c98dbf1425697962caf42350"
IAPWS = "https://iapws.org"
CURRENT = IAPWS + "/technical-guidance/release/viscosity"
NIST = "https://www.nist.gov"
DOI = "10.1063/1.3088050"
SOURCES = {
    "IAPWS_RELEASE": ("GET", CURRENT, "text/html"),
    "IAPWS_OLD_RELEASE_ALIAS": ("HEAD", IAPWS + "/documents/release/viscosity", None),
    "IAPWS_OLD_PDF_ALIAS": ("HEAD", IAPWS + "/relguide/visc.pdf", None),
    "IAPWS_CURRENT_DOWNLOAD": ("HEAD", CURRENT + ".download", None),
    "IAPWS_CURRENT_PDF": ("HEAD", IAPWS + "/public/documents/FPpx6/visc.pdf", None),
    "IAPWS_TERMS_PROBE": ("HEAD", IAPWS + "/terms-and-conditions", None),
    "NIST_ARTICLE_RECORD": ("GET", NIST + "/publications/new-international-formulation-viscosity-h2o", "text/html"),
    "NIST_GENERAL_TERMS": ("GET", NIST + "/open/license", "text/html"),
    "NIST_ARTICLE_PDF": ("HEAD", "https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=832389", None),
    "AIP_PUBLICATION": ("HEAD", "https://pubs.aip.org/jpr/article/38/2/101/895558/New-International-Formulation-for-the-Viscosity-of", None),
    "CROSSREF_ARTICLE": ("GET", "https://api.crossref.org/works/" + DOI, "application/json"),
}
ANCHORS = {
    "IAPWS_RELEASE": {
        "official_identifier": "R12-08: Release on the IAPWS Formulation 2008 for the Viscosity of Ordinary Water Substance",
        "formal_page_listing_date": "Release date: 29 May 2018",
        "historical_release_and_replacement": "This Release was adopted by IAPWS in 2008, replacing the previous Release of 1985 (which had most recently been revised in 2003).",
        "editorial_correction": "Minor editorial changes (updating references) were made to the document in 2012; the technical content was unchanged.",
        "site_copyright_notice": "Copyright © IAPWS The International Association for the Properties of Water and Steam",
    },
    "NIST_ARTICLE_RECORD": {
        "ordinary_water_reference": "a Release on the IAPWS Formulation 2008 for the Viscosity of Ordinary Water Substance",
        "publication_date": "Published April 21, 2009",
    },
    "NIST_GENERAL_TERMS": {
        "third_party_condition": "Some works published by NIST may have been written by third parties and may be subject to copyright protection.",
    },
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location", "Content-Disposition")
MAX_BYTES = 600_000


class StrictNoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SelectedHTML(HTMLParser):
    def __init__(self, raw, url):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.links = set()
        self.url = url
        self.feed(raw.decode("utf-8"))

    def handle_data(self, data):
        self.text.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == "a" and dict(attrs).get("href"):
            self.links.add(urljoin(self.url, dict(attrs)["href"]))


def extract(key, body, url, kind):
    if kind == "application/json":
        paper = json.loads(body)["message"]
        fields = ("DOI", "type", "published", "volume", "issue", "license", "relation", "resource")
        data = {field: paper.get(field) for field in fields}
        data["selected_iapws_references"] = [
            {field: row[field] for field in ("key", "volume-title", "author", "year") if field in row}
            for row in paper.get("reference", []) if row.get("key", "").endswith(("_c27", "_c28"))
        ]
        return data
    page = SelectedHTML(body, url)
    normalised = " ".join(" ".join(page.text).split())
    result = {"anchors": {name: phrase in normalised for name, phrase in ANCHORS[key].items()}}
    if key in ("IAPWS_RELEASE", "NIST_ARTICLE_RECORD"):
        target = "IAPWS_CURRENT_DOWNLOAD" if key == "IAPWS_RELEASE" else "NIST_ARTICLE_PDF"
        result["official_links_document"] = SOURCES[target][1] in page.links
    return result


def request_one(item):
    key, (method, url, expected) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(StrictNoRedirect()).open(request, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {field: response.headers.get(field) for field in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected catalogue type: {key}")
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise ValueError(f"Catalogue exceeds size bound: {key}")
            row.update({
                "metadata_bytes": len(body), "metadata_sha256": sha256(body).hexdigest(),
                "observed": extract(key, body, url, expected),
            })
    return row


def nist_cross_client_head():
    url = SOURCES["NIST_ARTICLE_PDF"][1]
    raw = subprocess.check_output(["curl", "--silent", "--show-error", "--head", "--max-time", "12", url], text=True)
    response_headers = {}
    status = None
    for line in raw.splitlines():
        if line.startswith("HTTP/"):
            status = int(line.split()[1])
            response_headers.clear()
        elif ":" in line:
            field, value = line.split(":", maxsplit=1)
            response_headers[field.lower()] = value.strip()
    return {
        "method": "HEAD", "url": url, "status": status,
        "headers": {field: response_headers.get(field.lower()) for field in HEADERS},
    }


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(request_one, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "pdf_or_science_file_body_requests": 0,
        "sources": rows,
        "nist_cross_client_head": nist_cross_client_head(),
    }, ensure_ascii=False, indent=2))
