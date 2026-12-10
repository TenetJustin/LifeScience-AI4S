#!/usr/bin/env python3
"""Collect publisher metadata and one header-only check for two ecology pressure cases."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

ZENODO = "https://zenodo.org/api/records/14043031"
TRY = "https://www.try-db.org/TryWeb/"
SOURCES = {
    "RAM-01": ("GET", "https://www.ramlegacy.org/"),
    "RAM-02": ("GET", ZENODO),
    "RAM-03": ("GET", "https://api.datacite.org/dois/10.5281/zenodo.14043031"),
    "RAM-04": ("GET", ZENODO + "/versions"),
    "RAM-05": ("GET", "https://www.ramlegacy.org/stock-summary-description/"),
    "RAM-06": ("HEAD", ZENODO + "/files/RAMLDB%20v4.66.zip/content"),
    "TRY-01": ("GET", TRY + "Home.php"),
    "TRY-02": ("GET", TRY + "Database.php"),
    "TRY-03": ("GET", TRY + "Prop0.php"),
    "TRY-04": ("GET", TRY + "TRY_Intellectual_Property_Guidelines.pdf"),
    "TRY-05": ("GET", TRY + "dp.php"),
    "TRY-06": ("GET", TRY + "Data.php"),
}
ANCHORS = {
    "RAM-01": {
        "stock_assessment_scope": "a compilation of stock assessment results for commercially exploited marine populations",
        "maintainer_release_name": "Version 4.66-assessment-only. Released 2024-11-06.",
        "exact_zenodo_release": "https://zenodo.org/records/14043031",
    },
    "RAM-05": {
        "spawning_stock_biomass": "SSB &#8211; Spawning stock biomass",
        "fishing_mortality": "F &#8211; Fishing mortality (instantaneous rate)",
        "survey_biomass": "survB &#8211; Survey biomass",
        "quota": "TAC &#8211; Total allowable catch",
    },
    "TRY-01": {
        "exact_v7_release_date": "Database version 7 online (2026-09-04)",
        "reported_trait_records": "22,860,407 trait records",
        "reported_taxa": "306,701 plant taxa",
        "v7_taxonomy": "taxonomy is now harmonized with GBIF",
    },
    "TRY-02": {
        "legacy_document_describes_v6": "Currently, TRY version 6 is available",
        "legacy_taxonomic_backbone": "taxonomic names are resolved against the World Flora Online (WFO)",
        "numerical_units": "Numerical trait values are standardized to one appropriate unit",
        "computed_values": "the third trait is being calculated and this value is added to the database",
    },
    "TRY-03": {
        "selected_traits_taxa_or_sets": "based on selected traits and species or datasets",
        "default_open_with_exception": "under a CC BY license. For records temporarily restricted you need permission by data owners",
        "registration_required": "Registration is required to continue",
    },
    "TRY-04": {
        "licence_code": "creativecommons.org/licenses/by/4.0",
        "embargo": "TRY accepts an embargo period",
        "do_not_redistribute_without_permission": "unless expressly permitted by the respective data custodian(s)",
    },
    "TRY-05": {
        "no_payload_in_explore": "No data available here - use this to prepare your data request",
        "separate_file_archive": "Get data from the File Archive",
    },
    "TRY-06": {"complementary_repository": "This is an archive service of the TRY Initiative complementary to the TRY Database"},
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def collect_fields(ident, body):
    if ident in ANCHORS:
        if ident == "TRY-04":
            body = subprocess.run(
                ["pdftotext", "-layout", "-", "-"], input=body, capture_output=True, check=True
            ).stdout
        text = " ".join(body.decode("utf-8", errors="replace").split())
        return {"locators_found": {key: phrase in text for key, phrase in ANCHORS[ident].items()}}
    data = json.loads(body)
    if ident == "RAM-02":
        meta = data["metadata"]
        return {
            "doi": data["doi"], "concept_doi": data["conceptdoi"], "record_revision": data["revision"],
            "version": meta["version"], "released": meta["publication_date"], "license": meta["license"]["id"],
            "files": [{key: item[key] for key in ("key", "size", "checksum", "links")} for item in data["files"]],
        }
    if ident == "RAM-03":
        attributes = data["data"]["attributes"]
        return {key: attributes[key] for key in ("doi", "version", "rightsList", "relatedIdentifiers", "dates")}
    return {
        "listing": [
            {"doi": entry["doi"], "version": entry["metadata"]["version"]}
            for entry in data["hits"]["hits"]
        ]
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
            row.update(status=response.status, actual_url=response.url)
            if method == "HEAD":
                row.update(content_length=response.headers.get("Content-Length"),
                           content_type=response.headers.get("Content-Type"))
                return ident, row
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("Catalogue or document exceeds configured size")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), **collect_fields(ident, body))
    except HTTPError as error:
        row.update(status=error.code, error=str(error))
    except (URLError, OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        row["error"] = str(error)
    return ident, row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(capture, ident, *endpoint) for ident, endpoint in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
