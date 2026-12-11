"""Capture exact publisher anchors for two FORD labels and a macro FoR counterexample."""

import hashlib
import io
import json
import re
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


ABS = "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/"
SOURCES = {
    "abs_crosswalk": ABS + "anzsrc2020for_ford_correspondence.xlsx",
    "abs_current_for": ABS + "anzsrc2020_for.xlsx",
    "oecd_2015": (
        "https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/"
        "frascati-manual-2015_g1g57dcb/9789264239012-en.pdf"
    ),
}
SCOPES = {
    "abs_crosswalk": {"Contents": ("A3", "C7"), "Table 1": ("B162", "B168", "B223", "F225", "B255", "E258")},
    "abs_current_for": {
        "Contents": ("A4",),
        "Table 3": ("B1242", "C1242", "C1250", "D1250", "B1277", "C1277", "C1285", "D1285"),
    },
}


def workbooks(key, raw):
    workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        scope = SCOPES[key]
        out = {
            f"{sheet}!{cell}": workbook[sheet][cell].value
            for sheet, cells in scope.items() for cell in cells
        }
        if key == "abs_crosswalk":
            rows = workbook["Table 1"]
            out["anchored_field_cells"] = {
                anchor: [f"E{row}" for row in indices if rows[f"E{row}"].value is not None]
                for anchor, indices in (("B162", range(162, 167)), ("B168", range(168, 177)))
            }
        return out
    finally:
        workbook.close()


def oecd_table(raw):
    text = subprocess.run(
        ["pdftotext", "-f", "61", "-l", "61", "-layout", "-", "-"], input=raw, capture_output=True, check=True,
    ).stdout.decode()
    return {
        "table": re.search(r"Table 2\.2\. Fields of R&D classification", text)[0],
        "pdf_page": 61,
        "printed_page": int(re.search(r"^\s*(59)\s*$", text, re.M)[1]),
        "edition_marker": "Frascati Manual 2015" if "Frascati Manual 2015" in text else None,
        "labels": {
            code: re.search(r"\b" + re.escape(code) + r"[ ]+([^\n]+)$", text, re.M)[1].strip()
            for code in ("3.5", "4.1", "5.4", "5.7")
        },
    }


def fetch(item):
    key, url = item
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S authority endpoints review"})
    with urllib.request.urlopen(request, timeout=16) as response:
        raw = response.read()
        return key, {
            "url": url,
            "effective_url": response.url,
            "http_status": response.status,
            "retrieved_at": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "anchors": workbooks(key, raw) if key in SCOPES else oecd_table(raw),
        }


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        result = dict(pool.map(fetch, SOURCES.items()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
