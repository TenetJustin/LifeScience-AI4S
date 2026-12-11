"""Read the exact NHS publication, policy and catalogue pages; only HEAD files."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

BASELINE = "3a14f5548af42c9dff40655c688a22359dc72e5e"
NHS = "https://digital.nhs.uk"
FILES = "https://files.digital.nhs.uk/"
SOURCES = {
    "NHS_EDITION": ("GET", NHS + "/data-and-information/publications/statistical/cancer-registration-statistics/england-2022"),
    "NHS_DASHBOARD_PAGE": ("GET", NHS + "/ndrs/data/data-outputs/cancer-data-hub/cancer-registration-statistics"),
    "NHS_TERMS": ("GET", NHS + "/about-nhs-digital/terms-and-conditions"),
    "NHS_CURRENT_ZIP": ("HEAD", FILES + "44/127F60/Cancer_registration_data_tables_updated_June2025.zip"),
    "NHS_HISTORICAL_ODS_ZIP": ("HEAD", FILES + "ED/018956/cancer_registrations_2022_OpenDocument_spreadsheet_update.zip"),
    "NHS_HISTORICAL_CSV_ZIP": ("HEAD", FILES + "37/B19FB1/cancer_registrations_2022_machine_readable_datafiles_update.zip"),
    "NHS_HISTORICAL_METADATA_ZIP": ("HEAD", FILES + "DB/C4A2B5/Cancer_registrations_2022_metadata_update.zip"),
    "NHS_APPENDIX_ODS": ("HEAD", FILES + "AA/084F46/Appendix_A_cancer_registrations_2022.ods"),
}
ANCHORS = {
    "NHS_EDITION": {
        "original_publication": "17 Oct 2024",
        "denominator_notice": "A coding error has resulted in incorrect populations being used as a denominator for age-specific rates for sub-national estimates. This has affected Tables 1 to 4.",
        "corrected_geographic_rate_scope": "the age-specific rates for Government office regions, Cancer alliances, and Integrated care boards have been updated to the correct values",
        "denominator_notice_date": "12 November 2024 12:25 PM",
        "census_restatement_count_and_rate": "Incidence counts and rates have been re-stated for cancers diagnosed between 2012 to 2022, reflecting the updated populations available using the 2021 census",
        "rebased_download_scope": "The data downloads for Cancer Registrations (Incidence) now contain counts and age-standardised rates for England only.",
        "dashboard_scope": "The interactive dashboard contains counts, age-specific, non-standardised and age-standardised rates for England and sub-national geographies",
        "census_restatement_notice_date": "5 June 2025 11:00 AM",
    },
    "NHS_DASHBOARD_PAGE": {
        "dashboard_dynamic_coverage": "for any year(s) between 2001 and 2023",
        "dashboard_subnational_coverage": "English regions, Cancer alliances and Integrated care boards, 2013 to 2022",
        "incidence_rate_definition": "A cancer incidence rate is the number of new cancer registrations made in a year within a population. The rate is expressed per 100,000 population.",
        "age_standardisation": "Age-standardised rates are a weighted average of the age-specific cancer rates.",
    },
    "NHS_TERMS": {
        "current_ogl": "under the current version of the Open Government Licence ('OGL')",
        "general_licence_exceptions": "except where specified, either in these terms and conditions, elsewhere on this website or in the OGL terms",
        "commercial_if_conditions_followed": "using it for any purpose, including commercially, provided you follow these terms and conditions and the terms of the OGL",
        "third_party_exception": "information owned by third parties which we are not authorised to licence on to you",
        "different_licence_exception": "any information which is marked as being under a different licence, or not for release",
        "credit_unmodified": "Information from NHS England, licenced under the current version of the Open Government Licence",
        "credit_adapted": "Contains information from NHS England, licenced under the current version of the Open Government Licence",
    },
}
HEADERS = ("Content-Type", "Content-Length", "Content-Disposition", "ETag", "Last-Modified")
MAX_PAGE_BYTES = 900_000


def normalise(words):
    return " ".join(" ".join(words).split())


class PublicationHTML(HTMLParser):
    def __init__(self, body, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.text = []
        self.visible_links = {}
        self.license_urls = []
        self.current_link = None
        self.link_words = []
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and attributes.get("href"):
            self.current_link = urljoin(self.url, attributes["href"].strip())
            self.link_words = []
        if tag == "meta" and attributes.get("itemprop") == "license":
            self.license_urls.append(attributes.get("content"))

    def handle_endtag(self, tag):
        if tag == "a" and self.current_link:
            self.visible_links[self.current_link] = normalise(self.link_words)
            self.current_link = None

    def handle_data(self, data):
        self.text.append(data)
        if self.current_link:
            self.link_words.append(data)


def extract(key, body, url):
    page = PublicationHTML(body, url)
    text = normalise(page.text)
    evidence = {"anchor_present": {name: phrase in text for name, phrase in ANCHORS[key].items()}}
    if key == "NHS_EDITION":
        evidence["licence_metadata"] = page.license_urls
        evidence["selected_release_links"] = {
            source_id: {"url": target, "official_card": page.visible_links[target]}
            for source_id, (_, target) in SOURCES.items() if target in page.visible_links
        }
    return evidence


def fetch(item):
    key, (method, url) = item
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = urlopen(request, timeout=20)
    except HTTPError as error:
        response = error
    with response:
        effective_url = response.geturl()
        row = {
            "id": key,
            "method": method,
            "url": url,
            "effective_url": effective_url,
            "status": response.code,
            "headers": {header: response.headers.get(header) for header in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if urlsplit(effective_url).hostname != urlsplit(NHS).hostname or response.headers.get_content_type() != "text/html":
                raise ValueError(f"Unexpected catalogue response for {key}")
            content = response.read(MAX_PAGE_BYTES + 1)
            if len(content) > MAX_PAGE_BYTES:
                raise ValueError(f"Catalogue page exceeds receipt limit for {key}")
            row.update({
                "catalogue_bytes": len(content),
                "catalogue_sha256": sha256(content).hexdigest(),
                "observed": extract(key, content, effective_url),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=5) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "authenticated_requests": 0,
        "research_payload_requests": 0,
        "sources": records,
    }, ensure_ascii=False, indent=2))
