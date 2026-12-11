#!/usr/bin/env python3
"""Collect two graph release records, source publication metadata, and archive headers."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

from zoneinfo import ZoneInfo

DC = "https://api.datacite.org/dois/"
Z = "https://zenodo.org/api/records/"
FIG = "https://api.figshare.com/v2/articles/28422698/"
SOURCES = {
    "OB-01": ("GET", "https://bdj.pensoft.net/article/67671/download/xml/"),
    "OB-02": ("GET", Z + "5545403"),
    "OB-03": ("GET", Z + "5283207"),
    "OB-04": ("GET", DC + "10.5281/zenodo.5283207"),
    "OB-05": ("GET", DC + "10.5281/zenodo.3763429"),
    "OB-06": ("GET", DC + "10.5281/zenodo.5545403"),
    "OB-07": ("HEAD", Z + "5283207/files/openbiodiv_v3.nq.gz/content"),
    "KW-01": ("GET", FIG + "versions/1"),
    "KW-02": ("GET", FIG + "versions"),
    "KW-03": ("GET", DC + "10.6084/m9.figshare.28422698.v1"),
    "KW-04": ("GET", DC + "10.6084/m9.figshare.28422698"),
    "KW-05": ("GET", "https://api.crossref.org/works/10.1609/aimag.v43i1.19120"),
    "KW-06": ("HEAD", "https://ndownloader.figshare.com/files/52376813"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def paper_metadata(data):
    article = ElementTree.fromstring(data)
    paper = next(node for node in article.findall(".//article-id") if node.get("pub-id-type") == "doi")
    web_location = next(node for node in article.findall(".//sec") if node.findtext("title") == "Web location (URIs)")
    download = next(" ".join("".join(par.itertext()).split()) for par in web_location.findall("p")
                    if "Download page:" in "".join(par.itertext()))
    return {"article_doi": paper.text, "publisher_named_download": download}


def fields(ident, content):
    if ident == "OB-01":
        return paper_metadata(content)
    data = json.loads(content)
    if ident in {"OB-02", "OB-03"}:
        meta = data["metadata"]
        archive = {
            "doi": data["doi"], "concept_doi": data.get("conceptdoi"), "version": meta.get("version"),
            "license": meta["license"]["id"], "resource_type": meta["resource_type"]["title"],
            "publication_date": meta["publication_date"],
            "files": [{key: row[key] for key in ("key", "size", "checksum", "links")} for row in data["files"]],
        }
        if ident == "OB-03":
            archive["graph_dump_date_stated"] = "graph on 2021-08-23" in meta["description"]
        return archive
    if ident in {"OB-04", "OB-05", "KW-03", "KW-04"}:
        attributes = data["data"]["attributes"]
        return {key: attributes[key] for key in ("doi", "version", "rightsList", "relatedIdentifiers", "types")}
    if ident == "KW-01":
        return {
            **{key: data[key] for key in ("doi", "title", "version", "license", "references", "is_public",
                                         "published_date")},
            "published_files": [{key: row[key] for key in ("id", "name", "size", "computed_md5", "download_url")}
                                for row in data["files"]],
        }
    if ident == "KW-02":
        return {"catalogue_versions": [row["version"] for row in data]}
    if ident == "KW-05":
        article = data["message"]
        return {key: article[key] for key in ("DOI", "title", "type", "relation")}
    return {}


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    opener = build_opener(NoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public graph release audit"})
    limit = 256 * 1024
    try:
        with opener.open(request, timeout=18) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row["response_headers"] = {key: response.headers[key] for key in ("Content-Length", "Content-Type")
                                           if key in response.headers}
                return ident, row
            public_metadata = response.read(limit + 1)
        if len(public_metadata) > limit:
            raise ValueError("documentation exceeds the limit")
        row.update(bytes=len(public_metadata), sha256=hashlib.sha256(public_metadata).hexdigest(),
                   **fields(ident, public_metadata))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
    except (URLError, OSError, KeyError, IndexError, TypeError, ValueError, StopIteration, ElementTree.ParseError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
