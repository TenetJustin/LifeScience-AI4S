"""Capture official release metadata and selected NetCDF HEADs for two physical products."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "6a01d284fbcc287932370aaa5b96f341f60da774"
DATACITE = "https://api.datacite.org/dois/"
SEA_API = "https://zenodo.org/api/records/5482547"
NOAA_ACCESSION = "https://www.ncei.noaa.gov/data/oceans/ncei/archive/data/0164586/"
NOAA_DERIVED = NOAA_ACCESSION + "derived/"
SEA_NAMES = {
    "SEA_GLOBAL_HEAD": "SeaFlux_v2021.04_fgco2_global.nc",
    "SEA_GRID_HEAD": "SeaFlux_v2021.04_fgco2_all_winds_products.nc",
    "SEA_STATE_HEAD": "SeaFlux_v2021.04_spco2_SOCOM_unfilled_1982-2019.nc",
}
NOAA_NAMES = {
    "NOAA_HEAT_HEAD": "heat_content_anomaly_0-2000_yearly.nc",
    "NOAA_TEMPERATURE_HEAD": "mean_temperature_anomaly_0-2000_yearly.nc",
}
SOURCES = {
    "SEA_ARCHIVE": ("GET", SEA_API, "sea_archive"),
    "SEA_NATIVE": ("GET", "https://zenodo.org/records/5482547", "sea_native"),
    "SEA_HISTORY": ("GET", SEA_API + "/versions", "sea_history"),
    "SEA_RELEASE_DOI": ("GET", DATACITE + "10.5281/zenodo.5482547", "doi"),
    "SEA_CONCEPT_DOI": ("GET", DATACITE + "10.5281/zenodo.4133802", "doi"),
    "SEA_ARTICLE_DOI": ("GET", "https://api.crossref.org/works/10.5194/essd-13-4693-2021", "article_doi"),
    "SEA_AUTHOR_RECORD": ("GET", "https://essd.copernicus.org/articles/13/4693/2021/", "sea_author"),
    "NOAA_DOI": ("GET", DATACITE + "10.7289/V53F4MVP", "doi"),
    "NOAA_OWNER": ("GET", "https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.nodc:0164586/html", "noaa_owner"),
    "NOAA_LANDING": ("GET", "https://www.ncei.noaa.gov/archive/accession/0164586", "noaa_landing"),
    "NOAA_ROOT_INDEX": ("GET", NOAA_ACCESSION, "noaa_root"),
    "NOAA_DERIVED_INDEX": ("GET", NOAA_DERIVED, "noaa_derived"),
}
for key, name in SEA_NAMES.items():
    SOURCES[key] = ("HEAD", f"{SEA_API}/files/{name}/content", "headers")
for key, name in NOAA_NAMES.items():
    SOURCES[key] = ("HEAD", NOAA_DERIVED + name, "headers")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def file_inventory(item):
    return [{"name": row["key"], "size_bytes": row["size"], "archive_md5": row["checksum"],
             "url": row["links"]["self"]} for row in item["files"]]


def release_metadata(item):
    meta = item["metadata"]
    return {"doi": item["doi"], "concept_doi": item["conceptdoi"], "title": meta["title"],
            "version": meta.get("version"), "issued": meta["publication_date"],
            "license": (meta.get("license") or {}).get("id")}


def extract(kind, data):
    if kind in {"sea_archive", "sea_history", "doi", "article_doi"}:
        raw = json.loads(data)
        if kind == "sea_archive":
            desc = plain(raw["metadata"]["description"])
            anchors = ("Fluxes calculated using the standardized approach", "globally integrated sea-air CO2 fluxes",
                       "the sea-air CO2 flux for all spCO2 products", "spco2_SOCOM_unfilled", "downloaded from various sources")
            return release_metadata(raw) | {"inventory": file_inventory(raw),
                                            "authors_public_anchors": [term for term in anchors if term in desc]}
        if kind == "sea_history":
            releases = raw["hits"]["hits"]
            anchor_dois = {"10.5281/zenodo.5482547", "10.5281/zenodo.5148795"}
            return {"series": [release_metadata(item) for item in releases],
                    "same_label_releases": [release_metadata(item) | {"inventory": file_inventory(item)}
                                            for item in releases if item["doi"] in anchor_dois]}
        if kind == "doi":
            attrs = raw["data"]["attributes"]
            fields = ("doi", "titles", "version", "url", "dates", "rightsList", "relatedIdentifiers", "types")
        else:
            attrs = raw["message"]
            fields = ("DOI", "title", "type", "published-online", "relation")
        return {key: attrs[key] for key in fields}
    html = data.decode("utf-8")
    text = plain(html)
    if kind == "sea_native":
        match = re.search(r"Published ([A-Za-z]+ \d+, \d+)\s*\|\s*Version (2021\.04\.03)", text)
        return {"publication_label": match[0], "version": match[2]}
    if kind == "sea_author":
        return {"author_archive_link_seen": any("10.5281/zenodo.5482547" in html[match.start():match.start() + 3500]
                                                for match in re.finditer("Data availability", html, re.I))}
    if kind == "noaa_owner":
        anchors = ("calculated from in situ oceanographic subsurface profile data", "Use Constraints Cite as",
                   "[indicate subset used]", "Accessed [date]", "Use liability: NOAA and NCEI cannot provide any warranty")
        return {"anchors": [term for term in anchors if term in text], "official_https_directory_link": NOAA_ACCESSION in html}
    links = re.findall(r'href="([^"<>]+)"', html)
    if kind == "noaa_root":
        return {"derived_path_present": "derived/" in links}
    if kind == "noaa_derived":
        return {"selected_filenames": [name for name in NOAA_NAMES.values() if name in links]}
    return {"accession_record_public": "0164586" in text}


def collect(item):
    key, (method, url, kind) = item
    out = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
    try:
        with build_opener(NoRedirect()).open(req, timeout=20) as response:
            out["status"] = response.status
            out["headers"] = {header: response.headers[header] for header in
                              ("Content-Type", "Content-Length", "Content-Disposition", "Last-Modified", "ETag") if header in response.headers}
            if method == "GET":
                content_type = response.headers.get("Content-Type", "").lower()
                if not content_type.startswith(("text/html", "application/json")) or response.headers.get("Content-Disposition"):
                    out["reason"] = "Unexpected response media or attachment; body unread"
                    return out
                body = response.read(600001)
                if len(body) > 600000:
                    raise ValueError(f"Oversize metadata response at {key}")
                out["metadata_bytes"] = len(body)
                out["metadata_sha256"] = sha256(body).hexdigest()
                out["observed"] = extract(kind, body)
    except HTTPError as error:
        out["status"] = error.code
        redirect = urlsplit(error.headers.get("Location", ""))
        if 300 <= error.code < 400 and redirect.hostname in {"www.ncei.noaa.gov", "ncei.noaa.gov"}:
            out["redirect_target_host_and_path"] = [redirect.hostname, redirect.path]
        error.close()
    except (TimeoutError, URLError) as error:
        out["status"] = None
        out["network_error"] = type(error).__name__
    return out


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as executor:
        receipts = list(executor.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0,
                     "station_coordinate_records_retained": 0, "sources": receipts}, ensure_ascii=False, indent=2))
