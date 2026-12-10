"""Register the saved evidence and acquisition failures for the Phase 02 audit."""
import csv
import hashlib
from pathlib import Path
import re

from capture import BASE, LOG, ROOT, dump, now
from build import load

CHAT = "https://chatgpt.com/c/6b18f86b-a86c-83e8-a1cf-1a67cd859c60"


def chat_record(filename, evidence_id, message_id, source_access):
    path = ROOT / "12_logs/gpt_research" / filename
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "id": evidence_id, "system": "PROJECT", "publisher": "项目原会话",
        "role": "gpt_research_export_prefix_without_interactive_rows",
        "version": None, "version_basis": "会话 API 的 maxOutputCharsPerItem=20000；独立留存导出前缀",
        "source_url": CHAT, "effective_url": CHAT,
        "retrieved_at": source_access, "locator": message_id,
        "path": path.relative_to(ROOT).as_posix(), "http_status": None,
        "source_bytes": len(raw), "source_sha256": digest, "stored_bytes": len(raw),
        "stored_sha256": digest, "storage_encoding": None, "format": "md",
        "run_log": "12_logs/codex_execution/phase_02/source-inheritance.md",
    }


def main():
    access = load(BASE / "chat_access.json")
    evidence = [
        chat_record("phase_02_chat_export.md", "GPT-PHASE02", access["phase_02_message_id"], access["retrieved_at"]),
        chat_record("phase_04_chat_export.md", "GPT-PHASE04", access["phase_04_message_id"], access["retrieved_at"]),
    ]
    specs = {row["id"]: row for row in load(BASE / "requests.json")}
    assets_file = ROOT / "02_taxonomy/phase_02/asset_input.tsv"
    with assets_file.open(newline="") as stream:
        assets = {row["asset_id"]: row for row in csv.DictReader(stream, delimiter="\t")}
    failed = []
    for path in sorted(LOG.glob("capture-*.json")):
        for observed in load(path)["attempts"]:
            eid = observed["id"]
            spec = specs[eid]
            if observed["status"] != "saved":
                failed.append({**observed, "run_log": path.relative_to(ROOT).as_posix()})
                continue
            asset = assets[eid[8:10]]
            primary_asset_source = eid == "P02-SRC-" + asset["evidence_ids"].split(",")[0]
            role = observed.get("capture_scope", "publisher_catalog_or_bibliographic_snapshot")
            published_on = asset["published_on"]
            evidence.append({
                "id": eid, "system": "PHASE02-ASSETS", "publisher": spec["publisher"], "role": role,
                "version": (asset["version"] or None) if primary_asset_source else None,
                "version_basis": f"资产口径 / {asset['locator']}" if primary_asset_source else None,
                "source_url": observed["request_url"], "effective_url": observed["effective_url"],
                "retrieved_at": observed["finished_at"], "path": observed["path"],
                "http_status": observed["http_status"], "source_bytes": observed["bytes_received"],
                "source_sha256": observed["sha256"], "stored_bytes": observed["stored_bytes"],
                "stored_sha256": observed["stored_sha256"], "storage_encoding": "gzip",
                "format": observed["format"], "run_log": path.relative_to(ROOT).as_posix(),
                **({"published_on": published_on} if primary_asset_source and
                   re.fullmatch(r"\d{4}-\d{2}-\d{2}", published_on) else {}),
            })
    assert len({r["id"] for r in evidence}) == len(evidence)
    dump(BASE / "registry.json", {"schema_version": 1, "evidence": evidence})
    dump(BASE / "unverified_requests.json", {"schema_version": 1, "attempts": failed})
    print(f"Phase 02 evidence: {len(evidence)}; verifications without archived body: {len(failed)}")


if __name__ == "__main__":
    main()
