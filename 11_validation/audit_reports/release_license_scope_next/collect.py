"""Fetch the three legal texts used to review release-rights scope."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import re
from urllib.request import Request, urlopen


SOURCES = {
    "CC-BY-4.0": (
        "https://creativecommons.org/licenses/by/4.0/legalcode.en",
        ("reproduce and Share the Licensed Material", "indicate if You modified the Licensed Material"),
    ),
    "CC-BY-NC-4.0": (
        "https://creativecommons.org/licenses/by-nc/4.0/legalcode.en",
        ("primarily intended for or directed towards commercial advantage or monetary compensation",
         "NonCommercial purposes only"),
    ),
    "CC0-1.0": (
        "https://creativecommons.org/publicdomain/zero/1.0/legalcode.en",
        ("Copyright and Related Rights", "No trademark or patent rights held by Affirmer are waived"),
    ),
}


def get(item):
    license_id, (url, anchors) = item
    with urlopen(Request(url, headers={"User-Agent": "LifeScience-AI4S public license evidence"}), timeout=25) as response:
        data = response.read(400_001)
        if len(data) > 400_000 or response.geturl() != url or response.status != 200:
            raise ValueError(f"Unexpected response for {url}")
        digest = sha256(data).hexdigest()
        text = " ".join(unescape(re.sub(r"<[^>]+>", " ", data.decode())).split())
        if any(anchor.casefold() not in text.casefold() for anchor in anchors):
            raise ValueError(f"Original legal terms changed for {license_id}")
        return license_id, {"url": url, "status": response.status, "bytes": len(data), "sha256": digest,
                            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "anchors": list(anchors)}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        print(json.dumps(dict(pool.map(get, SOURCES.items())), indent=2))
