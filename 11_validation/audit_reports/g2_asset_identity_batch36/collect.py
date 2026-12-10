"""Read fixed NHS QOF catalogue pages; do not follow redirects or read attachments."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "07cb124ce765d277cece1598f916a35cef514774"
NHS = "https://digital.nhs.uk"
SERIES = NHS + "/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data"
FILES = "https://files.digital.nhs.uk/"
SOURCES = {
    "QOF_PRIOR_EDITION": ("GET", SERIES + "/2022-23"),
    "QOF_CURRENT_EDITION": ("GET", SERIES + "/2023-24"),
    "QOF_LATER_EDITION": ("GET", SERIES + "/2024-25"),
    "QOF_2023_TECHNICAL_ANNEX": ("GET", SERIES + "/2023-24/technical-annex"),
    "QOF_2023_QUALITY_ANNEX": ("GET", SERIES + "/2023-24/data-quality-annex"),
    "QOF_2022_NAT_REG": ("HEAD", FILES + "15/54AB27/qof-2223-nat-reg-ach-prev-pca.xlsx"),
    "QOF_2023_NAT_REG_V11": ("HEAD", FILES + "36/E555DE/qof-2324-nat-reg-ach-prev-pca-v1.1.xlsx"),
    "QOF_2023_CARDIO_PRACTICE_V11": ("HEAD", FILES + "5F/AD0EB1/qof-2324-prev-ach-pca-cv-prac-v1.1.xlsx"),
    "QOF_2023_ACHIEVEMENT_ONLY": ("HEAD", FILES + "A5/B7B819/qof-2324-prac-dom-ach.xlsx"),
    "QOF_2024_NAT_REG": ("HEAD", FILES + "53/9DC070/qof-2425-nat-reg-ach-prev-pca.xlsx"),
}
PUBLISHERS = {
    "QOF_PRIOR_EDITION": ("QOF_2022_NAT_REG",),
    "QOF_CURRENT_EDITION": ("QOF_2023_NAT_REG_V11", "QOF_2023_CARDIO_PRACTICE_V11", "QOF_2023_ACHIEVEMENT_ONLY"),
    "QOF_LATER_EDITION": ("QOF_2024_NAT_REG",),
}
ANCHORS = {
    "QOF_PRIOR_EDITION": {"publication_date": "7 Sep 2023"},
    "QOF_CURRENT_EDITION": {
        "publication_date": "29 Aug 2024",
        "notice_heading": "Indicator description correction",
        "note_scope": "The description for indicator CHOL001 has been corrected in the column headers of the national/regional and practice-level Prevalence, achievement and personalised care adjustments .xlsx files.",
        "notice_date": "3 September 2024 13:00 PM",
    },
    "QOF_LATER_EDITION": {"publication_date": "28 Aug 2025"},
    "QOF_2023_TECHNICAL_ANNEX": {
        "denominator_timing": "uses GP practice list sizes on 1 April immediately following the reporting year end (31 March)",
        "denominator_for_recorded_prevalence": "these list sizes are used as the basis for the calculation of raw clinical prevalence",
        "list_size_age_group": "Prevalence for these indicator groups is calculated using a sub-set of the patient list size relating to the equivalent age group.",
    },
    "QOF_2023_QUALITY_ANNEX": {
        "indicator_changes_hinder_comparison": "Individual QOF indicators and/or the business rules associated with them can change from year to year.",
        "register_noncomparability": "Clinical codes used to define the learning disabilities register changed meaning the register (and associated recorded disease prevalence) is not comparable with previous years.",
        "register_id_migration": "The indicator ID has changed from LD003 to LD004 as a result, although the description remains the same.",
    },
}
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
MAX_PAGE_BYTES = 500_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class CataloguePage(HTMLParser):
    def __init__(self, body, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.t = []
        self.current_link = None
        self.link_text = []
        self.links = {}
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current_link = dict(attrs).get("href")
            self.link_text = []

    def handle_endtag(self, tag):
        if tag == "a" and self.current_link:
            self.links[urljoin(self.url, self.current_link)] = " ".join(" ".join(self.link_text).split())
            self.current_link = None

    def handle_data(self, data):
        self.t.append(data)
        if self.current_link:
            self.link_text.append(data)


def extract(key, body, url):
    page = CataloguePage(body, url)
    text = " ".join(" ".join(page.t).split())
    text = re.sub(r"\b1\s+st\s+April\b", "1 April", text)
    evidence = {
        "anchors": {name: phrase in text for name, phrase in ANCHORS[key].items()},
    }
    if key in PUBLISHERS:
        evidence["selected_resource_cards"] = {
            source_id: {"url": SOURCES[source_id][1], "title": page.links.get(SOURCES[source_id][1])}
            for source_id in PUBLISHERS[key]
        }
    if key == "QOF_CURRENT_EDITION":
        corrected_filenames = re.compile(r"/qof-2324-(?:nat-reg-ach-prev-pca|prev-ach-pca-cv-prac)(?:-v[0-9.]+)?\.xlsx$")
        evidence["displayed_links_matching_corrected_file_stems"] = sorted(
            link for link in page.links if corrected_filenames.search(link))
    return evidence


def fetch(item):
    key, (method, url) = item
    opener = build_opener(NoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = opener.open(request, timeout=16)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "effective_url": response.geturl(),
            "status": response.code, "headers": {name: response.headers.get(name) for name in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != "text/html":
                raise ValueError(f"Unexpected catalogue content type: {key}")
            body = response.read(MAX_PAGE_BYTES + 1)
            if len(body) > MAX_PAGE_BYTES:
                raise ValueError(f"Catalogue response exceeds size bound: {key}")
            row.update({
                "catalogue_body_bytes": len(body), "catalogue_body_sha256": sha256(body).hexdigest(),
                "observed": extract(key, body, response.geturl()),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirects_followed": False,
        "workbook_body_requests": 0,
        "sources": results,
    }, ensure_ascii=False, indent=2))
