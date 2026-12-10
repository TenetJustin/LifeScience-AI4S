"""Acquire bounded public source documents and preserve the original bytes."""

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
AUDIT = ROOT / "12_logs/codex_execution/acquisition"
SIG = {"pdf": b"%PDF-", "gzip": b"\x1f\x8b", "xlsx": b"PK\x03\x04", "jpeg": b"\xff\xd8\xff", "png": b"\x89PNG\r\n\x1a\n"}


def now():
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")


def safe_url(url):
    parts = urlsplit(url)
    if parts.hostname == "release-assets.githubusercontent.com":
        return parts._replace(query="", fragment="").geturl()
    return url


def content_matches(path, request):
    if not path.exists():
        return False
    if request.get("storage_encoding") == "gzip":
        with path.open("rb") as stream:
            data = stream.read(65536)
    else:
        data = path.read_bytes()
    signature = SIG.get(request["format"])
    if request["format"] == "webp" and (data[:4], data[8:12]) != (b"RIFF", b"WEBP"):
        return False
    if signature and not data.startswith(signature):
        return False
    marker = request.get("marker")
    if marker and marker.encode() not in data:
        return False
    if request["format"] == "json":
        try:
            json.loads(data)
        except (ValueError, UnicodeError):
            return False
    return bool(data) and bool(signature or marker or request["format"] in {"json", "webp"})


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def acquire(request):
    started = now()
    with TemporaryDirectory(dir=AUDIT) as directory:
        path = Path(directory) / "body"
        args = ["curl", "-sS", "-L", "--max-redirs", "8", "--max-time", "45",
                "--max-filesize", str(request.get("max_bytes", 35_000_000)),
                "--proto", "=https", "--proto-redir", "=https", "-o", str(path),
                "-w", "%{http_code}\n%{content_type}\n%{url_effective}",
                ]
        if request.get("referer"):
            args.extend(["--referer", request["referer"]])
        for header in request.get("headers", []):
            args.extend(["--header", header])
        args.append(request["url"])
        proc = subprocess.run(args, capture_output=True, text=True)
        code, media, final_url = proc.stdout.split("\n", maxsplit=2)
        count = path.stat().st_size if path.exists() else 0
        digest = file_hash(path) if count else None
        hosts = {urlsplit(request["url"]).hostname, *request.get("redirect_hosts", [])}
        if proc.returncode or code != "200":
            status = "request_failed"
        elif urlsplit(final_url).hostname not in hosts or not content_matches(path, request):
            status = "content_mismatch"
        else:
            status = "saved"
        raw = None
        stored_digest = None
        stored_count = None
        encoding = request.get("storage_encoding")
        if status == "saved":
            folder = "api_responses" if request["format"] == "json" else "official_documents"
            raw = Path("07_evidence", folder, request["id"], digest, request["filename"])
            dest = ROOT / raw
            dest.parent.mkdir(parents=True, exist_ok=True)
            if encoding == "gzip":
                packed = path.with_suffix(".gz")
                with path.open("rb") as source, packed.open("wb") as target:
                    with gzip.GzipFile(filename="", fileobj=target, mode="wb", mtime=0) as stream:
                        shutil.copyfileobj(source, stream)
                path = packed
            stored_digest = file_hash(path)
            stored_count = path.stat().st_size
            if dest.exists() and file_hash(dest) != stored_digest:
                raise ValueError(f"Existing artifact differs from its hash: {raw}")
            if not dest.exists():
                path.replace(dest)
    return {
        "id": request["id"], "system": request["system"],
        "role": request["role"], "request_url": request["url"],
        "effective_url": safe_url(final_url), "started_at": started, "finished_at": now(),
        "http_status": int(code), "curl_exit": proc.returncode,
        "content_type": media or None, "status": status,
        "error": proc.stderr.strip() or None, "bytes_received": count,
        "stored_bytes": stored_count, "stored_sha256": stored_digest, "storage_encoding": encoding,
        "sha256": digest, "path": raw.as_posix() if raw else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--ids", nargs="+")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.run):
        parser.error("Invalid run ID")
    requests = json.loads((BASE / "REQUESTS.json").read_text())["requests"]
    if args.ids:
        requested = set(args.ids)
        requests = [item for item in requests if item["id"] in requested]
        if requested != {item["id"] for item in requests}:
            parser.error("Unknown request ID")
    AUDIT.mkdir(parents=True, exist_ok=True)
    log = AUDIT / f"{args.run}.json"
    with log.open("x", encoding="utf-8") as output:
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(acquire, requests))
        json.dump({"run": args.run, "attempts": results}, output, ensure_ascii=False, indent=2)
        output.write("\n")
    for entry in results:
        print(entry["id"], entry["status"], entry["http_status"], entry["bytes_received"])


if __name__ == "__main__":
    main()
