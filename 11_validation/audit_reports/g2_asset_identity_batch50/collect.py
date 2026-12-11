"""Fetch fixed public GeoLifeCLEF catalogue metadata and two scoped HEADs."""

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


LIMIT = 524288
HAL_FIELDS = (
    "title_s,docType_s,doiId_s,halId_s,version_i,publicationDate_s,submittedDate_s,"
    "releasedDate_s,uri_s,licence_s,conferenceTitle_s"
)
PAPER_TITLE = (
    "Overview of GeoLifeCLEF 2024: Species Composition Prediction with High Spatial Resolution "
    "at Continental Scale using Remote Sensing"
)
CEUR = "https://ceur-ws.org/Vol-3740/"
SOURCES = {
    "G50-ORGANIZER": ("GET", "https://www.imageclef.org/node/317"),
    "G50-CEUR": ("GET", CEUR),
    "G50-PAPER-HEAD": ("HEAD", CEUR + "paper-186.pdf"),
    "G50-HAL": ("GET", "https://api.archives-ouvertes.fr/search/?" + urlencode({
        "q": "halId_s:hal-04720817", "fl": HAL_FIELDS, "rows": 4,
    })),
    "G50-DATACITE": ("GET", "https://api.datacite.org/dois?" + urlencode({
        "query": 'titles.title:"GeoLifeCLEF 2024"', "page[size]": 8,
    })),
    "G50-GBIF-CATALOGUE": ("GET", "https://api.gbif.org/v1/dataset/search?" + urlencode({
        "q": "GeoLifeCLEF", "limit": 10,
    })),
    "G50-GBIF-TERMS": ("GET", "https://www.gbif.org/terms/data-user"),
    "G50-COMPETITION-API": ("HEAD", "https://www.kaggle.com/api/v1/competitions/data/list/geolifeclef-2024"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def project(key, body):
    if key == "G50-HAL":
        query = json.loads(body)["response"]
        return {"hits": query["numFound"], "records": query["docs"]}
    if key == "G50-DATACITE":
        query = json.loads(body)
        return {
            "hits": query["meta"]["total"],
            "records": [
                {field: row["attributes"].get(field) for field in ("doi", "titles", "types", "version")}
                for row in query["data"]
            ],
        }
    if key == "G50-GBIF-CATALOGUE":
        query = json.loads(body)
        return {
            "hits": query["count"],
            "records": [
                {field: row.get(field) for field in ("key", "title", "doi", "license")}
                for row in query["results"]
            ],
        }
    markup = body.decode("utf-8", "replace")
    text = text_of(markup)
    if key == "G50-CEUR":
        links = re.findall(r'<a\b[^>]*?href\s*=\s*[\'"]([^\'"]+)[\'"][^>]*>(.*?)</a>', markup, re.I | re.S)
        overview = [{"href": href, "title": text_of(label)} for href, label in links if text_of(label) == PAPER_TITLE]
        return {
            "overview_links": overview,
            "cc_by_4_link": "https://creativecommons.org/licenses/by/4.0/" in markup,
            "author_paper_copyright": "the individual papers by the papers' authors" in text,
            "editors_collection_copyright": "for the volume as a collection by its editors" in text,
        }
    if key == "G50-ORGANIZER":
        return {
            "mentions_presence_only": "Presence-Only (PO) occurrences" in text,
            "names_presence_only_source": bool(re.search(
                r"numerous datasets gathered from the Global Biodiversity Information Facility", text, re.I)),
            "contains_gbif_download_doi": bool(re.search(r"10\.15468/dl\.[a-z0-9]+", markup, re.I)),
            "mentions_presence_absence": "Presence-Absence (PA)" in text,
            "names_environmental_inputs": "Environmental data" in text,
        }
    return {"mentions_data_user_agreement": "data user agreement" in text.lower()}


def fetch(method, url, key):
    item = {
        "method": method,
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirect_followed": False,
    }
    request = Request(
        url, method=method,
        headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": "application/json"},
    )
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=11) as response:
            item.update(status=response.status, content_type=response.headers.get("Content-Type"),
                        listed_content_length=response.headers.get("Content-Length"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    item["projection_error"] = "metadata response exceeded byte bound"
                else:
                    item.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        item["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        item["projection_error"] = str(error)
    except HTTPError as error:
        item.update(status=error.code, location=error.headers.get("Location"),
                    server=error.headers.get("Server"),
                    proxy_reason=error.headers.get("X-Mitmproxy-Blocked-Reason"))
        error.close()
    except (URLError, OSError) as error:
        item.update(status=None, error=str(error))
    return item


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        scans = {key: pool.submit(fetch, *target, key) for key, target in SOURCES.items()}
        rows = {key: result.result() for key, result in scans.items()}
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
