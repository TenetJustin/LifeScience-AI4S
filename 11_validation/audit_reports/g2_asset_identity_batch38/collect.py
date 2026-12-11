"""Inspect NIST catalogue records and permissions without retrieving data files."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4"
PORTAL = "https://data.nist.gov/od/id/"
ARK = PORTAL + "ark:/88434/mds002gn2f"
GUID = PORTAL + "FF429BC178798B3EE0431A570681E858232"
PROJECT = "https://www.nist.gov/programs-projects/nist-standard-reference-simulation-website"
POLICY = "https://www.nist.gov/open/license"
METHOD_DOI = "10.1063/1.1572463"
SOURCES = {
    "NIST_V100": ("GET", ARK + "/pdr:v/1.0.0", "application/json"),
    "NIST_V101": ("GET", ARK + "/pdr:v/1.0.1", "application/json"),
    "NIST_CANONICAL_ARK": ("GET", ARK, "application/json"),
    "NIST_GUID": ("GET", GUID, "application/json"),
    "DATACITE_PROJECT_DOI": ("GET", "https://api.datacite.org/dois/10.18434/T4M88Q", "application/json"),
    "DATACITE_ARCHIVE_DOI": ("GET", "https://api.datacite.org/dois/10.18434/mds2-232", "application/json"),
    "RESOLVE_PROJECT_HEAD": ("HEAD", "https://doi.org/10.18434/T4M88Q", None),
    "RESOLVE_ARCHIVE_HEAD": ("HEAD", "https://doi.org/10.18434/mds2-232", None),
    "NIST_PROJECT": ("GET", PROJECT, "text/html"),
    "NIST_TERMS": ("GET", POLICY, "text/html"),
    "NIST_FLUID_INDEX": ("GET", "https://www.nist.gov/mml/csd/chemical-informatics-group/lennard-jones-fluid-properties", "text/html"),
    "METHOD_CROSSREF": ("GET", "https://api.crossref.org/works/" + METHOD_DOI, "application/json"),
}
ANCHORS = {
    "NIST_PROJECT": {
        "product": "NIST Standard Reference Database 173",
        "website_content_update": "Last Update to Data Content: September 2024",
        "describes_ongoing_project": "The Standard Reference Simulation Website is an ongoing project",
    },
    "NIST_TERMS": {
        "distinct_srd_section": "Standard Reference Data (SRD)",
        "srd_rights_may_be_secured": "empowers the Secretary of Commerce to secure copyright on behalf of the United States in Standard Reference Data (SRD) prepared by NIST",
        "non_srd_scope": "Data/works created by NIST employees that are not covered by the Standard Reference Data Act",
        "separate_srd_licensing": "For SRD that is licensed, licensing information is available at",
    },
    "NIST_FLUID_INDEX": {"reference_material_subject": "Lennard-Jones Fluid Properties", "reference_list": "References"},
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
MAX_PAGE_BYTES = 500_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class OfficialPage(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.links = []
        self.feed(body.decode("utf-8"))

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == "a" and dict(attrs).get("href"):
            self.links.append(dict(attrs)["href"])


def html_metadata(key, body, url):
    page = OfficialPage(body)
    text = " ".join(" ".join(page.parts).split())
    response = {"anchors": {name: anchor in text for name, anchor in ANCHORS[key].items()}}
    if key == "NIST_PROJECT":
        response["projects_own_doi_link"] = "https://doi.org/10.18434/T4M88Q" in page.links
    if key == "NIST_FLUID_INDEX":
        response["bibliographically_links_method_article"] = any(
            urljoin(url, link) == "https://dx.doi.org/" + METHOD_DOI for link in page.links)
    return response


def choose(mapping, fields):
    return {name: mapping.get(name) for name in fields}


def json_metadata(key, body):
    data = json.loads(body)
    if key.startswith("DATACITE_"):
        return choose(data["data"]["attributes"], (
            "doi", "version", "titles", "publicationYear", "dates", "created", "registered",
            "url", "contentUrl", "rightsList", "relatedIdentifiers"))
    if key == "METHOD_CROSSREF":
        return choose(data["message"], ("DOI", "type", "published", "publisher", "title", "relation"))
    record = choose(data, ("@id", "doi", "title", "version", "ediid", "landingPage", "accessLevel",
                           "status", "modified", "issued", "license"))
    record["release_history"] = [choose(row, ("@id", "version", "issued", "location", "description"))
                                 for row in data["releaseHistory"]["hasRelease"]]
    record["component_metadata"] = [
        choose(row, ("@id", "@type", "accessURL", "downloadURL", "format")) for row in data["components"]
    ]
    return record


def fetch(item):
    key, (method, url, expected_format) = item
    opener = build_opener(NoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = opener.open(request, timeout=16)
    except HTTPError as error:
        response = error
    with response:
        result = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            content_type = response.headers.get_content_type()
            if content_type != expected_format:
                raise ValueError(f"Unexpected catalogue format: {key}")
            raw = response.read(MAX_PAGE_BYTES + 1)
            if len(raw) > MAX_PAGE_BYTES:
                raise ValueError(f"Catalogue exceeds size bound: {key}")
            result.update({
                "metadata_bytes": len(raw), "metadata_sha256": sha256(raw).hexdigest(),
                "observed": html_metadata(key, raw, url) if content_type == "text/html" else json_metadata(key, raw),
            })
    return result


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as workers:
        results = list(workers.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "scientific_file_requests": 0,
        "sources": results,
    }, ensure_ascii=False, indent=2))
