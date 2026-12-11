"""Collect fixed Zenodo catalogue evidence and file headers without file bodies."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "a7c91780fdef17815ab50d9ad371e945faea3957"
ARCHIVE = "https://zenodo.org/api/records/"
DATACITE = "https://api.datacite.org/dois/10.5281/zenodo."
PAPER = "https://www.nature.com/articles/s41467-023-37069-9"
STORED_PAPER_SHA = "1b6c5340422a484029dfa7db03ce78e28b83140410555e62313c94471796a922"
SELECTED = ("README.md", "original_dp_space_1.mat", "original_hh_space_1.mat")
SOURCES = {
    "PUBLISHER_ENTRY": ("HEAD", PAPER),
    "CROSSREF_ARTICLE": ("GET", "https://api.crossref.org/works/10.1038/s41467-023-37069-9"),
    "VECTOR_V0": ("GET", ARCHIVE + "7646486"),
    "VECTOR_V1": ("GET", ARCHIVE + "8152491"),
    "VECTOR_HISTORY": ("GET", ARCHIVE + "7646486/versions"),
    "TRAJECTORY_RECORD": ("GET", ARCHIVE + "6963217"),
    "DOI_VECTOR_V0": ("GET", DATACITE + "7646486"),
    "DOI_VECTOR_V1": ("GET", DATACITE + "8152491"),
    "DOI_VECTOR_CONCEPT": ("GET", DATACITE + "7646485"),
    "DOI_TRAJECTORY_RECORD": ("GET", DATACITE + "6963217"),
    "DOI_TRAJECTORY_CONCEPT": ("GET", DATACITE + "6828539"),
}
for suffix, version in (("V0", 7646486), ("V1", 8152491)):
    root = ARCHIVE + str(version) + "/files/"
    SOURCES["README_" + suffix] = ("HEAD", root + SELECTED[0] + "/content")
    SOURCES["VECTOR_HEADER_" + suffix] = ("HEAD", root + SELECTED[1] + "/content")

HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
LIMIT = 800_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class AvailabilityLinks(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.section = None
        self.depth = 0
        self.links = {"data-availability-content": [], "code-availability-content": []}
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "div":
            if self.section:
                self.depth += 1
            elif attributes.get("id") in self.links:
                self.section = attributes["id"]
                self.depth = 1
        elif tag == "a" and self.section:
            link = attributes.get("href", "")
            if link.startswith("https://doi.org/10.5281/zenodo."):
                self.links[self.section].append(link)

    def handle_endtag(self, tag):
        if tag == "div" and self.section:
            self.depth -= 1
            if not self.depth:
                self.section = None


def cached_publisher_evidence(path):
    body = path.read_bytes()
    observed = sha256(body).hexdigest()
    if observed != STORED_PAPER_SHA:
        raise ValueError("Publisher cache does not match the recorded Phase 05 receipt")
    return {
        "source": PAPER, "prior_source_id": "WATER-BURST-NATURE-ARTICLE", "metadata_sha256": observed,
        "bytes": len(body), "scoped_links": AvailabilityLinks(body).links,
    }


def choose(mapping, fields):
    return {field: mapping.get(field) for field in fields}


def archive_metadata(data):
    metadata = data["metadata"]
    selected_objects = [
        {"name": item["key"], "bytes": item["size"], "archive_md5": item["checksum"], "url": item["links"]["self"]}
        for item in data["files"] if item["key"] in SELECTED
    ]
    return {
        **choose(data, ("id", "doi", "conceptdoi", "created", "revision")),
        "issued_in_metadata": metadata["publication_date"],
        "version_label": metadata.get("version"),
        "access": metadata["access_right"],
        "license": metadata["license"]["id"],
        "version_relation": metadata["relations"]["version"][0],
        "manifest_count": len(data["files"]),
        "selected_nonprogram_objects": sorted(selected_objects, key=lambda item: item["name"]),
    }


def public_fields(key, data):
    if key.startswith("DOI_"):
        return choose(data["data"]["attributes"], ("doi", "dates", "version", "rightsList", "relatedIdentifiers", "url"))
    if key == "CROSSREF_ARTICLE":
        return choose(data["message"], ("DOI", "title", "published", "type", "relation"))
    if key == "VECTOR_HISTORY":
        return {
            "count": data["hits"]["total"],
            "record_order": [choose(row, ("id", "doi", "created"))
                             for row in data["hits"]["hits"]],
        }
    return archive_metadata(data)


def fetch(item):
    key, (method, url) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != "application/json":
                raise ValueError(f"Unexpected response for {key}")
            body = response.read(LIMIT + 1)
            if len(body) > LIMIT:
                raise ValueError(f"Metadata response exceeds bound for {key}")
            row["metadata_sha256"] = sha256(body).hexdigest()
            row["metadata_bytes"] = len(body)
            data = json.loads(body)
            row["observed"] = public_fields(key, data)
            if key in ("VECTOR_V0", "VECTOR_V1"):
                return row, {item["key"]: (item["size"], item["checksum"]) for item in data["files"]}
    return row, None


def manifest_difference(earlier, later):
    matched = set(earlier) & set(later)
    unchanged = sum(earlier[name] == later[name] for name in matched)
    return {
        "shared_name_size_and_archive_md5_match": unchanged,
        "shared_name_but_size_or_archive_md5_changed": len(matched) - unchanged,
        "earlier_only": len(set(earlier) - set(later)),
        "later_only": len(set(later) - set(earlier)),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--publisher-cache", type=Path, required=True)
    args = cli.parse_args()
    with ThreadPoolExecutor(max_workers=7) as pool:
        pairs = list(pool.map(fetch, SOURCES.items()))
    manifests = {row["id"]: manifest for row, manifest in pairs if manifest is not None}
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "followed_redirects": False,
        "file_body_requests": 0,
        "sources": [row for row, _ in pairs],
        "publisher_existing_public_evidence": cached_publisher_evidence(args.publisher_cache),
        "manifest_difference": manifest_difference(manifests["VECTOR_V0"], manifests["VECTOR_V1"]),
    }, ensure_ascii=False, indent=2))
