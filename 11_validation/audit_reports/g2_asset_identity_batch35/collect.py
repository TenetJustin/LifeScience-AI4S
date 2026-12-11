"""Read publisher reference fields and NIST status, with a strict redirect stop."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "694aa11a86a319f550584f50fcf20ff43b0c8589"
NIST = "https://tsapps.nist.gov"
HISTORIC_REFERENCE = "https://www-s.nist.gov/srmors/view_cert.cfm?srm=1950"
SOURCES = {
    "NIST_CURRENT_CERTIFICATE_HEAD": ("HEAD", NIST + "/srmext/certificates/1950.pdf", None),
    "NIST_OLD_CITATION_HEAD": ("HEAD", HISTORIC_REFERENCE, None),
    "NIST_OLD_SERVICE_VARIANT_HEAD": ("HEAD", NIST + "/srmors/view_cert.cfm?srm=1950", None),
    "NIST_ARCHIVE_DIAGNOSTIC": ("GET", NIST + "/srmext/certificates/archives/1950.pdf", "text/html"),
    "SISKOS_PUBLISHER_REGISTRATION": ("GET", "https://api.crossref.org/works/10.1021/acs.analchem.6b02930", "application/json"),
    "BOWDEN_PUBLISHER_REGISTRATION": ("GET", "https://api.crossref.org/works/10.1194/jlr.M079012", "application/json"),
    "NIST_REPORT_REGISTRATION": ("GET", "https://api.crossref.org/works/10.6028/NIST.IR.8185", "application/json"),
    "SISKOS_BIBLIOGRAPHY": ("GET", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6317696/", "text/html"),
    "BOWDEN_BIBLIOGRAPHY": ("GET", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5711491/", "text/html"),
}
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
MAX_RESPONSE_BYTES = 600_000


def is_certificate_reference(text):
    return "Certificate of Analysis" in text and "Standard Reference Material 1950" in text


class StrictNoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PublicCitationHTML(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.in_cite = False
        self.parts = []
        self.cite_parts = []
        self.certificate_citations = []
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag == "cite":
            self.in_cite = True
            self.cite_parts = []

    def handle_endtag(self, tag):
        if tag == "cite":
            self.in_cite = False
            text = " ".join("".join(self.cite_parts).split())
            if is_certificate_reference(text):
                self.certificate_citations.append(text)

    def handle_data(self, data):
        self.parts.append(data)
        if self.in_cite:
            self.cite_parts.append(data)


def publication(body, key):
    message = json.loads(body)["message"]
    fields = ("DOI", "type", "publisher", "title", "published", "published-print", "published-online", "volume", "issue")
    result = {field: message.get(field) for field in fields}
    if key == "NIST_REPORT_REGISTRATION":
        return result
    matching = []
    for reference in message.get("reference", []):
        titles = " ".join(reference.get(field, "") for field in ("volume-title", "article-title", "unstructured"))
        if is_certificate_reference(titles) or reference.get("DOI", "").lower() == "10.6028/nist.ir.8185":
            matching.append({field: reference[field] for field in ("key", "DOI", "year", "volume-title", "unstructured")
                             if field in reference})
    result["selected_certificate_or_report_references"] = matching
    return result


def extract(key, body, content_type):
    if content_type == "application/json":
        return publication(body, key)
    page = PublicCitationHTML(body)
    if key == "NIST_ARCHIVE_DIAGNOSTIC":
        displayed = " ".join(" ".join(page.parts).split())
        return {
            "page_not_found_message_present": "Sorry, we cannot find that page." in displayed,
            "certificate_temporarily_unavailable_present": "This certificate is temporarily unavailable." in displayed,
            "archive_service_text_present": "SRM Archived Certificates" in displayed,
        }
    return {"selected_analytical_certificate_citations": page.certificate_citations}


def fetch(item):
    key, (method, url, content_type) = item
    opener = build_opener(StrictNoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = opener.open(request, timeout=18)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url,
            "status": response.code, "effective_url": response.geturl(),
            "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != content_type:
                raise ValueError(f"Unexpected response content type: {key}")
            document = response.read(MAX_RESPONSE_BYTES + 1)
            if len(document) > MAX_RESPONSE_BYTES:
                raise ValueError(f"Response exceeds metadata size bound: {key}")
            row.update({
                "public_page_or_registry_bytes": len(document),
                "public_page_or_registry_sha256": sha256(document).hexdigest(),
                "observed": extract(key, document, content_type),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as executor:
        receipts = list(executor.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "followed_redirects": False,
        "certificate_pdf_body_requests": 0,
        "research_payload_requests": 0,
        "receipts": receipts,
    }, ensure_ascii=False, indent=2))
