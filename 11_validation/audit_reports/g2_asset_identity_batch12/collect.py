#!/usr/bin/env python3
"""Collect bounded publisher metadata and header-only probes for FAOSTAT and EltonTraits."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

FIGSHARE = "https://api.figshare.com/v2/"
DATACITE = "https://api.datacite.org/dois/"
FAO = "https://bulks-faostat.fao.org/production/"
SOURCES = {
    "FO-01": ("GET", "https://www.fao.org/forestry/statistics/data/en"),
    "FO-02": ("GET", FAO + "datasets_E.json"),
    "FO-03": ("GET", "https://www.fao.org/contact-us/terms/db-terms-of-use/en/"),
    "FO-04": ("HEAD", FAO + "Forestry_E_All_Data_(Normalized).zip"),
    "EL-01": ("GET", FIGSHARE + "collections/3306933/versions/1"),
    "EL-02": ("GET", FIGSHARE + "collections/3306933/versions/1/articles"),
    "EL-03": ("GET", FIGSHARE + "collections/3306933/articles"),
    "EL-04": ("GET", FIGSHARE + "articles/3559887/versions/1"),
    "EL-05": ("GET", DATACITE + "10.6084/m9.figshare.c.3306933.v1"),
    "EL-06": ("GET", DATACITE + "10.6084/m9.figshare.3559887.v1"),
    "EL-07": ("HEAD", "https://ndownloader.figshare.com/files/5631081"),
    "EL-08": ("HEAD", "https://ndownloader.figshare.com/files/5631084"),
}
ANCHORS = {
    "FO-01": {
        "separate_domain": "https://www.fao.org/faostat/en/#data/FO",
        "2024_summary": "Global production and trade in forest products in 2024",
        "roundwood": "Roundwood",
    },
    "FO-03": {
        "conditional_default_cc_by": "Unless specified otherwise in their metadata or webpage",
        "supplemental_terms": "as complemented by the Terms of Use outlined below",
        "rights": "(CC BY 4.0)",
        "third_party_exceptions": "Third party exceptions",
        "attribution": "must give appropriate attribution and credit to FAO",
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def extract(ident, body):
    if ident in ANCHORS:
        text = " ".join(body.decode("utf-8", errors="replace").split())
        return {"locators_found": {key: phrase in text for key, phrase in ANCHORS[ident].items()}}
    document = json.loads(body)
    if ident == "FO-02":
        domains = [row for row in document["Datasets"]["Dataset"] if row["DatasetCode"] == "FO"]
        return {"matching_domain_count": len(domains), "forest_domain": domains[0]}
    if ident == "EL-01":
        return {key: document[key] for key in ("id", "doi", "version", "articles_count", "references", "title")}
    if ident == "EL-03":
        return {"article_list": [{key: row[key] for key in ("id", "doi", "title")} for row in document]}
    if ident == "EL-04":
        return {
            **{key: document[key] for key in ("id", "doi", "version", "is_public", "is_embargoed", "license", "references")},
            "files": [
                {key: row[key] for key in ("id", "name", "size", "download_url", "computed_md5")}
                for row in document["files"]
            ],
            "source_scope": {
                "birds_and_mammals": "9993 and 5400 extant bird and mammal species" in document["description"],
                "taxonomy_interpolation": "interpolated values based on taxonomy" in document["description"],
                "no_intraspecific_information": "lack of intraspecific information" in document["description"],
            },
        }
    if ident in {"EL-05", "EL-06"}:
        fields = document["data"]["attributes"]
        return {key: fields[key] for key in ("doi", "types", "version", "rightsList", "relatedIdentifiers")}
    return {}


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public evidence auditor"})
    opener = build_opener(NoRedirect())
    limit = 512 * 1024
    try:
        with opener.open(request, timeout=16) as response:
            row.update(status=response.status, actual_url=response.url)
            if method == "HEAD":
                row["headers"] = {key: response.headers.get(key)
                                  for key in ("Content-Length", "Last-Modified", "ETag")}
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("document exceeds read limit")
        row.update(sha256=hashlib.sha256(body).hexdigest(), bytes=len(body), **extract(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
    except (URLError, OSError, KeyError, IndexError, TypeError, ValueError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(capture, ident, *query) for ident, query in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
