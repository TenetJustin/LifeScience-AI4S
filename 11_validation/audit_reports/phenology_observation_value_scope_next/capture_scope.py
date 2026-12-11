"""Collect only publisher dictionary clauses and exact-revision route diagnostics."""

import hashlib
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import quote, urlencode
from zoneinfo import ZoneInfo


EML = "https://pasta.lternet.edu/package/metadata/eml/knb-lter-hfr/3/37"
ENCODED = quote(EML, safe="")
URLS = {
    "harvard_dictionary": "https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003",
    "edi_eml": EML,
    "edi_registered_package": "https://pasta.lternet.edu/package/eml/knb-lter-hfr/3/37",
    "dataone_exact_object": "https://cn.dataone.org/cn/v2/object/" + ENCODED,
    "dataone_exact_index": "https://cn.dataone.org/cn/v2/query/solr/?" + urlencode({
        "q": f'id:"{EML}"', "fl": "id,formatId", "rows": 1, "wt": "json",
    }),
}
TABLE_FIELDS = {
    "hf003-02": {"date", "doy"},
    "hf003-03": {"date", "doy", "tree_id", "fbud", "fopn", "fpst", "tip"},
    "hf003-04": {"date", "doy", "tree_id", "fopn", "fpst"},
    "hf003-05": {"fbb_doy", "fopn_doy"},
    "hf003-06": {"fbb_doy", "fopn_doy"},
}


class PublisherPage(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.hidden = None
        self.text = []
        self.tables = {}
        self.links = []
        self.current = None
        self.feed(raw.decode("utf-8", errors="replace"))

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = tag
        if tag == "a":
            self.links.append(dict(attrs).get("href", ""))

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None

    def handle_data(self, fragment):
        if self.hidden is not None:
            return
        value = " ".join(fragment.split())
        if not value:
            return
        self.text.append(value)
        section = re.fullmatch(r"(hf003-\d{2}): (.+)", value)
        if section:
            self.current = section[1]
            if self.current in TABLE_FIELDS:
                self.tables[self.current] = {"scope": section[2], "fields": {}}
            return
        if self.current not in TABLE_FIELDS:
            return
        field, delimiter, definition = value.partition(": ")
        if delimiter and field in TABLE_FIELDS[self.current]:
            self.tables[self.current]["fields"][field] = "individual identifier field present" if field == "tree_id" else definition


def extract(raw):
    page = PublisherPage(raw)
    text = " ".join(page.text)
    active_links = [link for link in page.links if link.endswith(EML)]
    return {
        "matched_detailed_metadata_links": active_links,
        "visible_title_present": "Phenology of Woody Species at Harvard Forest since 1990" in text,
        "dictionary_tables": page.tables,
        "phase_timing_context": {
            "leaf_estimation_clause": bool(re.search(
                r"leaves are functional but still developing rapidly during this period, which permits better "
                r"estimation of a date between observations", text,
            )),
            "reproductive_conditional_clause": bool(re.search(
                r"Flowering and fruit development are also recorded if they occurred during the observation period", text,
            )),
            "tip_zero_local_clause": "tip: leaf tip growth 0: no mention, no growth" in text,
        },
    }


def fetch(item):
    key, url = item
    started = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S observation metadata"})
    try:
        with urllib.request.urlopen(request, timeout=14) as response:
            result = {"url": url, "effective_url": response.url, "http_status": response.status, "retrieved_at": started}
            if key == "harvard_dictionary":
                raw = response.read()
                result.update({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "anchors": extract(raw)})
            else:
                result["body_read"] = False
        return key, result
    except urllib.error.HTTPError as error:
        return key, {"url": url, "http_status": error.code, "retrieved_at": started, "access_reason": error.reason}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        result = dict(pool.map(fetch, URLS.items()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
