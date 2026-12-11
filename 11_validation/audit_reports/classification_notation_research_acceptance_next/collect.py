"""Capture official notation and identifier documentation, without data archives."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


SOURCES = {
    "MARC-084": ("https://www.loc.gov/marc/classification/cd084.html", (
        "October 2008", "$a - Classification scheme code (NR)", "$c - Edition identifier (NR)",
        "Includes the edition that contains the classification number(s) and term(s) in the record.")),
    "MARC-153": ("https://www.loc.gov/marc/classification/cd153.html", (
        "October 2008", "$a - Classification number--single number or beginning number of span (R)",
        "$e - Classification number hierarchy--single number or beginning number of span (R)",
        "$h - Caption hierarchy (R)", "$z - Table identification (R)",
        "Single classification number or span from a schedule or number(s) from a table")),
    "MARC-685": ("https://www.loc.gov/marc/classification/cd685.html", (
        "June 2021", "3 - Reused after being vacated", "0 - Relocation", "2 - Discontinuation", "3 - Expansion",
        "$a - New number-single number or beginning number of span (R)",
        "$b - Previous number-single number or beginning number of span (R)",
        "$d - Date of implementation at authoritative agency (NR)", "$2 - Edition number (R)")),
    "NCBI-DUMP": ("https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt", (
        "tax_id -- node id in GenBank taxonomy database", "parent tax_id -- parent node id in GenBank taxonomy database",
        "tax_id -- deleted node id", "old_tax_id -- id of nodes which has been merged", "new_tax_id -- id of nodes which is result of merging")),
}


def verify_anchors(payload, anchors):
    visible = " ".join(unescape(re.sub(r"<[^>]+>", " ", payload.decode())).split())
    return all(anchor in visible for anchor in anchors)


def collect(item, cache):
    key, (url, anchors) = item
    req = Request(url, headers={"User-Agent": "LifeScience-AI4S classification notation research"})
    with urlopen(req, timeout=20) as handle:
        body = handle.read(100_001)
        if handle.url != url or handle.status != 200 or len(body) > 100_000 or not verify_anchors(body, anchors):
            raise ValueError(f"Unexpected response or original text for {key}")
        if cache:
            (cache / key).write_bytes(body)
        return key, dict(url=url, status=handle.status, bytes=len(body), sha256=sha256(body).hexdigest(),
                         retrieved_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), anchors=list(anchors))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="existing directory for the public documents")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        print(json.dumps(dict(pool.map(lambda item: collect(item, args.cache), SOURCES.items())), indent=2))
