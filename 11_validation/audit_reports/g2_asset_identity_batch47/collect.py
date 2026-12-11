"""Read LoveDA release metadata, selected README notices and upstream rights."""

import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "a2e57102682b81c0a940c65307bc0b5bb85c890a"
REPO = "https://github.com/Junjue-Wang/LoveDA"
GH = "https://api.github.com/repos/Junjue-Wang/LoveDA"
ZENODO = "https://zenodo.org/api/records/5706578"
DC = "https://api.datacite.org/dois/10.5281/zenodo."
GOOGLE = "https://about.google/brand-resource-center/products-and-services/geo-guidelines/"
COMMITS = {
    "BEFORE_ISSUED": ("2021-10-16T00:00:00Z", "eb2fa95f828ece4bbe498169beeaf684b215e120"),
    "DEPOSIT_DAY": ("2021-11-18T00:00:00Z", "122ac7126dba0c91562520bc88be0866f6d1aa38"),
    "RECENT_PIN": (None, "ef294f40c1c29f24fbc010bc794ef148742af4dd"),
}
SOURCES = {
    "ZENODO_EXACT": ("GET", ZENODO, "application/json"),
    "ZENODO_HISTORY": ("GET", ZENODO + "/versions", "application/json"),
    "DATASHEET_HEAD": ("HEAD", ZENODO + "/files/Datasheet.pdf/content", None),
    "DATACITE_EXACT": ("GET", DC + "5706578", "application/json"),
    "DATACITE_CONCEPT": ("GET", DC + "5706577", "application/json"),
    "GITHUB_REPOSITORY": ("GET", GH, "application/json"),
    "GITHUB_LICENSE_PROBE": ("GET", GH + "/license", "application/json"),
    "CONFERENCE_RECORD": ("GET", "https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/4e732ced3463d06de0ca9a15b6153677-Abstract-round2.html", "text/html"),
    "GOOGLE_CURRENT_GUIDELINES": ("GET", GOOGLE, "text/html"),
    "EXACT_DOI_HEAD": ("HEAD", "https://doi.org/10.5281/zenodo.5706578", None),
    "CONCEPT_DOI_HEAD": ("HEAD", "https://doi.org/10.5281/zenodo.5706577", None),
}
for label, (until, ref) in COMMITS.items():
    bounds = {"path": "README.md", "per_page": 1}
    if until:
        bounds["until"] = until
    SOURCES["COMMIT_" + label] = ("GET", GH + "/commits?" + urlencode(bounds), "application/json")
    SOURCES["README_" + label] = ("GET", GH + "/readme?ref=" + ref, "application/json")
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
MAX_METADATA = 850_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class TextOnly(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.feed(raw)

    def handle_data(self, data):
        self.text.append(data)


def rights_markers(text):
    return {
        "commercial_use_prohibited": "commercial use is prohibited" in text,
        "cc_by_nc_sa_4_0": "creativecommons.org/licenses/by-nc-sa/4.0" in text,
        "explicit_exact_doi": "10.5281/zenodo.5706578" in text,
        "google_guidelines_link": GOOGLE in text,
    }


def choose(mapping, fields):
    return {field: mapping.get(field) for field in fields}


def read_json(key, raw):
    data = json.loads(raw)
    if key == "ZENODO_EXACT":
        meta = data["metadata"]
        return {
            **choose(data, ("id", "doi", "conceptdoi", "created", "updated", "revision")),
            "issued": meta["publication_date"], "version": meta.get("version"),
            "structured_license": meta["license"]["id"],
            "version_entry": meta["relations"]["version"][0],
            "description_marks_commercial_prohibition": "commercial use is prohibited" in meta["description"],
            "description_marks_nc_sa": "CC BY-NC-SA 4.0" in meta["description"],
            "description_links_author_project": REPO in meta["description"],
            "outer_objects_count": len(data["files"]),
            "official_datasheet_entry": [
                {"name": file["key"], "bytes": file["size"], "url": file["links"]["self"]}
                for file in data["files"] if file["key"] == "Datasheet.pdf"
            ],
        }
    if key == "ZENODO_HISTORY":
        return {"count": data["hits"]["total"], "entries": [choose(item, ("id", "doi", "created"))
                                                            for item in data["hits"]["hits"]]}
    if key.startswith("DATACITE_"):
        return choose(data["data"]["attributes"], ("doi", "version", "dates", "updated", "rightsList", "relatedIdentifiers"))
    if key.startswith("COMMIT_"):
        return {"pinned_readme_commits": [{"sha": row["sha"], "committer_utc": row["commit"]["committer"]["date"]}
                                          for row in data]}
    if key.startswith("README_"):
        document = base64.b64decode(data["content"]).decode("utf-8")
        return {**choose(data, ("sha", "path", "html_url")), "selected_notice_anchors": rights_markers(document)}
    return choose(data, ("full_name", "html_url", "license", "default_branch"))


def extract(key, raw, content_type):
    if content_type == "application/json":
        return read_json(key, raw)
    page = TextOnly(raw.decode("utf-8"))
    text = " ".join(" ".join(page.text).split())
    if key == "CONFERENCE_RECORD":
        return {"conference_title_linked_to_same_project": "LoveDA: A Remote Sensing Land-Cover Dataset for Domain Adaptive Semantic Segmentation" in text}
    return {
        "google_earth_commercial_promotion_restriction": "Google Earth content may not be used for any commercial or promotional purposes." in text,
        "maps_earth_streetview_source_attribution": "must provide attribution to Google and, if applicable, to our data providers." in text,
    }


def fetch(item):
    key, (method, url, expected) = item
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
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected metadata content type: {key}")
            blob = response.read(MAX_METADATA + 1)
            if len(blob) > MAX_METADATA:
                raise ValueError(f"Metadata exceeds bound: {key}")
            row.update({
                "metadata_sha256": sha256(blob).hexdigest(), "metadata_bytes": len(blob),
                "observed": extract(key, blob, expected)
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "archive_data_model_or_imagery_requests": 0,
        "sources": records,
    }, ensure_ascii=False, indent=2))
