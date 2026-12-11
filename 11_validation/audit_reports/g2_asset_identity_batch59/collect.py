"""Capture WorldCover citation, distribution and release-announcement metadata."""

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


LIMIT = 175000
DOI = "10.5281/zenodo.7254221"
PVR = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf"
ATTRIBUTION = "© ESA WorldCover project [year] / Contains modified Copernicus Sentinel data ([year]) processed by ESA WorldCover consortium"
DATA_CITE = "To cite these maps as data source in your publication"
QUERY = 'titles.title:("WorldCover" AND "validation") AND types.resourceTypeGeneral:Dataset'
SOURCES = {
    "W59-ESA-CITATION": ("GET", "https://esa-worldcover.org/en/data-access"),
    "W59-ESA-ABOUT": ("GET", "https://esa-worldcover.org/en/about/about"),
    "W59-DISTRIBUTOR": ("GET", "https://registry.opendata.aws/esa-worldcover-vito/"),
    "W59-VITO-CANONICAL": ("GET", "https://remotesensing.vito.be/news/worldcover-taking-it-next-level"),
    "W59-VITO-NOTICE-LINK": ("GET", "https://blog.vito.be/remotesensing/worldcover2021"),
    "W59-VITO-NOTICE-INTERIM": ("GET", "https://remotesensing.vito.be/remotesensing/worldcover2021"),
    "W59-REFERENCE-LOOKUP": ("GET", "https://api.datacite.org/dois?" + urlencode({"query": QUERY, "page[size]": 6})),
    "W59-WUR-INDEX": ("GET", "https://research.wur.nl/en/publications/?search=WorldCover"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def project(key, body):
    if key == "W59-REFERENCE-LOOKUP":
        data = json.loads(body)
        return {"query": QUERY, "total": data["meta"]["total"], "returned_count": len(data["data"])}
    markup = body.decode("utf-8", "replace")
    text = text_of(markup)
    if key == "W59-ESA-CITATION":
        return {
            "map_attribution_template": ATTRIBUTION if ATTRIBUTION in text else None,
            "map_citation_scope": DATA_CITE if DATA_CITE in text else None,
            "v200_doi_in_map_citation": f"ESA WorldCover 10 m 2021 v200. https://doi.org/{DOI}" in text,
            "pvr_is_validation_link": PVR in markup and "Product Validation Report V2.0" in text,
            "names_independent_validation_roles": "independently validated by Wageningen University (statistical accuracy) and IIASA (spatial accuracy)" in text,
        }
    if key == "W59-ESA-ABOUT":
        return {
            "names_esa_as_project_initiator": "the European Space Agency (ESA) initiated the WorldCover project" in text,
            "names_consortium_for_2021_product": "requested the WorldCover consortium to also produce a new 2021 version" in text,
            "states_map_release_date": "2022-10-28" if "released on 28 October 2022" in text else None,
        }
    if key == "W59-DISTRIBUTOR":
        pattern = r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>'
        sources = [json.loads(match.group(1)) for match in re.finditer(pattern, markup, re.S)]
        return {
            "dataset_descriptions": [
                {
                    "type": row["@type"], "name": row["name"], "license": row["license"],
                    "source_organization_display": text_of(row["sourceOrganization"]),
                }
                for row in sources if isinstance(row, dict) and row.get("@type") == "Dataset"
            ],
            "links_worldcover_v200_doi": ("https://doi.org/" + DOI) in markup,
            "links_canonical_notice": SOURCES["W59-VITO-NOTICE-LINK"][1] in markup,
            "links_pvr_download": PVR in markup,
        }
    if key == "W59-VITO-CANONICAL":
        return {
            "notice_display_date": "2022-10-25" if "25 October 2022" in text else None,
            "names_wageningen_as_independent_validator": "the independent validation was carried out by Wageningen University" in text,
            "mentions_product_validation_report": "see also the product validation report" in text.casefold(),
            "links_project_data_access": SOURCES["W59-ESA-CITATION"][1] in markup,
        }
    return {"names_exact_pvr_title": "WorldCover Product Validation Report V2.0" in text}


def fetch(key):
    method, url = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    req = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit",
        "Accept": "application/json" if key == "W59-REFERENCE-LOOKUP" else "text/html",
    })
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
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
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
