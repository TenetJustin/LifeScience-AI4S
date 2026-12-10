"""Collect bounded public UKBMS metadata and explicitly HEAD-only ZIP receipts."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "8e37f8ee93440ccdec97706537a35ecc721b1c5b"
EIDC = "https://catalogue.ceh.ac.uk"
PACKAGE = "https://data-package.ceh.ac.uk"
IDS = {
    "COLLATED": "a70d8b0b-0ef5-484e-8195-42bcfd818229",
    "TRENDS": "4cf966ef-4d8e-48de-8368-3a68faf6fbbf",
}
COLLECTION = "d8844dbe-4b21-4643-b9ad-ac1ca15f964d"
SOURCES = {
    "EIDC_TERMS": ("GET", "https://eidc.ac.uk/licences/ogl-ukbms/plain", "terms"),
    "GENERAL_OGL": ("GET", "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/", "general_terms"),
    "REQUEST_TERMS": ("GET", "https://ukbms.org/request-data", "requests"),
    "COLLECTION": ("GET", f"{EIDC}/documents/{COLLECTION}?format=json", "collection"),
}
for key, dataset_id in IDS.items():
    download = f"{PACKAGE}/data/{dataset_id}"
    SOURCES[f"{key}_OWNER"] = ("GET", f"{EIDC}/documents/{dataset_id}?format=json", "owner")
    SOURCES[f"{key}_DOI"] = ("GET", f"https://api.datacite.org/dois/10.5285/{dataset_id}", "doi")
    SOURCES[f"{key}_GATE"] = ("HEAD", f"{EIDC}/download/{dataset_id}?url={download}", "headers")
    SOURCES[f"{key}_LANDING"] = ("GET", download, "landing")
    SOURCES[f"{key}_DATA_HEAD"] = ("HEAD", download + ".zip", "headers")
    SOURCES[f"{key}_SUPPORT_HEAD"] = ("HEAD", f"{PACKAGE}/sd/{dataset_id}.zip", "headers")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def text_content(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def observed(kind, body):
    if kind == "doi":
        data = json.loads(body)["data"]["attributes"]
        fields = ("doi", "titles", "version", "dates", "publicationYear", "relatedIdentifiers", "rightsList", "types")
        return {field: data[field] for field in fields}
    if kind == "owner":
        data = json.loads(body)
        fields = ("id", "title", "datasetReferenceDate", "temporalExtents", "lineage", "resourceIdentifiers", "onlineResources",
                  "distributionFormats", "licences", "relationships", "accessLimitation", "resourceMaintenance")
        anchors = ("a relative measure of butterfly abundance across sites", "for each individual butterfly species",
                   "linear trends, over varying time periods, for the Collated Indices of individual butterfly species",
                   "the last 20 years, and for the last decade")
        return {field: data[field] for field in fields} | {
            "description_anchors": [term for term in anchors if term in data["description"]],
        }
    if kind == "collection":
        data = json.loads(body)
        parent = {field: data[field] for field in ("id", "title", "resourceType")}
        members = [item for item in data["relHasPart"] if urlsplit(item["href"]).path.split("/")[-1] in IDS.values()]
        return parent | {"selected_members": [{field: item[field] for field in ("title", "href", "resourceIdentifiers")}
                                               for item in members]}
    html = body.decode("utf-8")
    text = text_content(html)
    if kind == "landing":
        links = re.findall(r'href=["\'](/data/[0-9a-f-]+\.zip)["\']', html)
        return {"zip_links": [PACKAGE + link for link in links], "download_prompt": "Your data is ready to download" in text}
    anchors = {
        "terms": ("Open Government Licence - UKBMS", "the citation, including the Digital Object Identifier",
                  "is included in full in the reference list", "attribution statement should be included with any information or images derived",
                  "Contains UK Butterfly Monitoring Scheme (UKBMS) data"),
        "requests": ("To access published data summaries, visit the Environment Information Data Centre dataset collection",
                     "To access raw data or data summaries", "Please read and complete our Data Request Form"),
        "general_terms": ("Open Government Licence",),
    }
    return {"anchors": [term for term in anchors[kind] if term.lower() in text.lower()]}


def collect(item):
    key, (method, url, kind) = item
    receipt = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    headers = {"User-Agent": "LifeScience-AI4S provenance audit"}
    if kind == "landing":
        headers["Accept"] = "text/html"
    request = Request(url, method=method, headers=headers)
    try:
        with build_opener(NoRedirect()).open(request, timeout=16) as response:
            receipt["status"] = response.status
            receipt["headers"] = {field: response.headers[field] for field in
                                  ("Content-Type", "Content-Disposition", "Content-Length", "ETag") if field in response.headers}
            if method == "GET":
                if kind == "landing" and (not response.headers.get("Content-Type", "").lower().startswith("text/html")
                                          or response.headers.get("Content-Disposition")):
                    receipt["notice"] = "Response was not the expected public HTML landing page; body unread"
                    return receipt
                body = response.read(550001)
                if len(body) > 550000:
                    raise ValueError(f"Oversize metadata response at {key}")
                receipt["metadata_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = observed(kind, body)
    except HTTPError as error:
        receipt["status"] = error.code
        redirect = urlsplit(error.headers.get("Location", ""))
        if redirect.scheme == "https" and redirect.netloc == "data-package.ceh.ac.uk" and not redirect.query:
            receipt["redirect_to"] = f"https://{redirect.netloc}{redirect.path}"
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        evidence = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "form_submissions": 0,
                     "sources": evidence}, ensure_ascii=False, indent=2))
