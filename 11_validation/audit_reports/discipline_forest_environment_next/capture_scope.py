#!/usr/bin/env python3
"""Capture public forest indicator scope and fixed vegetation release metadata."""

import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SOURCES = {
    "UNSD-1521": "https://unstats.un.org/sdgs/metadata/files/Metadata-15-02-01.pdf",
    "NEON-VEGETATION-R2025": "https://api.datacite.org/dois/10.48443/653k-mf13",
    "USFS-REPORT-REGISTRY": "https://api.crossref.org/works/10.2737/WO-GTR-97",
    "USFS-REPORT-PUBLISHER": "https://research.fs.usda.gov/treesearch/58137",
}
REQUIRED = {"UNSD-1521","NEON-VEGETATION-R2025"}
LIMIT = 570_000


def indicator_scope(content):
    text = subprocess.run(
        ["pdftotext","-f","1","-l","6","-layout","-","-"],input=content,capture_output=True,check=True,
    ).stdout.decode()
    pages = [" ".join(page.split()) for page in text.split("\f")]
    expectations = {
        "indicator_title":(1,r"Indicator 15\.2\.1: Progress towards sustainable forest management"),
        "biomass_series":(1,r"AG_LND_FRSTBIOPHA - Above-ground biomass in forest"),
        "certification_series":(1,r"AG_LND_FRSTCERT - Forest area certified under an independently verified certification scheme"),
        "area_change_series":(1,r"AG_LND_FRSTCHG - Annual forest area change rate"),
        "management_plan_series":(1,r"AG_LND_FRSTMGT - Proportion of forest area with a long-term management plan"),
        "indicator_references_area":(5,r"forest area that is under a long-term forest management plan"),
        "plan_reported":(6,r"long-term management plan are reported directly by countries to FAO"),
    }
    markers = {key:{"page":page,"located":bool(re.search(pattern,pages[page-1],re.I))}
               for key,(page,pattern) in expectations.items()}
    match = re.search(r"Last updated:\s*(\d{4}-\d{2}-\d{2})",pages[0])
    return {"scope_markers":markers,"document_last_updated":match.group(1) if match else None}


def vegetation_release(content):
    item = json.loads(content)["data"]["attributes"]
    title = item["titles"][0]["title"]
    text = " ".join(x["description"] for x in item["descriptions"]).casefold()
    safe = {"doi":item["doi"],"version":item["version"],"title":title,"publication_year":item["publicationYear"]}
    flags = {
        "fixed_release":safe["doi"] == "10.48443/653k-mf13" and safe["version"] == "RELEASE-2025",
        "structure_title":"vegetation structure" in title.casefold(),
        "territory_generic":"terrestrial" in text,
        "structure_measurement":"measurement" in text and "vegetation structure" in text,
    }
    return {"fields":safe,"scope_markers":{key:{"located":value} for key,value in flags.items()}}


def collect(item):
    key,url = item
    result = {"requested_url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url,timeout=9) as res:
            result.update(http_status=res.status,effective_url=res.geturl(),content_type=res.headers.get_content_type())
            if key == "USFS-REPORT-PUBLISHER":
                return key,result | {"status":"secondary_route_reachable_scope_not_checked"}
            body = res.read(LIMIT+1)
    except HTTPError as error:
        return key,result | {"http_status":error.code,"status":"unavailable","detail":str(error.reason)}
    except (URLError,TimeoutError) as error:
        return key,result | {"http_status":None,"status":"unavailable","detail":str(error)}
    if len(body) > LIMIT:
        return key,result | {"status":"document_over_limit"}
    result.update(response_sha256=sha256(body).hexdigest(),response_bytes=len(body))
    if key == "USFS-REPORT-REGISTRY":
        row = json.loads(body)["message"]
        return key,result | {"status":"identity_only",
                             "fields":{"doi":row["DOI"],"title":row["title"][0],"published":row["published"]["date-parts"],
                                       "scope_abstract_present":bool(row.get("abstract"))}}
    observed = indicator_scope(body) if key == "UNSD-1521" else vegetation_release(body)
    return key,result | observed | {
        "status":"located" if all(value["located"] for value in observed["scope_markers"].values()) else "scope_unconfirmed",
    }


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        snapshots = dict(pool.map(collect,SOURCES.items()))
    print(json.dumps(snapshots,ensure_ascii=False,indent=2))
    if any(snapshots[key]["status"] != "located" for key in REQUIRED):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
