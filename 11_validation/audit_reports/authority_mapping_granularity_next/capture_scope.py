"""Retrieve official classification references and record only selected cells."""

import hashlib
import io
import json
import re
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


ABS = "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/"
URLS = {
    "crosswalk": ABS + "anzsrc2020for_ford_correspondence.xlsx",
    "current_for": ABS + "anzsrc2020_for.xlsx",
    "oecd_pdf": ("https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/"
                 "frascati-manual-2015_g1g57dcb/9789264239012-en.pdf"),
    "oecd_publication": "https://www.oecd.org/en/publications/frascati-manual-2015_9789264239012-en.html",
}
SCOPE = {
    "crosswalk": {
        "Contents": ("A3", "B10"),
        "Table 1": ("B8", "D8", "E8", "F8", "B53", "F54", "D57", "D64", "D65", "B71", "D71", "E71", "D72", "D79"),
    },
    "current_for": {
        "Contents": ("A4",),
        "Table 3": ("B1034", "C1034", "C1040", "D1040", "B1050", "C1050", "C1051", "D1051"),
        "Table 4": ("D128", "D130"),
    },
}


def fetch(item):
    key, url = item
    started = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S scoped authority review"})
    try:
        with urllib.request.urlopen(request, timeout=16) as response:
            raw = response.read()
            result = {
                "url": url,
                "effective_url": response.url,
                "retrieved_at": started,
                "http_status": response.status,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
        if key in SCOPE:
            workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
            result["anchors"] = {
                f"{sheet}!{cell}": workbook[sheet][cell].value
                for sheet, cells in SCOPE[key].items()
                for cell in cells
            }
        if key == "oecd_pdf":
            text = subprocess.run(
                ["pdftotext", "-f", "61", "-l", "61", "-layout", "-", "-"],
                input=raw, capture_output=True, check=True,
            ).stdout.decode()
            result["anchors"] = {
                "pdf_page": 61,
                "table": re.search(r"Table 2\.2\. Fields of R&D classification", text)[0],
                "1.5": re.search(r"1\.5 Earth and related environmental sciences", text)[0],
                "1.6": re.search(r"1\.6 Biological sciences", text)[0],
            }
        return key, result
    except urllib.error.HTTPError as error:
        return key, {"url": url, "retrieved_at": started, "http_status": error.code, "message": error.reason}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        resolved = dict(pool.map(fetch, URLS.items()))
    print(json.dumps(resolved, ensure_ascii=False, indent=2))
