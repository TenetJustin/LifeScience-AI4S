"""Verify NCHS report provenance and named survey guide endpoints without payloads."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "ba93acc0241adab029fa39d63a191a3f1f374402"
CDC = "https://www.cdc.gov"
NSFG = CDC + "/nchs/nsfg"
DOC = NSFG + "/documentation/"
STACK = "https://stacks.cdc.gov/view/cdc/147886"
DOI = "10.15620/cdc/147886"
PUBMED_QUERY = urlencode({"db": "pubmed", "term": DOI + "[doi]", "retmode": "json", "retmax": "1"})
SOURCES = {
    "CDC_STACKS_REPORT": ("GET", STACK, "text/html"),
    "CDC_STACKS_REPORT_PDF": ("HEAD", STACK + "/cdc_147886_DS1.pdf", None),
    "NCHS_REPORT_PDF": ("HEAD", CDC + "/nchs/data/nhsr/nhsr202.pdf", None),
    "DOI_HEAD": ("HEAD", "https://doi.org/" + DOI, None),
    "CROSSREF_REPORT": ("GET", "https://api.crossref.org/works/" + DOI, "application/json"),
    "DATACITE_DOI_PROBE": ("GET", "https://api.datacite.org/dois/" + DOI, "application/json"),
    "PUBMED_EXACT_QUERY": ("GET", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + PUBMED_QUERY, "application/json"),
    "NSFG_INDEX": ("GET", DOC + "index.html", "text/html"),
    "NSFG_2015_17_DOC": ("GET", DOC + "2015-2017.html", "text/html"),
    "NSFG_2017_19_DOC": ("GET", DOC + "2017-2019.html", "text/html"),
    "NSFG_2015_17_ALIAS": ("GET", NSFG + "/nsfg_2015_2017_puf.htm", "text/html"),
    "NSFG_2017_19_ALIAS": ("GET", NSFG + "/nsfg_2017_2019_puf.htm", "text/html"),
    "NSFG_COMBINING_GUIDE": ("GET", DOC + "combining-data.html", "text/html"),
    "COMBINED_URL_DIAGNOSTIC": ("HEAD", DOC + "2015-2019.html", None),
}
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
LIMIT = 600_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SelectedHTML(HTMLParser):
    def __init__(self, body, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.text = []
        self.links = set()
        self.meta = {}
        self.refresh = []
        self.feed(body.decode("utf-8"))

    def handle_data(self, text):
        self.text.append(text)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a" and values.get("href"):
            self.links.add(urljoin(self.url, values["href"]))
        if tag == "meta" and values.get("name", "").startswith("citation_"):
            self.meta[values["name"]] = values.get("content")
        if tag == "meta" and values.get("http-equiv", "").lower() == "refresh":
            target = urlsplit(urljoin(self.url, values["content"].split("url=", 1)[1]))
            self.refresh.append(target._replace(query="", fragment="").geturl())


def metadata(source, content, url, kind):
    if kind == "application/json":
        document = json.loads(content)
        if source == "PUBMED_EXACT_QUERY":
            return {"hits": int(document["esearchresult"]["count"])}
        row = document["message"]
        return {field: row.get(field) for field in ("DOI", "title", "type", "published", "resource", "license", "relation")}
    page = SelectedHTML(content, url)
    text = " ".join(" ".join(page.text).split())
    if source == "CDC_STACKS_REPORT":
        return {
            "bibliographic_title": page.meta["citation_title"],
            "publisher_pdf_url": page.meta["citation_pdf_url"],
            "national_estimate_for_women_and_men": "updated national estimates of infertility in U.S. women and men" in text,
            "publisher_names_survey": "Source : National Survey of Family Growth" in text,
            "report_public_domain_badge": "Public Domain" in text,
            "report_number": "Issue: 202" in text,
        }
    if source.endswith("_ALIAS"):
        return {"html_refresh_targets_without_tracking": page.refresh}
    if source == "NSFG_INDEX":
        return {
            "links_both_public_use_cycle_catalogues": all(DOC + version + ".html" in page.links
                                                         for version in ("2015-2017", "2017-2019")),
            "links_specialized_combining_guide": DOC + "combining-data.html" in page.links,
            "links_literal_combined_year_product": DOC + "2015-2019.html" in page.links,
        }
    if source == "NSFG_COMBINING_GUIDE":
        return {"names_combining_guide": "Combining 2011–2019 NSFG Data" in text}
    years = "2015–2017" if source == "NSFG_2015_17_DOC" else "2017–2019"
    return {
        "names_documentation_cycle": years in text,
        "describes_public_use_files": "Access public-use data files and important technical information" in text,
        "cross_references_combining_guide": DOC + "combining-data.html" in page.links,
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
                raise ValueError(f"Unexpected metadata type: {key}")
            body = response.read(LIMIT + 1)
            if len(body) > LIMIT:
                raise ValueError(f"Metadata response exceeds limit: {key}")
            row.update({
                "metadata_bytes": len(body), "metadata_sha256": sha256(body).hexdigest(),
                "observed": metadata(key, body, url, expected),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "scientific_file_or_pdf_body_requests": 0,
        "sources": rows,
    }, ensure_ascii=False, indent=2))
