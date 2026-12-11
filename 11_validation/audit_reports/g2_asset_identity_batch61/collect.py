"""Collect public Zenodo release and licence metadata without archive access."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree
from zoneinfo import ZoneInfo


LIMIT = 130000
DOI = "10.5281/zenodo.13892251"
CONCEPT = "10.5281/zenodo.13892250"
ISSN = "1939-9170"
ID = 13892251
PAPER = "10.1002/ecy.70053"
KYOTO_HANDLE = "2433/292972"
KYOTO_ITEM = "bf2842fd-dd9f-42e5-8b57-dbd8c330dcc0"
ZENODO = "https://zenodo.org"
NOTICE = "This dataset can be freely used for non-commercial purposes."
SOURCES = {
    "Z61-DATACITE-RECORD": ("GET", "https://api.datacite.org/dois/" + DOI, "application/json"),
    "Z61-DATACITE-CONCEPT": ("GET", "https://api.datacite.org/dois/" + CONCEPT, "application/json"),
    "Z61-ZENODO-RECORD": ("GET", f"{ZENODO}/api/records/{ID}", "application/json"),
    "Z61-ZENODO-VERSIONS": ("GET", f"{ZENODO}/api/records/{ID}/versions", "application/json"),
    "Z61-OAI": ("GET", ZENODO + "/oai2d?" + urlencode({
        "verb": "GetRecord", "metadataPrefix": "datacite", "identifier": f"oai:zenodo.org:{ID}",
    }), "application/xml"),
    "Z61-DOI-HEAD": ("HEAD", "https://doi.org/" + DOI, "text/html"),
    "Z61-RECORD-HEAD": ("HEAD", f"{ZENODO}/records/{ID}", "text/html"),
    "Z61-CC-DEED": ("GET", "https://creativecommons.org/licenses/by-sa/4.0/deed.en", "text/html"),
    "Z61-CC-CODE": ("GET", "https://creativecommons.org/licenses/by-sa/4.0/legalcode.en", "text/html"),
    "Z61-ZENODO-TERMS": ("GET", "https://about.zenodo.org/terms/", "text/html"),
    "Z61-JOURNAL": ("GET", "https://api.crossref.org/journals/" + ISSN, "application/json"),
    "Z61-KYOTO-DOI": ("GET", "https://repository.kulib.kyoto-u.ac.jp/dspace/simple-search?" + urlencode({"query": DOI}), "text/html"),
    "Z61-KYOTO-TARGET": ("GET", "https://repository.kulib.kyoto-u.ac.jp/simple-search?" + urlencode({"query": DOI}), "text/html"),
    "Z61-KYOTO-API": ("GET", "https://repository.kulib.kyoto-u.ac.jp/server/api/discover/search/objects?" + urlencode({
        "query": DOI, "size": 3,
    }), "application/hal+json"),
    "Z61-KYOTO-ITEM": ("GET", "https://repository.kulib.kyoto-u.ac.jp/server/api/core/items/" + KYOTO_ITEM, "application/hal+json"),
    "Z61-PAPER-CROSSREF": ("GET", "https://api.crossref.org/works/" + PAPER, "application/json"),
    "Z61-PAPER-DOI": ("HEAD", "https://doi.org/" + PAPER, "text/html"),
    "Z61-PAPER-WILEY": ("HEAD", "https://esajournals.onlinelibrary.wiley.com/doi/" + PAPER, "text/html"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def pick(source, keys):
    return {key: source.get(key) for key in keys}


def license_notice(markup):
    return NOTICE if NOTICE in text_of(markup) else None


def native_record(row):
    meta = row["metadata"]
    return {
        **pick(row, ("id", "doi", "conceptdoi", "revision", "created", "updated", "status")),
        **pick(meta, ("publication_date", "version", "license", "access_right", "resource_type")),
        "versions_relation": meta.get("relations", {}).get("version"),
        "rights_notice": license_notice(meta.get("description", "")),
        "journal_title": meta.get("journal", {}).get("title"),
        "attachment_count": len(row.get("files", [])),
    }


def project_oai(body):
    root = ElementTree.fromstring(body)
    dates, rights = [], []
    record = {}
    for leaf in root.iter():
        local = leaf.tag.split("}")[-1]
        text = (leaf.text or "").strip()
        if local in {"datestamp", "publicationYear", "version"}:
            record[local] = text
        elif local == "date":
            dates.append({"type": leaf.attrib.get("dateType"), "value": text})
        elif local == "rights":
            rights.append({"uri": leaf.attrib.get("rightsURI"), "identifier": leaf.attrib.get("rightsIdentifier")})
        elif local == "description":
            note = license_notice(text)
            if note:
                record["rights_notice"] = note
    return {**record, "dates": dates, "rights": rights}


def kyoto_record(item):
    metadata = item.get("metadata", {})
    return {
        **pick(item, ("uuid", "handle", "type")),
        "selected_fields": {
            field: [row["value"] for row in metadata.get(field, [])]
            for field in (
                "dc.relation.doi", "dc.relation.url", "dc.rights.uri", "dc.type", "dc.date.issued",
                "dc.date.available", "dc.identifier.artnum", "dc.publisher",
            )
        },
    }


def project(key, body):
    if key == "Z61-OAI":
        return project_oai(body)
    if key.startswith("Z61-DATACITE-"):
        row = json.loads(body)["data"]["attributes"]
        return {
            **pick(row, ("doi", "version", "publicationYear", "registered", "dates", "rightsList", "types", "relatedIdentifiers", "url")),
            "rights_notice": next((note for desc in row["descriptions"] if (note := license_notice(desc["description"]))), None),
        }
    if key == "Z61-ZENODO-RECORD":
        return native_record(json.loads(body))
    if key == "Z61-ZENODO-VERSIONS":
        return {"records": [native_record(row) for row in json.loads(body)["hits"]["hits"]]}
    if key == "Z61-JOURNAL":
        return pick(json.loads(body)["message"], ("title", "publisher", "issn-type"))
    if key == "Z61-PAPER-CROSSREF":
        return pick(json.loads(body)["message"], (
            "DOI", "type", "publisher", "published-online", "published-print", "article-number", "license", "relation", "resource",
        ))
    if key == "Z61-KYOTO-API":
        results = json.loads(body).get("_embedded", {}).get("searchResult", {})
        items = [row.get("_embedded", {}).get("indexableObject", {}) for row in results.get("_embedded", {}).get("objects", [])]
        return {"hits": results.get("page", {}).get("totalElements"),
                "matched_exact_item": [kyoto_record(item) for item in items if item.get("handle") == KYOTO_HANDLE]}
    if key == "Z61-KYOTO-ITEM":
        return kyoto_record(json.loads(body))
    raw = body.decode("utf-8", "replace")
    text = text_of(raw)
    if key == "Z61-CC-DEED":
        return {
            "permits_sharing_and_adaptation_even_commercially": text.count("for any purpose, even commercially") >= 2,
            "requires_attribution_and_sharealike": "Attribution" in text and "ShareAlike" in text,
        }
    if key == "Z61-CC-CODE":
        return {
            "states_permission_to_reproduce_and_share": "reproduce and Share the Licensed Material, in whole or in part" in text,
            "states_attribution_and_sharealike_conditions": "identification of the creator(s)" in text and "You Share Adapted Material You produce" in text,
        }
    if key == "Z61-ZENODO-TERMS":
        return {
            "requires_respecting_applicable_licenses": "shall respect applicable license conditions" in text,
            "says_downloading_does_not_transfer_ipr": "Download and use of content from Zenodo does not transfer any intellectual property rights" in text,
        }
    return {
        "repository_title_present": "Kyoto University Research Information Repository" in text,
        "empty_dspace_application_tag": "<ds-app></ds-app>" in raw,
        "contains_exact_doi": DOI in text,
    }


def fetch(key):
    method, url, expected = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": expected})
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "metadata exceeded response byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError, ElementTree.ParseError) as error:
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
