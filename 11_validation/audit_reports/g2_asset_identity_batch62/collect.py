"""Capture HF003 catalogue rights, package responses and an author-hosted HEAD."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree
from zoneinfo import ZoneInfo


LIMIT = 135000
DOI = "10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91"
PACKAGE = "knb-lter-hfr.3.37"
EML = "https://pasta.lternet.edu/package/metadata/eml/knb-lter-hfr/3/37"
LANDING = "https://portal.edirepository.org/nis/mapbrowse?packageid=" + PACKAGE
DAILY = "https://harvardforest.fas.harvard.edu/data/p00/hf003/hf003-02-daily.csv"
DAILY_TARGET = DAILY.replace("harvardforest.fas", "harvardforest1.fas")
DATAONE = "https://cn.dataone.org/cn/v2/"
SOURCES = {
    "H62-HARVARD": ("GET", "https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003", "text/html"),
    "H62-DATACITE": ("GET", "https://api.datacite.org/dois/" + DOI, "application/json"),
    "H62-EDI-POLICY": ("GET", "https://edirepository.org/about/edi-policy#data-policy", "text/html"),
    "H62-EDI-PORTAL": ("GET", LANDING, "text/html"),
    "H62-EDI-EML": ("GET", EML, "*/*"),
    "H62-DOI": ("HEAD", "https://doi.org/" + DOI, "text/html"),
    "H62-DATAONE-RESOLVE": ("GET", DATAONE + "resolve/" + quote(EML, safe=""), "application/xml"),
    "H62-DATAONE-META": ("GET", DATAONE + "meta/" + quote(EML, safe=""), "application/xml"),
    "H62-HARVARD-FILE-LINK": ("HEAD", DAILY, "*/*"),
    "H62-HARVARD-FILE-TARGET": ("HEAD", DAILY_TARGET, "*/*"),
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def project(key, body):
    if key == "H62-DATACITE":
        attrs = json.loads(body)["data"]["attributes"]
        return {k: attrs.get(k) for k in ("doi", "types", "publicationYear", "version", "dates", "registered", "rightsList", "identifiers", "url")}
    if key in {"H62-EDI-EML", "H62-DATAONE-RESOLVE", "H62-DATAONE-META"}:
        root = ElementTree.fromstring(body)
        tags = {tag.tag.split("}")[-1] for tag in root.iter()}
        return {"metadata_root": root.tag.split("}")[-1], "contains_access_elements": "access" in tags,
                "contains_publication_date_element": "pubDate" in tags}
    raw = body.decode("utf-8", "replace")
    text = text_of(raw)
    if key == "H62-HARVARD":
        return {
            "citation_matches_fixed_release": f"HF003 (v.37). Environmental Data Initiative: https://doi.org/{DOI}" in text,
            "shows_license_cc0": "Creative Commons CC0 1.0 (No Rights Reserved)" in text,
            "links_cc0_spdx": "https://spdx.org/licenses/CC0-1.0.html" in raw,
            "author_notification_requested": "Please keep the dataset creators informed of any plans to use the dataset." in text,
            "consultation_strongly_encouraged": "Consultation with the original investigators is strongly encouraged." in text,
            "calls_for_proper_acknowledgement": "should include proper acknowledgement" in text,
            "links_exact_package_metadata": ("https://search.dataone.org/#view/" + EML) in raw,
            "links_unversioned_author_csv": DAILY in raw,
        }
    if key == "H62-EDI-POLICY":
        return {
            "policy_display_updated": "2026-04-01" if "Updated 1 April 2026" in text else None,
            "supports_package_data_access_controls": "supports access control to data when justified by the data provider" in text,
            "access_control_must_be_stated_in_package_metadata": "Such access control must be clearly specified in the data package metadata" in text,
            "restricted_data_not_shared_to_dataone": "not publicly accessible) will not be shared with DataONE" in text,
            "follows_depositor_rights_from_metadata": "intellectual rights defined by the data provider as found in the data package metadata" in text,
            "describes_default_cc0_and_etiquette": "CC0 1.0 \"No Rights Reserved\". It is considered professional etiquette" in text,
        }
    return {
        "body_contains_package_id": PACKAGE in text,
        "body_contains_hf003_title_phrase": "Phenology of Woody Species" in text,
        "links_edi_data_policy": "https://edirepository.org/about/edi-policy#data-policy" in raw,
    }


def fetch(key):
    method, url, accept = SOURCES[key]
    row = {"method": method, "url": url, "redirect_followed": False,
           "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    req = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S literature audit", "Accept": accept})
    try:
        with build_opener(WithoutRedirects()).open(req, timeout=10) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "HEAD":
                row["headers"] = {name: response.headers.get(name) for name in (
                    "Content-Length", "Last-Modified", "ETag", "Content-Disposition", "Link",
                )}
            else:
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "metadata exceeded response byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError, ElementTree.ParseError) as error:
                        row["projection_error"] = str(error)
    except HTTPError as error:
        row.update(status=error.code, location=error.headers.get("Location"), server=error.headers.get("Server"))
        error.close()
    except (URLError, OSError) as error:
        row.update(status=None, error=str(error))
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
