#!/usr/bin/env python3
"""Collect public documentation and exact registry metadata, with no dataset file requests."""

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

SOURCES = {
    "WC-R01": ("https://esa-worldcover.org/en/data-access", "text/html", 256 * 1024),
    "WC-R02": (
        "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf",
        "application/pdf",
        3 * 1024 * 1024,
    ),
    "CW-R01": ("https://zenodo.org/api/records/3890034/versions", "application/json", 256 * 1024),
}


def observe(url, expected_type, limit):
    row = {
        "method": "GET",
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    try:
        request = Request(url, headers={"User-Agent": "LifeScience-AI4S public documentation audit"})
        with urlopen(request, timeout=20) as response:
            row.update(status=response.status, final_url=response.url, media_type=response.headers.get_content_type())
            if row["media_type"] != expected_type:
                raise ValueError("Unexpected media type")
            document = response.read(limit + 1)
            if len(document) > limit:
                raise ValueError("Response exceeds documentation limit")
            row.update(bytes=len(document), sha256=hashlib.sha256(document).hexdigest())
    except HTTPError as error:
        return dict(row, status=error.code, error=str(error)), None
    except (OSError, URLError, ValueError) as error:
        return dict(row, error=str(error)), None
    return row, document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-copy", type=Path, help="Optional local copy of the public methods PDF for audit")
    args = parser.parse_args()
    evidence = {}
    for ident, parameters in SOURCES.items():
        row, document = observe(*parameters)
        evidence[ident] = row
        if document is None:
            continue
        if ident == "WC-R02" and args.report_copy:
            args.report_copy.write_bytes(document)
        if ident == "CW-R01":
            hits = json.loads(document)["hits"]["hits"]
            row["records"] = [
                {
                    "id": hit.get("id"),
                    "doi": hit.get("doi"),
                    "version": hit["metadata"].get("version"),
                    "revision": hit.get("revision"),
                    "publication_date": hit["metadata"].get("publication_date"),
                }
                for hit in hits
            ]
    print(json.dumps(evidence, ensure_ascii=False, indent=2))
    return int(any("error" in row for row in evidence.values()))


if __name__ == "__main__":
    raise SystemExit(main())
