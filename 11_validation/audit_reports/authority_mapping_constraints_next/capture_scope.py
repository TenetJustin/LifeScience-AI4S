"""Capture scoped official cells and replay the fixed normalizer in a temporary checkout."""

import gzip
import hashlib
import io
import json
import re
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e"
ABS = "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/"
URLS = {
    "crosswalk": ABS + "anzsrc2020for_ford_correspondence.xlsx",
    "current_for": ABS + "anzsrc2020_for.xlsx",
    "oecd_pdf": (
        "https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/"
        "frascati-manual-2015_g1g57dcb/9789264239012-en.pdf"
    ),
}
SCOPE = {
    "crosswalk": {
        "Contents": ("A3", "B10"),
        "Table 1": (
            "B8", "D8", "E8", "F8", "B53", "D63", "D65", "D69", "F53", "F54", "F56",
            "B71", "D71", "D79", "E71", "B168", "D175", "E169", "B255", "D256", "E255",
        ),
    },
    "current_for": {
        "Contents": ("A4",),
        "Table 3": ("B1029", "C1032", "D1032", "B1050", "C1051", "D1051", "B1478", "C1479", "D1479"),
    },
}
NORMALIZER = "09_scripts/normalizers/official_crosswalk.py"
CSV = "02_taxonomy/classification_mapping.csv"
AUDIT = "11_validation/audit_reports/phase_01_abs_crosswalk.json"
REGISTRY = "07_evidence/evidence_registry.json"
NORMALIZED = "01_research/classification_standards/normalized/nodes.jsonl"


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def fetch(item):
    key, url = item
    started = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S scope review"})
    with urllib.request.urlopen(request, timeout=18) as response:
        raw = response.read()
        receipt = {
            "url": url,
            "effective_url": response.url,
            "retrieved_at": started,
            "http_status": response.status,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    if key in SCOPE:
        workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            receipt["anchors"] = {
                f"{sheet}!{cell}": workbook[sheet][cell].value
                for sheet, cells in SCOPE[key].items() for cell in cells
            }
        finally:
            workbook.close()
    else:
        text = subprocess.run(
            ["pdftotext", "-f", "61", "-l", "61", "-layout", "-", "-"],
            input=raw, capture_output=True, check=True,
        ).stdout.decode()
        receipt["anchors"] = {
            "table": re.search(r"Table 2\.2\. Fields of R&D classification", text)[0],
            "pdf_page": 61,
        }
        for code in ("1.5", "1.6", "4.1", "5.7"):
            receipt["anchors"][code] = re.search(r"\b(" + re.escape(code) + r"[ ]+[^\n]+)$", text, re.M)[1].strip()
    return key, (raw, receipt)


def replay(crosswalk_raw):
    registry = fixed(REGISTRY)
    record = next(x for x in json.loads(registry)["evidence"] if x["id"] == "ANZSRC-FORD-XLSX")
    assert hashlib.sha256(crosswalk_raw).hexdigest() == record["source_sha256"]
    scratch_files = {
        NORMALIZER: fixed(NORMALIZER),
        CSV: fixed(CSV),
        AUDIT: fixed(AUDIT),
        REGISTRY: registry,
        NORMALIZED: gzip.decompress(fixed(NORMALIZED + ".gz")),
        record["path"]: crosswalk_raw,
    }
    with TemporaryDirectory(prefix="authority-constraint-") as scratch:
        path = Path(scratch)
        for relative, contents in scratch_files.items():
            target = path / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents)
        result = subprocess.run(
            ["python", "-B", NORMALIZER, "--check"], cwd=path, capture_output=True, text=True,
        )
        unchanged = all((path / relative).read_bytes() == contents for relative, contents in scratch_files.items())
    return {
        "command": f"python -B {NORMALIZER} --check",
        "exit_code": result.returncode,
        "output": json.loads(result.stdout) if result.returncode == 0 else result.stdout.strip(),
        "error": result.stderr.strip(),
        "scratch_input_unchanged": unchanged,
        "fixed_normalizer_sha256": hashlib.sha256(scratch_files[NORMALIZER]).hexdigest(),
    }


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=len(URLS)) as pool:
        captures = dict(pool.map(fetch, URLS.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "source_receipts": {key: receipt for key, (_, receipt) in captures.items()},
        "normalizer_replay": replay(captures["crosswalk"][0]),
    }, ensure_ascii=False, indent=2))
