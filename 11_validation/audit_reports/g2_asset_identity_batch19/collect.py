#!/usr/bin/env python3
"""Collect public release documentation, metadata, and access headers for mapping 225."""

import hashlib
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

GH_RAW = "https://raw.githubusercontent.com/allenai/s2orc/"
HISTORICAL_COMMIT = "0eed5ed9764463edc2112c9ea84fbac293d9527f"
S2 = "https://api.semanticscholar.org/datasets/v1/release/"
BIOASQ = "https://participants-area.bioasq.org/"
SOURCES = {
    "S2-01": ("GET", GH_RAW + HISTORICAL_COMMIT + "/README.md"),
    "S2-02": ("GET", GH_RAW + "master/README.md"),
    "S2-03": ("GET", "https://aclanthology.org/2020.acl-main.447/"),
    "S2-04": ("GET", S2 + "latest"),
    "S2-05": ("GET", S2 + "2026-12-01"),
    "S2-06": ("HEAD", S2 + "2020-07-05/dataset/s2orc/"),
    "S2-07": ("HEAD", S2 + "2026-12-01/dataset/s2orc/"),
    "BQ-01": ("GET", BIOASQ + "datasets/"),
    "BQ-02": ("HEAD", BIOASQ + "Tasks/13b/trainingDataset/"),
    "BQ-03": ("HEAD", BIOASQ + "Tasks/13b/goldenDataset/"),
    "BQ-04": ("GET", "https://www.nlm.nih.gov/databases/download/terms_and_conditions.html"),
}
ANCHORS = {
    "S2-01": {
        "legacy_release": "Release: 2020-07-05",
        "legacy_id": "20200705v1",
        "legacy_coverage": "papers up until 2020-04-14",
        "legacy_licence": "https://creativecommons.org/licenses/by-nc/2.0/",
        "legacy_noncommercial": "S2ORC is only for non-commercial use",
        "legacy_request_workflow": "Please request access to S2ORC",
        "different_file_families": "metadata/ and pdf_parses/",
    },
    "S2-02": {
        "legacy_support_ceased": "We are no longer supporting access to this version",
        "historical_download_retired": "The original S2ORC dataset files are no longer available for download",
        "modern_reimplementation": "a reimplementation of the ideas from the research project",
        "modern_licence_origin": "https://opendatacommons.org/licenses/by/1-0/",
    },
    "S2-03": {"proceedings_doi": "10.18653/v1/2020.acl-main.447"},
    "BQ-04": {
        "citation_requirement": "Courtesy of the U.S. National Library of Medicine",
        "redistribution_currency": "maintain the most current version",
        "copyright_boundary": "NLM does not provide legal advice regarding copyright",
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def release_metadata(ident, body):
    if ident in ANCHORS:
        text = " ".join(body.decode("utf-8", errors="replace").replace("`", "").split())
        return {"locators_found": {key: phrase in text for key, phrase in ANCHORS[ident].items()}}
    if ident in {"S2-04", "S2-05"}:
        record = json.loads(body)
        item = next(row for row in record["datasets"] if row["name"] == "s2orc")
        return {"release_id": record["release_id"], "asset_name": item["name"],
                "indicates_parsed_full_text": "parsed full-body text" in item["README"],
                "indicates_odc_by": "https://opendatacommons.org/licenses/by/1.0/" in item["README"],
                "records_source_licence": "license/url/status information from Unpaywall" in item["README"],
                "has_file_manifest": "files" in item}
    text = body.decode("utf-8", errors="replace")
    block = next(match for match in re.findall(r"<tr>(.*?)</tr>", text, re.S)
                 if "<td>BioASQ13</td>" in match)
    block = re.sub(r"<!--.*?-->", "", block, flags=re.S)
    plain_row = " ".join(html.unescape(re.sub("<[^>]+>", " ", block)).split())
    return {
        "official_edition_row": plain_row,
        "catalogue_anchors": {
            "train_path": '/Tasks/13b/trainingDataset/' in block,
            "gold_path": '/Tasks/13b/goldenDataset/' in block,
            "question_count_header": "Number of questions" in text,
            "cc_by_2_5": "https://creativecommons.org/licenses/by/2.5/" in text,
            "known_nlm_source_terms": "https://www.nlm.nih.gov/databases/download/terms_and_conditions.html" in text,
            "auth_requirement": "only registered users can download the training set" in text,
        },
    }


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public library release audit"})
    opener = build_opener(NoRedirect())
    limit = 256 * 1024
    try:
        with opener.open(request, timeout=17) as response:
            row.update(status=response.status, resolved_url=response.url)
            if method == "HEAD":
                row["headers"] = {name: response.headers[name] for name in ("Content-Type", "Content-Length")
                                  if name in response.headers}
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("public metadata exceeded configured limit")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **release_metadata(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=error.reason)
        location = urlsplit(error.headers.get("Location", ""))
        if ident in {"BQ-02", "BQ-03"} and location.netloc == "participants-area.bioasq.org":
            row["auth_path"] = location.path
            row["after_auth_destination"] = parse_qs(location.query).get("next", [None])[0]
    except (URLError, OSError, KeyError, TypeError, ValueError, StopIteration) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
