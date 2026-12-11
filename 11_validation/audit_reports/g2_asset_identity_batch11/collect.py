#!/usr/bin/env python3
"""Record the public GeoLifeCLEF listings, USDA documentation, and archive headers."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

PUBLISHED_SHARE = "https://lab.plantnet.org/seafile/"
SHARE = "https://seafile.plantnet.org/"
TOKEN = "bdb829337aa44a9489f6"
LIST = SHARE + "api/v2.1/share-links/" + TOKEN + "/dirents/?path="
USDA = "https://fdc.nal.usda.gov/"
SR = USDA + "fdc-datasets/FoodData_Central_sr_legacy_food_"
SOURCES = {
    "GLC-01": ("GET", "https://www.imageclef.org/node/317"),
    "GLC-02": ("GET", SHARE + "d/" + TOKEN + "/"),
    "GLC-03": ("GET", LIST + "%2F"),
    "GLC-04": ("GET", LIST + "%2FPresenceOnlyOccurrences%2F"),
    "GLC-05": ("GET", LIST + "%2FPresenceAbsenceSurveys%2F"),
    "GLC-06": ("GET", "https://www.kaggle.com/api/v1/competitions/data/list/geolifeclef-2024"),
    "GLC-07": ("GET", "https://api.github.com/repos/plantnet/GeoLifeCLEF"),
    "SR-01": ("GET", USDA + "download-datasets/"),
    "SR-02": ("GET", USDA + "data-documentation/"),
    "SR-03": ("GET", USDA + "api-guide/"),
    "SR-04": ("GET", "https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR-Legacy/SR-Legacy_Doc.pdf"),
    "SR-05": ("HEAD", SR + "json_2018-04.zip"),
    "SR-06": ("HEAD", SR + "csv_2018-04.zip"),
}
ANCHORS = {
    "GLC-01": {
        "competition_task": "This challenge aims to predict plant species in a given location and time",
        "presence_absence": "Presence-Absence (PA) surveys",
        "presence_only": "Presence-Only (PO) occurrences",
        "published_po_path": "PresenceOnlyOccurences/GLC24_PO_metadata_train.csv",
        "published_pa_path": "PresenceAbsenceSurveys/GLC24_PA_metadata_train.csv",
        "organiser_share": PUBLISHED_SHARE + "d/" + TOKEN + "/",
    },
    "GLC-02": {"public_share": "dirName: 'public_files'", "displays_download": "canDownload: true"},
    "SR-01": {
        "release": ">04/2018</td>",
        "official_json_zip": "/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip",
        "official_csv_zip": "/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip",
    },
    "SR-02": {"final_release": "Final release April 2018"},
    "SR-03": {
        "cc0": "CC0 1.0 Universal (CC0 1.0)",
        "citational_request": "we request that users list FoodData Central as the source",
    },
    "SR-04": {
        "release_month": "Version Current: April 2018",
        "food_unit": "Food Description File",
        "nutrient_unit": "Nutrient Data File Format",
        "analytical_inferred_imputed": "Type of data (e.g., analytical, calculated, imputed",
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def extract(ident, body):
    if ident in ANCHORS:
        if ident == "SR-04":
            body = subprocess.run(
                ["pdftotext", "-layout", "-", "-"], input=body, capture_output=True, check=True
            ).stdout
        text = " ".join(body.decode("utf-8", errors="replace").split())
        return {"locators_found": {key: term in text for key, term in ANCHORS[ident].items()}}
    if ident == "GLC-06":
        return {}
    data = json.loads(body)
    if ident == "GLC-07":
        return {"repository": data["full_name"], "description": data["description"],
                "code_license": data["license"]["spdx_id"]}
    return {
        "root_path": data["dir_path"],
        "named_entries": [
            {
                "path": entry.get("folder_path", entry.get("file_path")),
                "name": entry.get("folder_name", entry.get("file_name")),
                "size": entry["size"],
                "last_modified": entry["last_modified"],
                "directory": entry["is_dir"],
            }
            for entry in data["dirent_list"]
        ],
    }


def capture(ident, method, url):
    row = {
        "method": method, "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    opener = build_opener(NoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S public metadata audit"})
    limit = 512 * 1024
    try:
        with opener.open(request, timeout=16) as response:
            row.update(status=response.status, response_url=response.url)
            if method == "HEAD":
                row.update(response_headers={
                    key: response.headers.get(key) for key in ("Content-Length", "Content-Type", "Last-Modified", "ETag")
                })
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("public metadata response exceeds size bound")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **extract(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=str(error))
    except (URLError, OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(future.result() for future in futures), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
