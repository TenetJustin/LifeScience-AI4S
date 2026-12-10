"""Capture rights declarations and public metadata for three registered cases."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASELINE = "c72b4a9adca94504c29cc4ef2cc481d89ecc9165"
NEON_BLOG = "https://www.neonscience.org/impact/observatory-blog/"
WC = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/"
SOURCES = {
    "NEON_MAR30": ("GET", NEON_BLOG + "upcoming-required-logins-and-data-licensing-updates"),
    "NEON_JUN23": ("GET", NEON_BLOG + "next-week-required-logins-and-data-licensing-updates"),
    "NEON_JUN30": ("GET", NEON_BLOG + "logins-required-and-data-licensing-updated"),
    "NEON_PRIOR_COPY": ("GET", NEON_BLOG + "getting-started-what-new-users-should-know-about-neon-data"),
    "NEON_USAGE": ("GET", "https://www.neonscience.org/usage-policies"),
    "NEON_SITE_TERMS": ("GET", "https://www.neonscience.org/terms-use"),
    "NEON_RELEASE": ("GET", "https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026"),
    "NEON_DATACITE": ("GET", "https://api.datacite.org/dois/10.48443/9g4s-hq52"),
    "NEON_HARV": ("HEAD", "https://data.neonscience.org/api/v0/data/DP1.10058.001/HARV/2021-07?release=RELEASE-2026"),
    "WC_OWNER": ("GET", "https://esa-worldcover.org/en/data-access"),
    "WC_DATACITE": ("GET", "https://api.datacite.org/dois/10.5281/zenodo.7254221"),
    "WC_MAP": ("HEAD", WC + "map/ESA_WorldCover_10m_2021_v200_N00E006_Map.tif"),
    "WC_IQ": ("HEAD", WC + "inputquality/ESA_WorldCover_10m_2021_v200_N00E006_InputQuality.tif"),
    "WC_VITO_TERMS": ("GET", "https://vito.be/en/terms-and-conditions-use"),
    "FIG_ISSUER": ("GET", "https://api.figshare.com/v2/articles/22951232/versions/1"),
    "FIG_DATACITE": ("GET", "https://api.datacite.org/dois/10.6084/m9.figshare.22951232.v1"),
    "FIG_PUBLIC": ("GET", "https://figshare.com/articles/dataset/Global_forest_fragmentation_change_from_2000_to_2020/22951232/1"),
    "FIG_TERMS": ("GET", "https://figshare.com/terms"),
    "FIG_GUIDE": ("GET", "https://info.figshare.com/user-guide/how-to-choose-a-licence/"),
    "CC_BY_4": ("GET", "https://creativecommons.org/licenses/by/4.0/legalcode.en"),
    "CC0_1": ("GET", "https://creativecommons.org/publicdomain/zero/1.0/legalcode.en"),
}
ANCHORS = {
    "NEON_MAR30": ("March 30, 2026", "Starting in Summer 2026 (expected June)", "sign in or use an API token"),
    "NEON_JUN23": ("June 23, 2026", "Starting June 30, 2026", "Creative Commons Attribution 4.0 International (CC BY 4.0)", "sign in or use an API token"),
    "NEON_JUN30": ("June 30, 2026", "NEON has updated how users access NEON data", "sign in or use an API token", "from a CC0 license to a Creative Commons Attribution 4.0 International (CC BY 4.0) license"),
    "NEON_PRIOR_COPY": ("June 30, 2026", "Data downloaded before this change remain under the previous Creative Commons Zero (CC0) license", "users will need to log in to download data"),
    "NEON_USAGE": ("Creative Commons Attribution 4.0 International license (CC BY 4.0)", "NEON data may still be subject to other laws or rights such as for privacy", "Attributions and citations should be made to NEON for any use of the data", "Sample Usage Policy"),
    "NEON_SITE_TERMS": ("NEON Program web pages", "subject to copyright"),
    "WC_OWNER": ("Publications, models and data products that make use of these datasets must include proper acknowledgement", "including citing the datasets and the journal article", "WorldCover viewer (login required)", "Three band GeoTIFF providing three per pixel quality indicators", "independently validated by Wageningen University", "10.5281/zenodo.7254221"),
    "WC_VITO_TERMS": ("at the end of every session", "information on the Website"),
    "FIG_GUIDE": ("the following licenses are available", "CC0 (tabular datasets and metadata)", "Typically used for software", "Creative Commons"),
    "CC_BY_4": ("reproduce and Share the Licensed Material", "produce, reproduce, and Share Adapted Material", "retain the following if it is supplied by the Licensor", "indicate if You modified the Licensed Material", "include the text of, or the URI or hyperlink to, this Public License", "publicity, privacy, and/or other similar personality rights", "Patent and trademark rights are not licensed"),
    "CC0_1": ("Waiver", "affirms", "Copyright and Related Rights", "trademark or patent rights", "Affirmer"),
}


class LocalRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        original = urlsplit(request.full_url)
        target = urlsplit(new_url)
        if request.get_method() == "HEAD" or target.scheme != "https" or target.hostname != original.hostname:
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def observations(key, body):
    if key.endswith("DATACITE"):
        data = json.loads(body)["data"]["attributes"]
        return {field: data[field] for field in ("doi", "rightsList", "dates", "version", "types", "url")}
    if key == "FIG_ISSUER":
        data = json.loads(body)
        return {"doi": data["doi"], "version": data["version"], "issued": data["published_date"],
                "license": data["license"], "files": [{"id": item["id"], "name": item["name"],
                                                        "url": item["download_url"]} for item in data["files"]]}
    text = body.decode("utf-8")
    if key == "NEON_RELEASE":
        script = re.search(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', text,
                           re.DOTALL | re.IGNORECASE)
        data = json.loads(script[1])
        return {field: data[field] for field in ("identifier", "name", "version", "license")}
    plain = " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())
    return {"anchors": [term for term in ANCHORS.get(key, ()) if term.casefold() in plain.casefold()]}


def collect(item):
    key, (method, url) = item
    record = {"id": key, "method": method, "url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S provenance audit"})
        with build_opener(LocalRedirect()).open(request, timeout=18) as response:
            record["status"] = response.status
            record["headers"] = {field: response.headers[field] for field in ("Content-Type", "Content-Length", "ETag")
                                 if field in response.headers}
            if method == "GET":
                body = response.read(1000001)
                if len(body) > 1000000:
                    raise ValueError(f"Oversize public evidence metadata: {key}")
                record["metadata_bytes"] = len(body)
                record["metadata_sha256"] = sha256(body).hexdigest()
                record["observed"] = observations(key, body)
    except HTTPError as error:
        record["status"] = error.code
        error.close()
    return record


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        items = list(pool.map(collect, SOURCES.items()))
    print(json.dumps({"baseline": BASELINE, "research_payload_requests": 0, "account_operations": 0, "sources": items},
                     ensure_ascii=False, indent=2))
