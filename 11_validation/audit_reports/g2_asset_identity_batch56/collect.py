"""Project narrowly scoped licence statements from official INBO metadata."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree
from zoneinfo import ZoneInfo


LIMIT = 140000
DOI = "10.15468/wwrgcd"
UUID = "81b909c7-5612-4148-8e70-99fea2cdb572"
EML = "https://ipt.inbo.be/eml.do?r=bms-occurrences"
CC_NC = "http://creativecommons.org/licenses/by-nc/4.0/legalcode"
CC0_SENTENCE = "We have released this dataset to the public domain under a Creative Commons Zero waiver."
NORMS_HISTORIC = "https://www.inbo.be/en/norms-data-use"
NORMS_INTERMEDIATE = "https://www.vlaanderen.be/inbo/en/norms-data-use"
NORMS_PATH = "/inbo/en-gb/norms-for-data-use/"
VERSIONS = ("1.5", "1.6", "1.7")
SOURCES = {
    **{f"I56-EML-{version}": ("GET", EML + f"&v={version}", "application/xml") for version in VERSIONS},
    "I56-EML-CURRENT": ("GET", EML, "application/xml"),
    "I56-IPT-PIN": ("GET", "https://ipt.inbo.be/resource?r=bms-occurrences&v=1.7", "text/html"),
    "I56-GBIF-API": ("GET", "https://api.gbif.org/v1/dataset/" + UUID, "application/json"),
    "I56-DATACITE": ("GET", "https://api.datacite.org/dois/" + DOI, "application/json"),
    "I56-GBIF-PAGE": ("HEAD", "https://www.gbif.org/dataset/" + UUID, "text/html"),
    "I56-NORMS-OLD": ("HEAD", NORMS_HISTORIC, "text/html"),
    "I56-NORMS-INTERIM": ("HEAD", NORMS_INTERMEDIATE, "text/html"),
    "I56-NORMS": ("GET", "https://www.vlaanderen.be" + NORMS_PATH, "text/html"),
    "I56-CC-NC": ("GET", "https://creativecommons.org/licenses/by-nc/4.0/legalcode.en", "text/html"),
    "I56-CC0": ("GET", "https://creativecommons.org/publicdomain/zero/1.0/legalcode.en", "text/html"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pick(value, fields):
    return {field: value.get(field) for field in fields}


def normalized(text):
    return " ".join(text.split())


def project(key, body):
    if key.startswith("I56-EML-"):
        root = ElementTree.fromstring(body)
        dataset = root.find(".//dataset")
        abstract = normalized(" ".join(dataset.find("abstract").itertext()))
        return {
            "package_id": root.get("packageId"),
            "publication_date": dataset.findtext("pubDate").strip(),
            "structured_rights_uris": [link.get("url") for link in dataset.findall("intellectualRights//ulink")],
            "cc0_abstract_claim": CC0_SENTENCE if CC0_SENTENCE in abstract else None,
            "norms_citation": NORMS_HISTORIC if NORMS_HISTORIC in abstract else None,
        }
    if key == "I56-GBIF-API":
        return pick(json.loads(body), ("key", "doi", "version", "pubDate", "modified", "license"))
    if key == "I56-DATACITE":
        data = json.loads(body)["data"]["attributes"]
        return pick(data, ("doi", "version", "publicationYear", "rightsList", "dates", "url"))
    raw = body.decode("utf-8", "replace")
    text = normalized(unescape(re.sub(r"<[^>]+>", " ", raw)))
    if key == "I56-IPT-PIN":
        return {
            "formal_license_badge": "License: CC-BY-NC 4.0" in text,
            "formal_license_uri_linked": CC_NC in raw,
            "cc0_abstract_claim": CC0_SENTENCE if CC0_SENTENCE in text else None,
            "names_version_1_7": "Version 1.7" in text,
            "links_previous_versions": [version for version in VERSIONS[:-1] if re.search(rf"[&;]v={re.escape(version)}(?:[&\"']|$)", raw)],
        }
    if key == "I56-NORMS":
        return {
            "document_title": "Norms for data use" if "Norms for data use" in text else None,
            "suggested_citation_year": 2014 if "(2014) INBO norms for data use" in text else None,
            "stated_policy_adoption_year": 2015 if re.search(r"In 2015.{0,150}adopted an open data policy", text) else None,
            "states_general_cc0_waiver": "public domain under a Creative Commons Zero (CC0) waiver" in text,
            "separate_document_attribution_terms": "This document is published under a Creative Commons Attribution license" in text,
            "names_this_dataset_identifier": DOI in text or UUID in text or "bms-occurrences" in text,
        }
    if key == "I56-CC-NC":
        return {
            "defines_noncommercial": "not primarily intended for or directed towards commercial advantage or monetary compensation" in text,
            "limits_reproduction_and_sharing_to_noncommercial": bool(re.search(r"reproduce and Share the Licensed Material.{0,145}NonCommercial purposes only", text)),
            "contains_attribution_conditions": "Section 3 – License Conditions" in text and "identification of the creator(s)" in text,
        }
    return {"cc0_legal_waiver_present": "Waiver." in text and "waives" in text and "worldwide" in text}


def fetch(key):
    method, url, expected = SOURCES[key]
    row = {
        "method": method, "url": url, "redirect_followed": False,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": expected})
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "metadata exceeded response byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, AttributeError, ValueError, ElementTree.ParseError) as error:
                        row["projection_error"] = str(error)
    except HTTPError as error:
        row.update(status=error.code, location=error.headers.get("Location"), server=error.headers.get("Server"))
        error.close()
    except (URLError, OSError) as error:
        row.update(status=None, error=str(error))
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
