"""Read Defra publication metadata and unfollowed attachment headers only."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "8c36807a0e40f68a2c81b5d6d4cbb816a151fbec"
GOV = "https://www.gov.uk"
API = GOV + "/api/content"
VOLUME = "/government/statistics/agriculture-in-the-united-kingdom-"
SERIES = "/government/statistical-data-sets/agriculture-in-the-united-kingdom"
FILES = "https://assets.publishing.service.gov.uk/media/"
SOURCES = {
    "DEFRA_2024_VOLUME": ("GET", API + VOLUME + "2024", "application/json"),
    "DEFRA_2025_VOLUME": ("GET", API + VOLUME + "2025", "application/json"),
    "DEFRA_2024_CROPS": ("GET", API + VOLUME + "2024/chapter-7-crops", "application/json"),
    "DEFRA_2025_CROPS": ("GET", API + VOLUME + "2025/chapter-7-crops", "application/json"),
    "DEFRA_2025_LIVESTOCK": ("GET", API + VOLUME + "2025/chapter-8-livestock", "application/json"),
    "DEFRA_2024_PUBLIC": ("GET", GOV + VOLUME + "2024", "text/html"),
    "DEFRA_2025_PUBLIC": ("GET", GOV + VOLUME + "2025", "text/html"),
    "DEFRA_SERIES_OLD_HEAD": ("HEAD", GOV + SERIES, None),
    "DEFRA_ROLLING_CATALOGUE": ("GET", GOV + SERIES + "-data-sets", "text/html"),
    "GOV_TERMS": ("GET", GOV + "/help/terms-conditions", "text/html"),
    "OGL_DIRECT": ("HEAD", "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/", None),
    "CROPS_2024_LISTED_HEAD": ("HEAD", FILES + "684bfdc1928e5ebb68e3f95b/AUK-chapter7-20250710.ods", None),
    "CROPS_2025_LISTED_HEAD": ("HEAD", FILES + "6a3d141feaee00074150f4db/AUK-chapter7-20260709.ods", None),
    "CROPS_CURRENT_TARGET_HEAD": ("HEAD", FILES + "6a462c34045e1108aaa5e974/AUK-chapter7-20260709.ods", None),
    "LIVESTOCK_2025_HEAD": ("HEAD", FILES + "6a994f51f5b35599aec19158/AUK-chapter8-20260709i.ods", None),
}
HEADERS = ("Content-Type", "Content-Length", "Last-Modified", "ETag", "Location", "Content-Disposition")
MAX_BYTES = 700_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PublicHTML(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.links = set()
        self.parts = []
        self.feed(raw)

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.links.add(href)

    def handle_data(self, data):
        self.parts.append(data)


def select_json(raw, key):
    gov = json.loads(raw)
    detail = gov["details"]
    fields = ("title", "content_id", "first_published_at", "public_updated_at", "base_path", "document_type")
    observed = {field: gov.get(field) for field in fields}
    if key.endswith("_VOLUME"):
        observed["recorded_update_notes"] = detail["change_history"]
        observed["selected_chapter_cards"] = [
            {k: item.get(k) for k in ("id", "title", "url")}
            for item in detail["attachments"] if item.get("title") in ("Chapter 7: Crops", "Chapter 8: Livestock")
        ]
    else:
        index = PublicHTML(detail["body"])
        observed["listed_ods_urls"] = sorted(link for link in index.links
                                            if link.startswith(FILES) and link.endswith(".ods"))
    return observed


def select_html(raw, key):
    parsed = PublicHTML(raw.decode("utf-8"))
    text = " ".join(" ".join(parsed.parts).split())
    if key == "DEFRA_ROLLING_CATALOGUE":
        return {
            "lists_current_crops_workbook": SOURCES["CROPS_CURRENT_TARGET_HEAD"][1] in parsed.links,
            "lists_current_livestock_workbook": SOURCES["LIVESTOCK_2025_HEAD"][1] in parsed.links,
            "records_2024_publication_datasets": "10 July 2025 Added datasets for 2024 publication." in text,
            "records_2025_publication_datasets": "9 July 2026 Added datasets for 2025 publication." in text,
            "september_correction_specifies_other_chapters": "Poultry data in Chapter 8 and 14 were revised" in text,
        }
    if key == "GOV_TERMS":
        return {
            "government_general_reuse_rule": "You can reproduce content published on GOV.UK under the OGL as long as you follow the licence’s conditions." in text,
        }
    return {
        "publisher_reports_general_ogl_with_exceptions": "All content is available under the Open Government Licence v3.0 , except where otherwise stated" in text,
        "publisher_licence_link": SOURCES["OGL_DIRECT"][1] in parsed.links,
    }


def fetch(item):
    key, (method, url, media) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=14)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != media:
                raise ValueError(f"Unexpected metadata representation: {key}")
            blob = response.read(MAX_BYTES + 1)
            if len(blob) > MAX_BYTES:
                raise ValueError(f"Metadata exceeds bound: {key}")
            row.update({
                "metadata_sha256": sha256(blob).hexdigest(),
                "metadata_bytes": len(blob),
                "observed": select_json(blob, key) if media == "application/json" else select_html(blob, key),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=7) as pool:
        rows = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "spreadsheet_body_requests": 0,
        "sources": rows,
    }, ensure_ascii=False, indent=2))
