"""Collect fixed public metadata for the Salish kelp and NOAA OISST cases."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "528cf064b0522b27aa2b0218fec2d728a93b795c"
ZENODO = "https://zenodo.org"
DATACITE = "https://api.datacite.org/dois/"
CROSSREF = "https://api.crossref.org/works/"
NCEI = "https://www.ncei.noaa.gov"
SST_DIRECTORY = NCEI + "/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202101/"
SST_FILE_NAME = "oisst-avhrr-v02r01.20210101.nc"
KE = f"{ZENODO}/api/records/14537845"
SOURCES = {
    "SAL_ARCHIVE": ("GET", KE, "archive"),
    "SAL_NATIVE": ("GET", f"{ZENODO}/records/14537845", "native"),
    "SAL_HISTORY": ("GET", KE + "/versions", "history"),
    "SAL_DATACITE": ("GET", DATACITE + "10.5281/zenodo.14537845", "doi"),
    "SAL_CONCEPT": ("GET", DATACITE + "10.5281/zenodo.14537844", "doi"),
    "SAL_AUTHOR_ARTICLE": ("GET", "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0336574", "sal_article"),
    "SAL_ARTICLE_DOI": ("GET", CROSSREF + "10.1371/journal.pone.0336574", "article_doi"),
    "SAL_OLD_CODE_LINK": ("GET", "https://api.github.com/repos/daniclaar/Claar_etal_2025_EstuariesCoasts", "repo"),
    "SAL_PLOS_CODE_LINK": ("GET", "https://api.github.com/repos/daniclaar/Claar_etal_2025_PLOS_One", "repo"),
    "SAL_KELP_HEAD": ("HEAD", KE + "/files/kelp_data.zip/content", "headers"),
    "SAL_TEMP_HEAD": ("HEAD", KE + "/files/temperature_data.zip/content", "headers"),
    "SST_PRODUCT": ("GET", NCEI + "/products/optimum-interpolation-sst", "sst_product"),
    "SST_OWNER_RECORD": ("GET", NCEI + "/metadata/geoportal/rest/metadata/item/gov.noaa.ncdc:C01606/html", "sst_owner"),
    "SST_DATA_DOI": ("GET", DATACITE + "10.25921/RE9P-PT57", "doi"),
    "SST_ARTICLE_DOI": ("GET", CROSSREF + "10.1175/JCLI-D-20-0166.1", "article_doi"),
    "SST_JAN_INDEX": ("GET", SST_DIRECTORY, "sst_index"),
    "SST_DAY_HEAD": ("HEAD", SST_DIRECTORY + SST_FILE_NAME, "headers"),
}


class LocalRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        origin, target = urlsplit(request.full_url), urlsplit(new_url)
        if request.get_method() == "HEAD" or target.scheme != "https" or target.hostname != origin.hostname:
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def plain(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def archive_fields(raw):
    metadata = raw["metadata"]
    return {"doi": raw["doi"], "concept": raw["conceptdoi"], "title": metadata["title"],
            "issued": metadata["publication_date"], "structure_version": metadata.get("version"),
            "license": metadata["license"]["id"], "access": metadata["access_right"],
            "files": [{"name": item["key"], "bytes": item["size"], "repository_md5": item["checksum"],
                       "url": item["links"]["self"]} for item in raw["files"]]}


def extract(kind, body):
    if kind == "archive":
        doc = json.loads(body)
        desc = plain(doc["metadata"]["description"])
        terms = ("kelp_data.zip which contains floating kelp canopy and bed area data",
                 "temperature_data.zip which contains temperature and temperature metric data",
                 "1989 to 2021 (except 1993)", "2011-2021 for the DNR Aquatic Reserves",
                 "Data extracted from NOAA CoralTemp v3.1", "Claar_etal_2025_EstuariesCoasts")
        return archive_fields(doc) | {"author_anchors": [term for term in terms if term in desc]}
    if kind == "history":
        return {"releases": [archive_fields(item) for item in json.loads(body)["hits"]["hits"]]}
    if kind == "doi":
        attrs = json.loads(body)["data"]["attributes"]
        return {field: attrs[field] for field in ("doi", "titles", "version", "url", "rightsList", "relatedIdentifiers", "dates", "types")}
    if kind == "article_doi":
        attrs = json.loads(body)["message"]
        return {field: attrs.get(field) for field in ("DOI", "title", "published", "published-online", "type")}
    if kind == "repo":
        attrs = json.loads(body)
        return {field: attrs[field] for field in ("id", "full_name", "html_url", "license", "archived", "default_branch")}
    html = body.decode("utf-8")
    text = plain(html)
    if kind == "native":
        match = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (v\d+)", text)
        return {"label": match[0], "version_label": match[2]}
    terms = {
        "sal_article": ("Data and metadata are available on Zenodo", "10.5281/zenodo.14537845",
                        "Claar_etal_2025_PLOS_One", "CoralTemp", "associations were weak"),
        "sst_product": ("OISST v2.1 replaced v2 on April 1, 2020", "V2 stopped production on April 26, 2020",
                        "Advanced Very High Resolution Radiometer (AVHRR)-Only data in netCDF format",
                        "JCLI-D-20-0166.1"),
        "sst_owner": ("A spatially complete SST map was produced by interpolating to fill in spatial gaps",
                      "[indicate subset used]", "Distribution liability: NOAA and NCEI make no warranty",
                      "The data before January 1, 2016 remain the same as Version 2.0", "Preliminary product files are produced daily"),
        "sst_index": (SST_FILE_NAME,),
    }
    return {"anchors": [term for term in terms[kind] if term.lower() in text.lower() or term in html]}


def collect(item):
    key, (method, url, kind) = item
    out = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(LocalRedirect()).open(request, timeout=18) as response:
            out["status"] = response.status
            out["headers"] = {field: response.headers[field] for field in ("Content-Type", "Content-Length", "ETag", "Last-Modified")
                              if field in response.headers}
            if response.url != url:
                out["resolved_url"] = response.url
            if method == "GET":
                body = response.read(1200001)
                if len(body) > 1200000:
                    raise ValueError(f"Oversize public metadata: {key}")
                out["metadata_bytes"] = len(body)
                out["metadata_sha256"] = sha256(body).hexdigest()
                out["observed"] = extract(kind, body)
    except HTTPError as error:
        out["status"] = error.code
        error.close()
    return out


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        receipts = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "sources": receipts},
                     ensure_ascii=False, indent=2))
