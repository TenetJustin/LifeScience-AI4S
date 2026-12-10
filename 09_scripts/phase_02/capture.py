"""Capture bounded public catalog and bibliographic metadata for Phase 02."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "07_evidence/phase_02"
LOG = ROOT / "12_logs/codex_execution/phase_02"
TZ = ZoneInfo("Asia/Shanghai")


def now():
    return datetime.now(TZ).isoformat(timespec="seconds")


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def citation_projection(raw, markers):
    """Retain source-declared citation fields and presence checks for selected pages."""
    fields = {"citation_title", "citation_doi", "citation_publication_date",
              "citation_online_date", "citation_journal_title", "og:title"}
    citations = {}

    class MetadataParser(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag == "meta":
                meta = dict(attrs)
                key = meta.get("name") or meta.get("property")
                if key in fields and meta.get("content"):
                    citations[key] = meta["content"]

    MetadataParser().feed(raw.decode(errors="replace"))
    return (json.dumps({"citation_fields": citations, "verified_page_markers": markers},
                       ensure_ascii=False, indent=2) + "\n").encode()


def store_snapshot(spec, row, raw):
    ext = ("pdf" if raw.startswith(b"%PDF-") else
           "json" if "json" in row["content_type"] else
           "txt" if "text/plain" in row["content_type"] else "html")
    if spec.get("citation_metadata_only"):
        row["response_sha256"] = hashlib.sha256(raw).hexdigest()
        row["response_bytes_received"] = len(raw)
        row["capture_scope"] = "citation_fields_and_marker_presence"
        raw = citation_projection(raw, row["matched_markers"])
        ext = "json"
    path = BASE / "snapshots" / f'{spec["id"]}.{ext}.gz'
    stored = gzip.compress(raw, mtime=0)
    path.write_bytes(stored)
    row.update(path=path.relative_to(ROOT).as_posix(), format=ext,
               bytes_received=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
               stored_bytes=len(stored), stored_sha256=hashlib.sha256(stored).hexdigest(),
               storage_encoding="gzip")


def capture(spec):
    with tempfile.TemporaryDirectory() as temp:
        body = Path(temp) / "body"
        result = subprocess.run([
            "curl", "-sSL", "--max-time", "20", "--connect-timeout", "8",
            "--max-filesize", str(spec.get("max_bytes", 3000000)), "-o", str(body), "-w",
            "%{http_code}\t%{url_effective}\t%{content_type}", spec["url"],
        ], capture_output=True, text=True)
        http, effective, content_type = result.stdout.split("\t")
        raw = body.read_bytes() if body.exists() else b""
    markers = spec["markers"]
    hits = [marker for marker in markers if marker.lower().encode() in raw.lower()]
    status = "saved" if result.returncode == 0 and http == "200" and hits == markers else "not_verified"
    row = dict(id=spec["id"], request_url=spec["url"], effective_url=effective,
               http_status=int(http), content_type=content_type, curl_exit=result.returncode,
               error=result.stderr.strip() or None, required_markers=markers, matched_markers=hits,
               finished_at=now(), status=status, bytes_received=len(raw), path=None)
    if status == "saved":
        store_snapshot(spec, row, raw)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", help="unique run label")
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    target = LOG / f"capture-{args.batch}.json"
    if target.exists():
        parser.error(f"run already exists: {target.name}")
    specs = json.loads((BASE / "requests.json").read_text())
    selected = [s for s in specs if not args.ids or s["id"] in args.ids]
    if args.ids and set(args.ids) != {s["id"] for s in selected}:
        parser.error("unrecognized evidence id")
    historical = {r["id"] for path in LOG.glob("capture-*.json")
                  for r in json.loads(path.read_text())["attempts"] if r["status"] == "saved"}
    if historical.intersection(s["id"] for s in selected):
        parser.error("Use a new evidence ID to capture a new revision of a saved source.")
    with ThreadPoolExecutor(max_workers=10) as pool:
        rows = list(pool.map(capture, selected))
    dump(target, {"attempts": rows})
    for r in rows:
        print(r["id"], r["status"], r["http_status"], r["curl_exit"], r["matched_markers"])


if __name__ == "__main__":
    main()
