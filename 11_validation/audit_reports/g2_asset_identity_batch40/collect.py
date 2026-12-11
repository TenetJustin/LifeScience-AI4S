"""Read official Global Surface Water catalogues and unfollowed metadata HEADs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "6e311a712dc98ae163c56b5e1f15ceda26a44e16"
OFFICIAL = "https://global-surface-water.appspot.com/download"
EE = "https://earthengine.googleapis.com/v1/"
LEGACY = "JRC/GSW1_4/YearlyHistory"
UPDATE = "projects/global-surface-water/assets/GSW1_5/"
REVISED = UPDATE + "YearlyHistory_2016_2021"
EXTENDED = UPDATE + "YearlyHistory_2022_2024"
SOURCES = {
    "JRC_RELEASE_CATALOGUE": ("GET", OFFICIAL, "text/html"),
    "GEE_LEGACY_YEARLY_CATALOGUE": ("GET", "https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory", "text/html"),
    "CROSSREF_2016_ARTICLE": ("GET", "https://api.crossref.org/works/10.1038/nature20584", "application/json"),
    "JRC_2021_GUIDE_HEAD": ("HEAD", "https://storage.googleapis.com/global-surface-water/downloads_ancillary/DataUsersGuidev2021.pdf", None),
    "JRC_2024_GUIDE_HEAD": ("HEAD", "https://storage.googleapis.com/water-world/downloads_ancillary/DataUsersGuidev2024_v.5.pdf", None),
    "GEE_LEGACY_ASSET_HEAD": ("HEAD", EE + "projects/earthengine-public/assets/" + LEGACY, None),
    "GEE_REVISED_ASSET_HEAD": ("HEAD", EE + REVISED, None),
    "GEE_EXTENSION_ASSET_HEAD": ("HEAD", EE + EXTENDED, None),
}
TERMS = {
    "available_without_usage_restrictions": "produced under the Copernicus Programme and is provided free of charge, without restriction of use.",
    "dataset_and_paper_credit": "must include proper acknowledgement, including citing datasets and the journal article",
}
ANCHORS = {
    "JRC_RELEASE_CATALOGUE": {
        **TERMS,
        "published_map_credit": "'Source: EC JRC/Google'",
        "old_family_deprecated": "V1.5 (V1.4 is deprecated)",
        "web_catalogue_updated": "Last updated: 15-10-2026",
        "old_yearly_output": LEGACY,
        "reprocessed_yearly_output": REVISED,
        "new_yearly_output": EXTENDED,
        "long_term_occurrence_asset": UPDATE + "Occurrence",
        "long_term_coverage": "Long-term summary products—such as Occurrence, Recurrence, and Transitions—synthesize the entire time series from 1984 to 2024.",
        "new_monthly_and_yearly_time_series": "the Seasonality, Monthly History, and Yearly History assets only cover the 2022–2024 period",
        "production_years_recomputed": "We have entirely recomputed the Seasonality layers from 2016 to 2021 (still based on Landsat Collection 1) to correct a known issue",
        "yearly_history_recomputed": "changes in the 2016-2021 Seasonality assets are now reflected into the YearlyHistory_2016_2021",
        "extension_source_separate": "New assets are available for the extended period 2022-2024 derived from Landsat Collection 2",
        "still_open_recurrence_issue": "An issue has been identified in the Monthly Recurrence in v1.4 (2021) and v1.5 (2024) layer, which can lower the long-term monthly values where observations are sparse.",
        "historical_paper_validated_version": "The 1984-2015 asset (green) is the version of record of the 2016 Nature publication",
        "later_versions_not_subject_to_earlier_validation": "They were produced with equivalent care but were not subjected to the validation applied to the original dataset",
    },
    "GEE_LEGACY_YEARLY_CATALOGUE": {
        **TERMS,
        "published_map_credit": "'Source: EC JRC/Google'",
        "old_yearly_output": LEGACY,
        "old_source_coverage": "acquired between 16 March 1984 and 31 December 2021.",
        "data_level": "classification of the seasonality of water based on the occurrence values detected throughout the year.",
    },
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location")
MAX_CATALOGUE_BYTES = 500_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PublicNotes(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.hrefs = []
        self.feed(raw.decode("utf-8"))

    def handle_data(self, data):
        self.text.append(data)

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.hrefs.append(href.strip())


def extract(key, raw, media_type):
    if media_type == "application/json":
        paper = json.loads(raw)["message"]
        return {field: paper.get(field) for field in ("DOI", "type", "title", "published")}
    page = PublicNotes(raw)
    text = " ".join(" ".join(page.text).split())
    result = {"anchors": {name: value in text for name, value in ANCHORS[key].items()}}
    if key == "JRC_RELEASE_CATALOGUE":
        result["published_latest_guide_link"] = SOURCES["JRC_2024_GUIDE_HEAD"][1] in page.hrefs
    return result


def fetch(item):
    key, (method, url, expected) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        item = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {name: response.headers.get(name) for name in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != expected:
                raise ValueError(f"Unexpected catalogue type: {key}")
            body = response.read(MAX_CATALOGUE_BYTES + 1)
            if len(body) > MAX_CATALOGUE_BYTES:
                raise ValueError(f"Catalogue size exceeds bound for {key}")
            item.update({
                "metadata_sha256": sha256(body).hexdigest(), "metadata_bytes": len(body),
                "observed": extract(key, body, expected),
            })
    return item


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--initial-crossref-response", type=Path, required=True)
    cache = cli.parse_args().initial_crossref_response.read_bytes()
    prior_observed = extract("CROSSREF_2016_ARTICLE", cache, "application/json")
    if prior_observed["DOI"] != "10.1038/nature20584":
        raise ValueError("Initial response concerns a different DOI")
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "science_file_or_guide_body_requests": 0,
        "initial_crossref_success": {
            "url": SOURCES["CROSSREF_2016_ARTICLE"][1], "method": "GET", "status": 200,
            "metadata_sha256": sha256(cache).hexdigest(), "metadata_bytes": len(cache),
            "observed": prior_observed,
        },
        "sources": rows,
    }, ensure_ascii=False, indent=2))
