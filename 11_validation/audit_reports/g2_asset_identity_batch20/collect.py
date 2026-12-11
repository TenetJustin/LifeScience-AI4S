"""Capture the fixed IPBES release metadata and no-body distribution responses."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "03da6c549369b3819bb3fb577b391750a90ea8ac"
ZENODO = "https://zenodo.org"
DATACITE = "https://api.datacite.org/dois/10.5281/zenodo."
SPM_RECORD_IDS = (13850290, 15017206, 15082544, 15646553, 15673657)
SPM_DISTRIBUTION = f"{ZENODO}/api/records/15673657/files/EN_SPM_NEXUS%20ASSESSMENT_ENGLISH_FINAL.pdf/content"
FULL_DISTRIBUTION = f"{ZENODO}/api/records/13850055/files/IPBES_NEX_FULL%20REPORT_V2.pdf/content"
SEARCH = urlencode({"q": 'title:"IPBES Nexus Assessment" AND title:"Full Report"', "size": 15})

ENDPOINTS = {
    "IPBES_PROJECT": ("GET", "https://www.ipbes.net/nexus-assessment", "project"),
    "FULL_EXACT_SEARCH": ("GET", f"{ZENODO}/api/records?{SEARCH}", "search"),
    "SPM_RECORD": ("GET", f"{ZENODO}/api/records/15673657", "record"),
    "SPM_VERSIONS": ("GET", f"{ZENODO}/api/records/15673657/versions", "versions"),
    "SPM_DOI": ("GET", DATACITE + "15673657", "doi"),
    "SPM_CONCEPT": ("GET", DATACITE + "13850289", "doi"),
    "SPM_FILE_HEAD": ("HEAD", SPM_DISTRIBUTION, "headers"),
    "FULL_RECORD": ("GET", f"{ZENODO}/api/records/13850055", "record"),
    "FULL_VERSIONS": ("GET", f"{ZENODO}/api/records/13850055/versions", "versions"),
    "FULL_DOI": ("GET", DATACITE + "13850055", "doi"),
    "FULL_PUBLIC": ("GET", f"{ZENODO}/records/13850055", "public_record"),
    "FULL_FILE_HEAD": ("HEAD", FULL_DISTRIBUTION, "headers"),
    "CC_TERMS": ("GET", "https://creativecommons.org/licenses/by/4.0/legalcode.en", "legalcode"),
}
for record_id in SPM_RECORD_IDS:
    ENDPOINTS[f"SPM_PUBLIC_{record_id}"] = ("GET", f"{ZENODO}/records/{record_id}", "public_record")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def record_fields(record):
    metadata = record["metadata"]
    return {
        "record_id": record["id"],
        "doi": record["doi"],
        "concept_doi": record["conceptdoi"],
        "title": metadata["title"],
        "repository_api_version_field": metadata.get("version"),
        "issued": metadata["publication_date"],
        "repository_access": metadata["access_right"],
        "repository_license": metadata["license"]["id"],
        "resource_type": metadata["resource_type"]["title"],
        "communities": [item["id"] for item in metadata["communities"]],
        "distribution": [
            {"file_id": item["id"], "name": item["key"], "size_bytes": item["size"],
             "repository_checksum": item["checksum"], "url": item["links"]["self"]}
            for item in record["files"]
        ],
    }


def extract(kind, body):
    if kind in {"record", "versions", "search", "doi"}:
        data = json.loads(body)
        if kind == "record":
            metadata = data["metadata"]
            return record_fields(data) | {
                "description": plain(metadata["description"]),
                "citation_note": plain(metadata.get("notes") or ""),
            }
        if kind == "versions":
            return {"releases": [record_fields(item) for item in data["hits"]["hits"]]}
        if kind == "search":
            return {"hits": [record_fields(item) for item in data["hits"]["hits"] if item["id"] == 13850055]}
        attributes = data["data"]["attributes"]
        return {
            "doi": attributes["doi"], "issued_dates": attributes["dates"],
            "publication_year": attributes["publicationYear"], "publisher": attributes["publisher"],
            "type": attributes["types"]["resourceTypeGeneral"], "rights": attributes["rightsList"],
            "related_identifiers": attributes["relatedIdentifiers"],
        }
    body_text = plain(body.decode("utf-8"))
    if kind == "public_record":
        match = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (v\d+)", body_text)
        return {"publication_label": match[0], "version_label": match[2]}
    if kind == "legalcode":
        return {"literal_terms": [term for term in (
            "reproduce and Share the Licensed Material", "produce, reproduce, and Share Adapted Material",
            "retain the following if it is supplied by the Licensor", "indicate if You modified the Licensed Material",
            "include the text of, or the URI or hyperlink to, this Public License",
        ) if term in body_text]}
    return {"title": body_text[:200]}


def collect(spec):
    name, (method, url, kind) = spec
    receipt = {"id": name, "method": method, "url": url,
               "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            receipt["http_status"] = response.status
            receipt["headers"] = {name: response.headers[name] for name in
                                  ("Content-Length", "Content-Type", "Link") if name in response.headers}
            if method == "GET":
                body = response.read(600001)
                if len(body) > 600000:
                    raise ValueError(f"Oversize metadata response at {url}")
                receipt["metadata_response_bytes"] = len(body)
                receipt["metadata_sha256"] = sha256(body).hexdigest()
                receipt["observed"] = extract(kind, body)
    except HTTPError as error:
        receipt["http_status"] = error.code
        receipt["error"] = str(error)
        if "Location" in error.headers:
            receipt["location"] = error.headers["Location"]
        error.close()
    return receipt


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as executor:
        receipts = list(executor.map(collect, ENDPOINTS.items()))
    print(json.dumps({"baseline": BASELINE, "distribution_payload_requests": 0, "sources": receipts},
                     ensure_ascii=False, indent=2))
