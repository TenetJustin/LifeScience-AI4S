"""Recheck registered Phase 05 reference URLs without changing the historical receipts."""

import argparse
import concurrent.futures
import datetime
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

from verify_specialist import EVIDENCE, read_table


def check(target):
    request = urllib.request.Request(target["url"], headers={"User-Agent": "LifeScience-AI4S evidence review"})
    receipt = {**target, "retrieved_at": datetime.datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")}
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            data = response.read(15_000_001)
            if len(data) == 15_000_001:
                raise ValueError("Source exceeds the 15 MB receipt limit")
            receipt.update(status_code=response.status, effective_url=response.geturl(),
                           bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            content_type = response.headers.get_content_type()
        if content_type == "application/pdf" or data.startswith(b"%PDF"):
            plain = subprocess.run(["pdftotext", "-layout", "-", "-"], input=data, capture_output=True,
                                   check=True, timeout=10).stdout.decode(errors="replace")
        else:
            content = data.decode(errors="replace")
            content = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", content, flags=re.I | re.S)
            plain = unescape(re.sub(r"<[^>]*>", " ", content))
        plain = " ".join(plain.split())
        match = re.search(re.escape(target["locator"]), plain, re.I)
        if match:
            receipt.update(status="located", nearby_text=plain[max(0, match.start() - 24):match.end() + 54])
        else:
            receipt.update(status="locator_not_found")
    except urllib.error.HTTPError as error:
        receipt.update(status="request_failed", status_code=error.code, reason=str(error))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(status="request_failed", reason=f"{type(error).__name__}: {error}")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new file for the current source observations")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a new path to preserve the earlier receipt set")
    targets = read_table(EVIDENCE / "locators.tsv", "\t")
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        checked = list(pool.map(check, targets))
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump({"sources": checked}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
