"""Take fixed public release receipts without reading observational payloads."""

import hashlib
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


DOI = "https://api.datacite.org/dois/"
URLS = {
    "wood_individual": DOI + "10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91",
    "leaf_flower_cuttings": DOI + "10.6073/pasta/e11b53578c79ac8542f31d754a4f32fb",
    "herbarium_record": DOI + "10.6084/m9.figshare.19083239.v3",
    "phenocam_derived": DOI + "10.3334/ornldaac/2389",
    "phenocam_imagery": DOI + "10.3334/ornldaac/2364",
    "figshare_version": "https://api.figshare.com/v2/articles/19083239/versions/3",
    "edi_individual_eml": "https://pasta.lternet.edu/package/metadata/eml/knb-lter-hfr/3/37",
    "edi_cuttings_eml": "https://pasta.lternet.edu/package/metadata/eml/knb-lter-hfr/314/4",
    "nasa_catalog": "https://www.earthdata.nasa.gov/data/catalog/ornl-cloud-phenocam-v3-2389-3",
}
SCOPE_TERMS = {
    "wood_individual": {
        "individual_subject": "tagged individuals",
        "reproductive_coverage": "flowering and fruit development are also recorded",
        "derived_timing_possible": "estimation of a date between observations",
    },
    "leaf_flower_cuttings": {
        "measured_local_subject": "phenology of",
        "cuttings": "cuttings from",
        "source_plant_is_distinct": "individual source plants",
    },
    "herbarium_record": {"specimen_derived": "quantified using herbarium specimens"},
    "phenocam_derived": {
        "canopy_scope": "canopy greenness",
        "calculated_transition_output": "greenness rising and greenness falling transition dates",
        "derivative_input_role": "imagery",
    },
    "phenocam_imagery": {
        "primary_imagery": "time series of visible-wavelength digital camera imagery",
        "other_product_derivation": "raw imagery was used to derive information on phenology",
    },
}


def extract(key, raw):
    record = json.loads(raw)
    if key == "figshare_version":
        return {
            "doi": record["doi"], "version": record["version"],
            "published_date": record["published_date"], "resource_type": record["defined_type_name"],
        }
    data = record["data"]["attributes"]
    descriptions = data.get("descriptions", [])
    text = " ".join(
        re.sub(r"<[^>]+>", " ", row["description"])
        for row in descriptions if row["descriptionType"] == "Abstract"
    )
    normalized = " ".join(text.casefold().split())
    identifiers = []
    for entry in data.get("alternateIdentifiers", []):
        path = entry["alternateIdentifier"]
        exact = re.fullmatch(r"https://pasta\.lternet\.edu/package/eml/(knb-lter-hfr/\d+/\d+)", path)
        if exact:
            identifiers.append(exact[1])
    return {
        "doi": data["doi"],
        "title": data["titles"][0]["title"],
        "publisher": data["publisher"],
        "resource_type": data["types"]["resourceTypeGeneral"],
        "publication_year": data["publicationYear"],
        "version": data["version"],
        "issued": [row["date"] for row in data.get("dates", []) if row["dateType"] == "Issued"],
        "fixed_edi_package": identifiers,
        "scope_flags": {name: term in normalized for name, term in SCOPE_TERMS[key].items()},
    }


def fetch(item):
    key, url = item
    started = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S bounded phenology evidence"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = {"url": url, "effective_url": response.url, "http_status": response.status, "retrieved_at": started}
            if key in SCOPE_TERMS or key == "figshare_version":
                raw = response.read()
                result.update({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "anchors": extract(key, raw)})
            else:
                result["body_read"] = False
        return key, result
    except urllib.error.HTTPError as error:
        return key, {"url": url, "http_status": error.code, "retrieved_at": started, "access_reason": error.reason}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        receipts = dict(pool.map(fetch, URLS.items()))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))
