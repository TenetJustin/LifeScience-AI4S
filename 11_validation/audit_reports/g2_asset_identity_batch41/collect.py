"""Read USDA public release and rights catalogues without file bodies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "9d5ff69bb835a343acfa7d506a5ed16bd2fafc14"
FDC = "https://fdc.nal.usda.gov"
PORTAL = FDC + "/fdc-datasets/"
ARS = "https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR/SR28/"
HISTORICAL = PORTAL + "SR-Legacy-Archive/"
ARTICLE_DOI = "10.1093/ajcn/nqab397"
SOURCES = {
    "USDA_RELEASE_CATALOGUE": ("GET", FDC + "/download-datasets/", "text/html"),
    "USDA_DATA_DOCUMENTATION": ("GET", FDC + "/data-documentation/", "text/html"),
    "USDA_FDC_TERMS": ("GET", FDC + "/api-guide/", "text/html"),
    "USDA_WRONG_LEGACY_ROUTE": ("HEAD", FDC + "/food-composition-data-types/", None),
    "USDA_ARS_OLD_PAGE": ("HEAD", "https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/nutrient-data-laboratory/docs/sr28-download-files/", None),
    "ARTICLE_PUBLISHER_REGISTRATION": ("GET", "https://api.crossref.org/works/" + ARTICLE_DOI, "application/json"),
    "SR28_FDC_ASCII": ("HEAD", HISTORICAL + "sr28asc.zip", None),
    "SR28_FDC_PATCH": ("HEAD", HISTORICAL + "sr28upd0516.zip", None),
    "SR28_FDC_DOCUMENTATION": ("HEAD", HISTORICAL + "sr28_doc.pdf", None),
    "SR28_ARS_ASCII": ("HEAD", ARS + "dnload/sr28asc.zip", None),
    "SR28_ARS_PATCH": ("HEAD", ARS + "dnload/sr28upd0516.zip", None),
    "SR_LEGACY_FDC_JSON": ("HEAD", PORTAL + "FoodData_Central_sr_legacy_food_json_2018-04.zip", None),
    "SR_LEGACY_FDC_CSV": ("HEAD", PORTAL + "FoodData_Central_sr_legacy_food_csv_2018-04.zip", None),
}
CATALOGUED = ("SR28_FDC_ASCII", "SR28_FDC_PATCH", "SR28_FDC_DOCUMENTATION", "SR_LEGACY_FDC_JSON", "SR_LEGACY_FDC_CSV")
ANCHORS = {
    "USDA_RELEASE_CATALOGUE": {
        "first_release_and_correction": "SR28 September 2015 (revised May 2016)",
        "separate_patch": "Patch file released May 2016: SR28UPD0516.zip",
        "sr28_suggested_citation": "USDA National Nutrient Database for Standard Reference, Release 28 (Slightly revised). Version Current: May 2016.",
        "last_release": "SR Legacy is the final release of the Standard Reference data type. These data will not be updated.",
        "historical_scope": "Earlier versions of Standard Reference (i.e., SR 17 through 28)",
        "current_download_month": "SR Legacy 04/2018 April 2018 (JSON) April 2018 (CSV)",
    },
    "USDA_DATA_DOCUMENTATION": {
        "legacy_food_composition": "Historic data on food components including nutrients derived from analyses, calculations, and published literature",
        "legacy_source_database": "USDA: based on Standard Reference originally available via the USDA National Nutrient Database (NNDB)",
        "legacy_status": "Final release April 2018",
        "overview_publication": "USDA's FoodData Central: what is it and why is it needed today?",
    },
    "USDA_FDC_TERMS": {
        "fdc_data_public_domain": "FoodData Central data are in the public domain and they are not copyrighted.",
        "fdc_data_cc0": "They are published under CC0 1.0 Universal (CC0 1.0)",
        "credit_requested": "we request that users list FoodData Central as the source of the data",
    },
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
MAX_METADATA_BYTES = 500_000


class DoNotFollow(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class MetadataHTML(HTMLParser):
    def __init__(self, body, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.parts = []
        self.current = None
        self.labels = {}
        self.link_parts = []
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = dict(attrs).get("href")
            self.link_parts = []

    def handle_data(self, data):
        self.parts.append(data)
        if self.current:
            self.link_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            url = urljoin(self.url, self.current)
            self.labels[url] = " ".join(" ".join(self.link_parts).split())
            self.current = None


def extract(key, body, url, kind):
    if kind == "application/json":
        paper = json.loads(body)["message"]
        data = {name: paper.get(name) for name in ("DOI", "type", "title", "published", "relation")}
        data["publisher_copyright"] = [item["value"] for item in paper.get("assertion", []) if item.get("name") == "copyright"]
        return data
    page = MetadataHTML(body, url)
    text = " ".join(" ".join(page.parts).split())
    response = {"anchors": {name: sentence in text for name, sentence in ANCHORS[key].items()}}
    if key == "USDA_RELEASE_CATALOGUE":
        response["selected_catalogue_cards"] = {
            source_id: {"url": SOURCES[source_id][1], "label": page.labels.get(SOURCES[source_id][1])}
            for source_id in CATALOGUED
        }
    if key == "USDA_DATA_DOCUMENTATION":
        response["link_to_general_fdc_paper"] = "https://doi.org/" + ARTICLE_DOI in page.labels
    return response


def fetch(task):
    key, (method, url, expected) = task
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(DoNotFollow()).open(request, timeout=18)
    except HTTPError as error:
        response = error
    with response:
        record = {
            "id": key, "method": method, "url": url, "status": response.code,
            "effective_url": response.geturl(),
            "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected catalogue type for {key}")
            body = response.read(MAX_METADATA_BYTES + 1)
            if len(body) > MAX_METADATA_BYTES:
                raise ValueError(f"Catalogue response exceeds bound for {key}")
            record.update({
                "metadata_bytes": len(body), "metadata_sha256": sha256(body).hexdigest(),
                "observed": extract(key, body, url, expected),
            })
    return record


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "archive_or_pdf_body_requests": 0,
        "sources": records,
    }, ensure_ascii=False, indent=2))
