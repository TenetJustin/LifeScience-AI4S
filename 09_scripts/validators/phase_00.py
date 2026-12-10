"""Run workspace, networking, and programmatic validation smoke tests."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "11_validation/audit_reports"
URLS = {
    "json_api": "https://webofscience.zendesk.com/api/v2/help_center/en-us/articles/27505726032017.json",
    "official_pdf": "https://one.oecd.org/document/DSTI/EAS/STP/NESTI(2006)19/FINAL/en/pdf",
    "domestic_html": "https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=4C13F521FD6ECB6E5EC026FCD779986E",
}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def validate_payload(kind, data):
    if kind == "json_api":
        article = json.loads(data)["article"]
        require(article["id"] == 27505726032017, "Unexpected article ID")
        require("Web of Science Subject Categories" in article["title"], "Wrong title")
    elif kind == "official_pdf":
        require(data.startswith(b"%PDF-"), "Wrong PDF signature")
    else:
        require(b"GB/T 13745-2009" in data, "Expected standard identifier missing")


def fetch(pair):
    kind, url = pair
    started_at = timestamp()
    with TemporaryDirectory(dir=AUDIT) as directory:
        body = Path(directory) / "body"
        proc = subprocess.run(
            ["curl", "-fsSL", "--max-time", "25", "--max-filesize", "4000000",
             "-o", str(body), "-w", "%{http_code}", url], capture_output=True, text=True,
        )
        data = body.read_bytes() if body.exists() else b""
        response = {"url": url, "started_at": started_at, "finished_at": timestamp(),
                    "http_status": proc.stdout, "curl_exit": proc.returncode,
                    "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest() if data else None}
        try:
            require(proc.returncode == 0 and proc.stdout == "200", proc.stderr.strip())
            validate_payload(kind, data)
            response["result"] = "pass"
        except (ValueError, KeyError) as error:
            response.update(result="fail", detail=str(error))
    return kind, response


def timestamp():
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="milliseconds")


def main():
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(fetch, URLS.items()))
    with TemporaryDirectory(dir=AUDIT) as directory:
        base = Path(directory)
        path = base / "nested/input.json"
        path.parent.mkdir()
        data = '{"sample":"生命科学","count":2}'.encode()
        path.write_bytes(data)
        original = hashlib.sha256(path.read_bytes()).hexdigest()
        renamed = path.rename(base / "renamed.json")
        require(original == hashlib.sha256(renamed.read_bytes()).hexdigest(), "Rename changed bytes")
        require(json.loads(renamed.read_bytes())["sample"] == "生命科学", "UTF-8 round-trip failed")
        renamed.unlink()
        require(not renamed.exists(), "Test file still exists")

    try:
        validate_payload("official_pdf", b"<html>200 OK error page</html>")
    except ValueError as rejected:
        negative = str(rejected)
    else:
        raise ValueError("Validation accepted an error page as PDF")

    versions = {}
    for program in ("python3", "curl", "git", "pdftotext"):
        args = [program, "-v"] if program == "pdftotext" else [program, "--version"]
        proc = subprocess.run(args, capture_output=True, text=True, check=True)
        versions[program] = (proc.stdout or proc.stderr).splitlines()[0]
    git_top = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True).strip()
    require(Path(git_top) == ROOT, "Git checkout root differs from project")
    report = {
        "run_at": timestamp(), "tools": versions, "git_root": git_top,
        "parallel_https_requests": results,
        "file_operations": {"result": "pass", "checked": ["mkdir", "write", "read", "UTF-8",
                                                          "rename", "SHA-256", "unlink"],
                            "sample_sha256": original},
        "negative_check": {"result": "pass", "rejected_as_expected": negative},
    }
    output = AUDIT / "phase_00_capabilities.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    return int(any(item["result"] != "pass" for item in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
