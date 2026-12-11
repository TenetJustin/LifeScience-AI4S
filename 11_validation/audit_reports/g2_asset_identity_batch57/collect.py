"""Collect only paper, DOI and release metadata for the P03-24 identity recheck."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 240000
PAPER = "10.1371/journal.pone.0235145"
RECORD = "10.5281/zenodo.3890034"
CONCEPT = "10.5281/zenodo.3890033"
TITLE = "A publicly available virtual cohort of four-chamber heart meshes for cardiac electro-mechanics simulations"
CATALOGUE_TITLE = 'titles.title:"A publicly available virtual cohort of four-chamber heart meshes" AND types.resourceTypeGeneral:Dataset'
KCL = "https://kclpure.kcl.ac.uk/portal/en/publications/a-publicly-available-virtual-cohort-of-four-chamber-heart-meshes-f/"
HEART = "https://api.github.com/repos/msucompbiolab/heArt"
SOURCES = {
    "C57-PLOS": ("GET", "https://api.plos.org/search?" + urlencode({
        "q": f'id:"{PAPER}"', "fl": "id,title,publication_date,article_type,license", "rows": 1, "wt": "json",
    })),
    "C57-CROSSREF": ("GET", "https://api.crossref.org/works/" + PAPER),
    "C57-EXACT-PREPRINT": ("GET", "https://api.crossref.org/works?" + urlencode({
        "query.title": TITLE, "filter": "type:posted-content", "rows": 5, "select": "DOI,title,type,relation",
    })),
    "C57-PUBMED": ("GET", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urlencode({
        "db": "pubmed", "term": PAPER + "[AID]", "retmode": "json", "retmax": 3,
    })),
    "C57-DATA-DOI": ("GET", "https://api.datacite.org/dois/" + RECORD),
    "C57-CONCEPT-DOI": ("GET", "https://api.datacite.org/dois/" + CONCEPT),
    "C57-DATA-TITLE": ("GET", "https://api.datacite.org/dois?" + urlencode({"query": CATALOGUE_TITLE, "page[size]": 6})),
    "C57-ZENODO-ITEM": ("GET", "https://zenodo.org/api/records/3890034"),
    "C57-ZENODO-VERSIONS": ("GET", "https://zenodo.org/api/records/3890034/versions"),
    "C57-HEART-PROJECT": ("GET", HEART),
    "C57-HEART-RELEASES": ("GET", HEART + "/releases?per_page=5"),
    "C57-KCL-HEAD": ("HEAD", KCL),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pick(row, fields):
    return {field: row.get(field) for field in fields}


def zenodo_version(record):
    metadata = record["metadata"]
    return {
        **pick(record, ("id", "doi", "conceptdoi", "revision")),
        **pick(metadata, ("version", "publication_date", "resource_type", "license")),
        "attachment_count": len(record.get("files", [])) if "files" in record else None,
    }


def project(key, body):
    data = json.loads(body)
    if key == "C57-PLOS":
        return pick(data["response"], ("numFound", "docs"))
    if key == "C57-CROSSREF":
        info = data["message"]
        related = info.get("relation", {})
        doi_group = Counter()
        for part in related.get("has-part", []):
            identifier = part["id"].removeprefix("https://doi.org/")
            match = re.fullmatch(re.escape(PAPER) + r"\.([gst])\d+", identifier)
            doi_group[match.group(1) if match else "unrecognized"] += 1
        return {
            **pick(info, ("DOI", "title", "type", "published", "license", "update-to", "updated-by")),
            "article_internal_doi_prefix_counts": dict(sorted(doi_group.items())),
            "registry_relation_labels": sorted(related),
            "data_record_link_in_registrar_relation": RECORD in json.dumps(related),
        }
    if key == "C57-EXACT-PREPRINT":
        result = data["message"]["items"]
        return {
            "returned_count": len(result),
            "exact_title_matches": [pick(row, ("DOI", "title", "type")) for row in result
                                    if any(title.casefold() == TITLE.casefold() for title in row.get("title", []))],
        }
    if key == "C57-PUBMED":
        return pick(data["esearchresult"], ("count", "idlist"))
    if key in {"C57-DATA-DOI", "C57-CONCEPT-DOI"}:
        return pick(data["data"]["attributes"], (
            "doi", "titles", "version", "publicationYear", "rightsList", "relatedIdentifiers", "types", "dates",
        ))
    if key == "C57-DATA-TITLE":
        return {
            "hits": data["meta"]["total"],
            "records": [pick(row["attributes"], ("doi", "version", "types")) for row in data["data"]],
        }
    if key == "C57-ZENODO-ITEM":
        return zenodo_version(data)
    if key == "C57-ZENODO-VERSIONS":
        return {"versions": [zenodo_version(row) for row in data["hits"]["hits"]]}
    if key == "C57-HEART-PROJECT":
        return {"repository": data["full_name"], "licence": data["license"]["spdx_id"], "archived": data["archived"]}
    return {"returned_release_count": len(data), "tags": [row.get("tag_name") for row in data]}


def fetch(key):
    method, url = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    request = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit", "Accept": "text/html" if method == "HEAD" else "application/json",
    })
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
                    except (KeyError, TypeError, ValueError) as error:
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
