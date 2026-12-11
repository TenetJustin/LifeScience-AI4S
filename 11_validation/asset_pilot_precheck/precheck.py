#!/usr/bin/env python3
"""Verify the fixed WorldCover release and distribution via public metadata and HEAD."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
METADATA_LIMIT = 128 * 1024
ENDPOINTS = {
    "datacite": ("GET", "https://api.datacite.org/dois/10.5281/zenodo.7254221"),
    "zenodo": ("GET", "https://zenodo.org/api/records/7254221"),
    "object_head": (
        "HEAD",
        "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
        "ESA_WorldCover_10m_2021_v200_N00E006_Map.tif",
    ),
}
ROLES = {
    "Map": "model_classification",
    "InputQuality": "input_quality_metadata",
    "independent_reference": "external_ground_reference",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def receipt(key, opener):
    method, url = ENDPOINTS[key]
    result = {
        "method": method,
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public precheck"})
    try:
        with opener.open(request, timeout=15) as response:
            result["status"] = response.status
            if method == "HEAD":
                result.update(
                    content_length=response.headers.get("Content-Length"),
                    etag=response.headers.get("ETag"),
                    accepts_ranges=response.headers.get("Accept-Ranges"),
                )
                return result
            metadata = response.read(METADATA_LIMIT + 1)
            if len(metadata) > METADATA_LIMIT:
                raise ValueError("Metadata exceeded response limit")
            result["metadata_sha256"] = hashlib.sha256(metadata).hexdigest()
            data = json.loads(metadata)
            if key == "datacite":
                attributes = data["data"]["attributes"]
                result.update(
                    doi=attributes["doi"],
                    title=attributes["titles"][0]["title"],
                    release=attributes["version"],
                    issued=[entry["date"] for entry in attributes["dates"] if entry["dateType"] == "Issued"],
                    license_ids=[entry["rightsIdentifier"] for entry in attributes["rightsList"]
                                 if "rightsIdentifier" in entry],
                )
            else:
                metadata = data["metadata"]
                result.update(
                    doi=data["doi"],
                    title=metadata["title"],
                    release=metadata["version"],
                    issued=metadata["publication_date"],
                    record_id=data["id"],
                    license_id=metadata["license"]["id"],
                )
    except HTTPError as exc:
        result.update(status=exc.code, error=str(exc))
    except (URLError, OSError, KeyError, TypeError, IndexError, ValueError) as exc:
        result["error"] = str(exc)
    return result


def collect(opener=None):
    opener = opener if opener is not None else build_opener(NoRedirect())
    return {key: receipt(key, opener) for key in ENDPOINTS}


def verify(manifest, observations, previous):
    checks = {}

    def check(key, passed):
        checks[key] = bool(passed)

    for key, (method, url) in ENDPOINTS.items():
        row = observations.get(key, {})
        check(f"{key}_receipt", row.get("method") == method and row.get("url") == url
              and row.get("status") == 200 and not row.get("error"))

    registration = observations.get("datacite", {})
    record = observations.get("zenodo", {})
    header = observations.get("object_head", {})
    pinned = manifest["object"]
    approved_license = manifest["license"].casefold()

    for source, row in (("datacite", registration), ("zenodo", record)):
        check(f"{source}_identity", row.get("doi") == manifest["doi"]
              and row.get("title") == manifest["title"] and row.get("release") == manifest["release"])
        check(f"{source}_metadata_sha256", re.fullmatch(r"[a-f0-9]{64}", str(row.get("metadata_sha256"))))
    check("frozen_publication", registration.get("issued") == [manifest["issued"]]
          and record.get("issued") == manifest["issued"] and record.get("record_id") == manifest["zenodo_record_id"])
    check("matching_license", {str(item).casefold() for item in (registration.get("license_ids") or [])} == {approved_license}
          and str(record.get("license_id")).casefold() == approved_license and bool(manifest["source_obligations"]))

    history = {row["id"]: row for row in previous["sources"] if row["id"].startswith("WC-")}
    related = manifest["previous_receipts"]
    listing = history.get(related["object_listing"], {})
    manual = history.get(related["layer_roles"], {})
    old_head = history.get(related["object_head"], {})
    check("frozen_object", header.get("url") == pinned["url"] == old_head.get("requested_url")
          and pinned["url"].endswith("/" + pinned["key"])
          and old_head.get("method") == "HEAD" and old_head.get("status") == 200
          and listing.get("method") == "GET" and listing.get("status") == 200
          and str(pinned["header_bytes"]) == header.get("content_length") == old_head.get("Content-Length")
          and pinned["header_etag"] == header.get("etag") == old_head.get("ETag")
          and header.get("accepts_ranges") == old_head.get("Accept-Ranges") == "bytes")
    check("role_provenance", manual.get("method") == "GET" and manual.get("status") == 200
          and re.fullmatch(r"[a-f0-9]{64}", str(manual.get("sha256")))
          and manifest["expected_components"] == ROLES)
    check("independent_truth_guard", manifest["ground_truth_for_current_candidate"] is None
          and manifest["observed_components"].get("independent_reference") == "not_identified")
    check("metadata_scope", manifest["payload_fetched"] is False and manifest["g3_accepted"] is False)

    return {
        "case_id": manifest["case_id"],
        "scope": "metadata_and_head_only",
        "passed": all(checks.values()),
        "checks": checks,
        "g3_status": "open",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="refresh two registry replies and the fixed asset HEAD")
    args = parser.parse_args()
    manifest = load(HERE / "worldcover.json")
    prior = load(ROOT / manifest["previous_receipts"]["path"])
    observations = collect() if args.online else load(HERE / "live_receipts.json")
    report = verify(manifest, observations, prior)
    if args.online:
        report["observations"] = observations
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
