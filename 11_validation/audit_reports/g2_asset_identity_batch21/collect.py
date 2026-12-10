"""Collect official forest-index metadata and no-body Figshare object receipts."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "5c1025d6987cca7ecfe257d4dd4e000fdf4f357b"
ITEM_ID = "e2731a0273024529be24e68c9a1ba6da"
FLII_PAPER = "10.1038/s41467-020-19493-3"
FRAGMENTATION_PAPER = "10.1038/s41467-023-39221-x"
PAPER_SHARE = "https://figshare.com/s/21dbf1f50250aeb7f5a0"
MAP = "https://tiles.arcgis.com/tiles/SYpad0iYlEFm2dV1/arcgis/rest/services/Forest_Landscape_Integrity_Index/MapServer"
FILE_IDS = (40688258, 40688306, 40692662)
ENDPOINTS = {
    "FLII_PAPER": ("GET", "https://www.nature.com/articles/s41467-020-19493-3"),
    "FLII_CORRECTION": ("GET", "https://www.nature.com/articles/s41467-021-20999-7"),
    "FLII_CROSSREF": ("GET", f"https://api.crossref.org/works/{FLII_PAPER}"),
    "FLII_AUTHOR": ("GET", "https://www.forestlandscapeintegrity.com/download-data"),
    "FLII_FORM": ("GET", "https://docs.google.com/forms/d/e/1FAIpQLSd4wCjtMBTXGHbStrlyO2Fy5sMlCSFiJbgGem8bWgxm3P8YvA/viewform?usp=sf_link"),
    "MAP_ITEM": ("GET", f"https://www.arcgis.com/sharing/rest/content/items/{ITEM_ID}?f=json"),
    "MAP_SERVICE": ("GET", MAP + "?f=json"),
    "MAP_LAYER": ("GET", MAP + "/0?f=json"),
    "GFW_PATH": ("GET", "https://data-api.globalforestwatch.org/dataset/forest_landscape_integrity_index"),
    "FIG_VERSION": ("GET", "https://api.figshare.com/v2/articles/22951232/versions/1"),
    "FIG_DATACITE": ("GET", "https://api.datacite.org/dois/10.6084/m9.figshare.22951232.v1"),
    "FIG_PUBLIC": ("GET", "https://figshare.com/articles/dataset/Global_forest_fragmentation_change_from_2000_to_2020/22951232/1"),
    "FIG_PAPER": ("GET", "https://www.nature.com/articles/s41467-023-39221-x"),
    "FIG_PAPER_CROSSREF": ("GET", f"https://api.crossref.org/works/{FRAGMENTATION_PAPER}"),
    "FIG_PAPER_SHARE": ("GET", PAPER_SHARE),
}
for file_id in FILE_IDS:
    ENDPOINTS[f"FIG_OBJECT_{file_id}"] = ("HEAD", f"https://ndownloader.figshare.com/files/{file_id}")


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        original = urlsplit(request.full_url)
        target = urlsplit(new_url)
        same_publisher = (target.hostname == original.hostname or
                          {target.hostname, original.hostname} == {"www.nature.com", "idp.nature.com"})
        if request.get_method() == "HEAD" or not same_publisher or target.scheme != "https":
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def allowed_headers(headers):
    return {key: headers[key] for key in ("Content-Type", "Content-Length", "Content-Disposition", "ETag")
            if key in headers}


def public_metadata(body, key):
    if key in {"MAP_ITEM", "MAP_SERVICE", "MAP_LAYER", "FIG_VERSION", "FIG_DATACITE",
               "FLII_CROSSREF", "FIG_PAPER_CROSSREF"}:
        data = json.loads(body)
        if key == "MAP_ITEM":
            fields = ("id", "title", "type", "url", "access", "licenseInfo", "accessInformation", "created", "modified")
            publisher_link = f"https://www.nature.com/articles/{FLII_PAPER.split('/', 1)[1]}"
            return {field: data[field] for field in fields} | {"cites_publisher_article": publisher_link in data["description"]}
        if key == "MAP_SERVICE":
            fields = ("serviceItemId", "type", "capabilities", "access", "copyrightText", "exportTilesAllowed",
                      "singleFusedMapCache", "spatialReference", "minLOD", "maxLOD")
            return {field: data[field] for field in fields}
        if key == "MAP_LAYER":
            return {field: data[field] for field in ("id", "name", "type", "defaultVisibility")}
        if key == "FIG_VERSION":
            fields = ("id", "doi", "title", "version", "published_date", "license", "references", "description")
            return {field: data[field] for field in fields} | {
                "authors": [author["full_name"] for author in data["authors"]], "files": data["files"],
            }
        if key == "FIG_DATACITE":
            fields = ("doi", "titles", "dates", "types", "rightsList", "relatedIdentifiers")
            return {field: data["data"]["attributes"][field] for field in fields}
        message = data["message"]
        fields = ("DOI", "title", "type", "published", "relation")
        return {field: message.get(field) for field in fields} | {
            "authors": [f"{author['given']} {author['family']}" for author in message["author"]],
        }
    text = body.decode("utf-8")
    stripped = " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())
    terms = {
        "FLII_PAPER": ("all data supporting the findings of this study are available at", "www.forestlandscapeintegrity.com"),
        "FLII_CORRECTION": ("The original version of this Article contained an error in Table 2", "Protected area category II"),
        "FLII_AUTHOR": ("Please click here to access the data download",),
        "FLII_FORM": ("Please fill to reveal global dataset download link",),
        "FIG_PAPER": (PAPER_SHARE, "code used to calculate the landscape pattern index", "Data availability", "Code availability"),
    }
    observed = {"literal_terms": [term for term in terms.get(key, ()) if term.lower() in stripped.lower() or term in text]}
    if key == "FIG_PAPER":
        observed["contains_exact_figshare_version_doi"] = "10.6084/m9.figshare.22951232.v1" in text.lower()
    if key == "FLII_AUTHOR":
        observed["links_to_form"] = "1FAIpQLSd4wCjtMBTXGHbStrlyO2Fy5sMlCSFiJbgGem8bWgxm3P8YvA" in text
    return observed


def collect(spec):
    key, (method, url) = spec
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    headers = {"User-Agent": "LifeScience-AI4S provenance audit", "Cache-Control": "no-cache"}
    opener = build_opener(SafeRedirect())
    try:
        with opener.open(Request(url, headers=headers, method=method), timeout=15) as response:
            receipt["status"] = response.status
            receipt["headers"] = allowed_headers(response.headers)
            if method == "GET":
                body = response.read(1200001)
                if len(body) > 1200000:
                    raise ValueError(f"Oversize metadata response: {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = public_metadata(body, key)
    except HTTPError as error:
        receipt["status"] = error.code
        redirect = error.headers.get("Location", "")
        target = urlsplit(redirect)
        if (300 <= error.code < 400 and method == "HEAD" and target.scheme == "https"
                and target.hostname and target.hostname.endswith(".r2.cloudflarestorage.com")):
            receipt["redirect_host"] = target.hostname
            try:
                with opener.open(Request(redirect, headers=headers, method="HEAD"), timeout=15) as response:
                    receipt["followup_head_status"] = response.status
                    receipt["followup_headers"] = allowed_headers(response.headers)
            except HTTPError as followup_error:
                receipt["followup_head_status"] = followup_error.code
                followup_error.close()
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        receipts = list(pool.map(collect, ENDPOINTS.items()))
    print(json.dumps({"baseline": BASELINE, "payload_requests": 0, "form_submissions": 0, "sources": receipts},
                     ensure_ascii=False, indent=2))
