#!/usr/bin/env python3
"""Collect public product metadata and repository documentation for GEDI L4B and SPRINT."""

import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

CMR = "https://cmr.earthdata.nasa.gov/search/"
COLLECTION = CMR + "collections.umm_json?page_size=2&doi=10.3334%2FORNLDAAC%2F"
ORNL = "https://daac.ornl.gov/cgi-bin/dsviewer.pl?ds_id="
BIO = "https://biolincc.nhlbi.nih.gov"
SOURCES = {
    "GEDI-01": ORNL + "2017",
    "GEDI-02": "https://api.datacite.org/dois/10.3334/ORNLDAAC/2017",
    "GEDI-03": "https://api.datacite.org/dois/10.3334/ORNLDAAC/2299",
    "GEDI-04": COLLECTION + "2017",
    "GEDI-05": COLLECTION + "2299",
    "GEDI-06": CMR + "granules.umm_json?collection_concept_id=C2792577683-ORNL_CLOUD&page_size=2",
    "GEDI-07": ORNL + "2299",
    "GEDI-08": "https://www.earthdata.nasa.gov/data/catalog/ornl-cloud-gedi-l4b-gridded-biomass-v2-1-2299-2.1",
    "GEDI-09": "https://science.nasa.gov/earth-science/earth-science-data/data-information-policy",
    "GEDI-10": "https://daac.ornl.gov/about",
    "SPRINT-01": BIO + "/studies/sprint/",
    "SPRINT-02": BIO + "/catalog/sprint/",
    "SPRINT-03": BIO + "/media/studies/sprint/SPRINT_Guide_to_Use_of_Data_Sets.pdf",
    "SPRINT-04": BIO + "/faq/",
    "SPRINT-05": "https://clinicaltrials.gov/api/v2/studies/NCT01206062",
    "SPRINT-06": BIO + "/studies/sprint_pop/",
    "SPRINT-07": BIO + "/studies/sprint_mind/",
}
ANCHORS = {
    "GEDI-01": {
        "published_v2": "2022-03-29",
        "listed_version_v21": "2023-10-29",
        "v2_data_restricted": "<strong>Access is restricted</strong>",
        "cell_estimate": "statistically infer mean AGBD",
    },
    "SPRINT-01": {
        "accession": "HLB02021925a",
        "data_page_update": "December 18, 2025",
        "includes_primary_paper_subset": "previously released SPRINT Primary Outcome Paper (SPRINT-POP)",
        "includes_mri_and_mind": "including the MRI and MIND data",
        "login_for_request": "researchers must be registered on this site to submit",
        "no_commercial_flag": r"Commercial Use Data Restrictions</b>\s*<span[^>]*>No</span>",
    },
    "SPRINT-02": {
        "catalogue_accession": "HLB02021925a",
        "catalogue_update": "<p>2020-07-22</p>",
    },
    "SPRINT-03": {
        "historical_release": "Guide to Use of Data Sets in 2017 Release",
        "guide_update": "updated July 14, 2020",
        "primary_events": "primarysurv - primary study outcome events",
        "primary_recurrent_events": "primaryall - all adjudicated primary outcome events",
        "ancillary_mri_entities": "MIND MRI baseline datasets",
        "example_ancillary_object": "mri_total_base",
    },
    "SPRINT-04": {
        "registered_account": "must register for a BioLINCC account",
        "application_scope": "description of your research",
        "needs_institutional_approval_documentation": "Institutional Review Board",
        "agreement_before_release": "prior to data release",
    },
}


def extract(ident, body):
    if ident in ANCHORS:
        if ident == "SPRINT-03":
            source = subprocess.run(
                ["pdftotext", "-layout", "-", "-"], check=True, input=body, capture_output=True
            ).stdout
        else:
            source = body
        text = " ".join(source.decode("utf-8").split())
        return {"locators_found": {
            key: bool(re.search(term, text)) if key == "no_commercial_flag" else term in text
            for key, term in ANCHORS[ident].items()
        }}
    if ident in {"GEDI-07", "GEDI-08", "GEDI-09", "GEDI-10", "SPRINT-06", "SPRINT-07"}:
        return {}
    data = json.loads(body)
    if ident in {"GEDI-02", "GEDI-03"}:
        attributes = data["data"]["attributes"]
        return {key: attributes[key] for key in ("doi", "version", "rightsList", "dates", "titles")}
    if ident in {"GEDI-04", "GEDI-05"}:
        result = data["items"][0]
        collection = result["umm"]
        meta = result["meta"]
        return {
            "concept_id": meta["concept-id"], "catalogue_revision": meta["revision-id"],
            "version": collection["Version"], "doi": collection["DOI"]["DOI"],
            "summary": collection["Abstract"], "constraints": collection.get("UseConstraints"),
            "storage_indicates_protected_data": any(
                "protected" in link and link.endswith("/data") for link in meta.get("s3-links", [])
            ),
        }
    if ident == "GEDI-06":
        return {
            "registered_granule_count": data["hits"],
            "bounded_listing": [
                {
                    "granule_concept_id": item["meta"]["concept-id"],
                    "granule_id": item["umm"]["GranuleUR"],
                    "registered_distribution": item["umm"]["DataGranule"]["ArchiveAndDistributionInformation"],
                }
                for item in data["items"]
            ],
        }
    protocol = data["protocolSection"]
    return {
        "nct_id": protocol["identificationModule"]["nctId"],
        "min_age": protocol["eligibilityModule"]["minimumAge"],
        "primary_outcome": protocol["outcomesModule"]["primaryOutcomes"][0]["measure"],
    }


def capture(ident, url):
    receipt = {
        "method": "GET", "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, headers={"User-Agent": "LifeScience-AI4S public catalogue audit"})
    limit = 512 * 1024
    try:
        with urlopen(request, timeout=16) as response:
            receipt.update(status=response.status, resolved_url=response.url)
            source = response.read(limit + 1)
        if len(source) > limit:
            raise ValueError("Catalogue or public documentation exceeded size bound")
        receipt.update(bytes=len(source), sha256=hashlib.sha256(source).hexdigest(), **extract(ident, source))
    except HTTPError as error:
        receipt.update(status=error.code, error=str(error))
    except (URLError, OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        receipt["error"] = str(error)
    return ident, receipt


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(capture, ident, url) for ident, url in SOURCES.items()]
        print(json.dumps(dict(job.result() for job in jobs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
