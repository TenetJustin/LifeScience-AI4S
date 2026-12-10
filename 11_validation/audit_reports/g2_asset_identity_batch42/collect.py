"""Read specific Gaia release, citation and rights records without science data."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "db01baf63706ad4f15d064243b1edd306586d7ed"
ESA = "https://www.cosmos.esa.int"
GAIA = ESA + "/web/gaia"
DOC = "https://gea.esac.esa.int/archive/documentation/"
DOI_ROOT = "https://archives.esac.esa.int/doi/html/data/astronomy/gaia/"
CROSSREF = "https://api.crossref.org/works/"
DATACITE = "https://api.datacite.org/dois/"
SOURCES = {
    "EDR3_RELEASE": ("GET", GAIA + "/early-data-release-3", "text/html"),
    "DR3_RELEASE": ("GET", GAIA + "/dr3", "text/html"),
    "ESA_DATA_LICENSE": ("GET", ESA + "/web/gaia-users/license", "text/html"),
    "ESA_ARCHIVE_TERMS": ("GET", ESA + "/web/esdc/terms-and-conditions", "text/html"),
    "EDR3_PAPERS": ("GET", GAIA + "/edr3-papers", "text/html"),
    "DR3_PAPERS": ("GET", GAIA + "/dr3-papers", "text/html"),
    "ESA_CREDITS": ("GET", ESA + "/web/gaia-users/credits", "text/html"),
    "EDR3_JOURNAL": ("GET", CROSSREF + "10.1051/0004-6361/202039657", "application/json"),
    "DR3_JOURNAL": ("GET", CROSSREF + "10.1051/0004-6361/202243940", "application/json"),
    "EDR3_UBFC_REGISTRY": ("GET", DATACITE + "10.25666/dataosu-2021-09-09", "application/json"),
    "DR3_UBFC_REGISTRY": ("GET", DATACITE + "10.25666/dataubfc-2022-10-26", "application/json"),
    "EDR3_DOCUMENTATION_HEAD": ("HEAD", DOC + "GEDR3/", None),
    "DR3_DOCUMENTATION_HEAD": ("HEAD", DOC + "GDR3/", None),
    "EDR3_ESA_DOI_ENTRY": ("HEAD", DOI_ROOT + "EDR3.html", None),
    "DR3_ESA_DOI_ENTRY": ("HEAD", DOI_ROOT + "DR3.html", None),
    "EDR3_ESA_DOI_HTTPS_DIAGNOSTIC": ("HEAD", DOI_ROOT.replace("archives.", "esdcdoi.") + "EDR3.html", None),
    "DR3_ESA_DOI_HTTPS_DIAGNOSTIC": ("HEAD", DOI_ROOT.replace("archives.", "esdcdoi.") + "DR3.html", None),
    "UNVERIFIED_DR3_DOI_CLAIM": ("HEAD", DATACITE + "10.5270/esa-1ug3epy", None),
}
ANCHORS = {
    "EDR3_RELEASE": {"edr3_identity": "Gaia Early Data Release 3", "release_date": "3 December 2020"},
    "DR3_RELEASE": {
        "release_date": "Gaia Data Release 3 (Gaia DR3) has been released on 13 June 2022.",
        "compared_early_base": "The Gaia DR3 catalogue builds upon the Early Data Release 3",
        "shared_calibration_scope": "neither contains new astrometry nor new photometric calibrations",
        "g_band_corrected": "present in EDR3 corrected in Gaia DR3",
        "adds_spectra": "Mean BP/RP spectra",
        "adds_variability": "Variability analysis, together with the underlying epoch photometry",
    },
    "ESA_DATA_LICENSE": {"scope": "Gaia data are distributed under the CC BY-NC 3.0 IGO license."},
    "ESA_ARCHIVE_TERMS": {
        "noncommercial_archive_terms": "Data hosted in the ESA Space Science Archives are distributed under the CC BY-NC 3.0 IGO licence.",
        "commercial_prior_authorisation": "Prior to any commercial use by the User of any Data or Data Product",
    },
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
LIMIT = 650_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ExpectedHTML(HTMLParser):
    def __init__(self, body, url):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hrefs = set()
        self.url = url
        self.feed(body.decode("utf-8"))

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, name, attrs):
        href = dict(attrs).get("href")
        if name == "a" and href:
            self.hrefs.add(urljoin(self.url, href))


def extract(key, kind, body, url):
    if kind == "application/json":
        result = json.loads(body)
        if key.endswith("_JOURNAL"):
            paper = result["message"]
            return {field: paper.get(field) for field in ("DOI", "type", "published-online", "license")}
        registration = result["data"]["attributes"]
        # No collected date windows, positions or site details are needed for this case.
        subset = {field: registration.get(field) for field in ("doi", "version", "rightsList", "relatedIdentifiers", "publisher", "url")}
        subset["issued"] = next(item["date"] for item in registration["dates"] if item["dateType"] == "Issued")
        return subset
    page = ExpectedHTML(body, url)
    text = " ".join(" ".join(page.parts).split())
    if key in ANCHORS:
        return {"anchors": {label: phrase in text for label, phrase in ANCHORS[key].items()}}
    if key == "ESA_CREDITS":
        return {"links_both_native_doi_entries": all(DOI_ROOT + name + ".html" in page.hrefs for name in ("EDR3", "DR3"))}
    doi = SOURCES[key.replace("_PAPERS", "_JOURNAL")][1].removeprefix(CROSSREF)
    response = {"officially_links_journal": "https://doi.org/" + doi in page.hrefs}
    if key == "EDR3_PAPERS":
        response["officially_links_corrigendum"] = "https://doi.org/" + doi + "e" in page.hrefs
    return response


def get(source):
    key, (method, url, expected) = source
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=16)
    except HTTPError as error:
        response = error
    with response:
        record = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {name: response.headers.get(name) for name in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected catalogue representation: {key}")
            body = response.read(LIMIT + 1)
            if len(body) > LIMIT:
                raise ValueError(f"Catalogue response exceeds limit: {key}")
            record.update({
                "metadata_sha256": sha256(body).hexdigest(), "metadata_bytes": len(body),
                "observed": extract(key, expected, body, url)
            })
    return record


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=7) as pool:
        sources = list(pool.map(get, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "science_payload_requests": 0,
        "sources": sources,
    }, ensure_ascii=False, indent=2))
