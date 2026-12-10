"""Index saved evidence, source omissions, and original project inputs."""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
AUDIT = ROOT / "12_logs/codex_execution/acquisition"
EVIDENCE = ROOT / "07_evidence"
TZ = ZoneInfo("Asia/Shanghai")
CHAT = "https://chatgpt.com/c/6b18f86b-a86c-83e8-a1cf-1a67cd859c60"


def read_json(path):
    return json.loads(path.read_bytes())


def dump(path, content):
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    metadata = read_json(BASE / "SOURCE_SCOPE.json")
    requests = read_json(BASE / "REQUESTS.json")["requests"]
    assigned = {row["id"]: row for row in requests}
    attempts = {}
    for log in sorted(AUDIT.glob("*.json")):
        for item in read_json(log)["attempts"]:
            attempts.setdefault(item["id"], []).append({
                **item, "run_log": log.relative_to(ROOT).as_posix(),
            })

    evidence = []
    for evidence_id, history in sorted(attempts.items()):
        available = [row for row in history if row["status"] == "saved"]
        if not available:
            continue
        item = max(available, key=lambda row: row["finished_at"])
        req = assigned[evidence_id]
        meta = metadata["systems"][req["system"]]
        scoped = metadata["evidence_overrides"].get(evidence_id, {})
        evidence.append({
            "id": evidence_id, "system": req["system"], "publisher": scoped.get("publisher", meta["publisher"]),
            "role": req["role"], "version": scoped.get("version", meta["version"]),
            "version_basis": scoped.get("version_basis", meta["version_basis"]),
            "source_url": item["request_url"], "effective_url": item["effective_url"],
            "retrieved_at": item["finished_at"], "path": item["path"],
            "http_status": item["http_status"], "source_bytes": item["bytes_received"],
            "source_sha256": item["sha256"], "stored_bytes": item.get("stored_bytes") or item["bytes_received"],
            "stored_sha256": item.get("stored_sha256") or item["sha256"],
            "storage_encoding": item.get("storage_encoding"), "format": req["format"],
            "run_log": item["run_log"],
            **{k: scoped[k] for k in ("published_on", "updated_on", "archive_snapshot_on", "original_url") if k in scoped},
        })

    saved_rows = {row["id"]: row for row in evidence}
    for amendment in read_json(BASE / "GB_AMENDMENTS.json")["amendments"]:
        rel = amendment["image_path"]
        data = (ROOT / rel).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        source = saved_rows[amendment["derived_from"][0]]
        evidence.append({
            "id": amendment["evidence_id"], "system": "GB-T-13745",
            "publisher": amendment["issuer"], "role": "page_reconstructed_from_official_preview",
            "version": amendment["title"], "version_basis": "修改单页眉和批准、实施日期",
            "source_url": source["source_url"], "effective_url": source["effective_url"],
            "locator": f"官方预览 viewer ID={amendment['viewer_page']} / 印刷页 {amendment['printed_page']}",
            "retrieved_at": source["retrieved_at"], "path": rel, "http_status": None,
            "source_bytes": len(data), "source_sha256": digest,
            "stored_bytes": len(data), "stored_sha256": digest, "storage_encoding": None,
            "format": "png", "run_log": "12_logs/codex_execution/01.10-gb-amendment-rebuild.log",
            "derived_from": amendment["derived_from"],
            "approved_on": amendment["approval_date"], "effective_on": amendment["effective_date"],
        })

    for evidence_id, rel_path, role, locator in [
        ("PROJECT-PLAN", "02_taxonomy/version_history/g1/MASTER_PLAN_pre_G1.md"
         if (ROOT / "02_taxonomy/version_history/g1/MASTER_PLAN_pre_G1.md").is_file()
         else "MASTER_PLAN.md", "master_plan", "e5757d2f-cf19-4ef5-8fbd-37b1df4608d2"),
        ("PROJECT-BRIEF", "07_evidence/project_inputs/recruiting-brief.txt",
         "recruiting_brief", "ed928275-71a6-41d1-86dd-2a020bdcb7bc"),
        ("GPT-PHASE01", "12_logs/gpt_research/phase_01_chat_export.md",
         "gpt_research_export_truncated_at_20000_characters", "a33822ff-9694-47a7-9a4a-dd741b889261"),
        ("PROJECT-USER-REQUIREMENTS", "07_evidence/project_inputs/user-research-requirements.txt",
         "user_requirements", "3a853641-bdd5-4ad1-9f6e-baa7b6a7c4f7"),
    ]:
        path = ROOT / rel_path
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        evidence.append({
            "id": evidence_id, "system": "PROJECT", "publisher": "项目会话",
            "role": role, "version": None, "version_basis": "会话记录中的消息 ID",
            "source_url": CHAT, "effective_url": CHAT, "locator": locator,
            "retrieved_at": datetime.fromtimestamp(path.stat().st_mtime, TZ).isoformat(timespec="seconds"),
            "path": rel_path, "http_status": None, "source_bytes": len(content), "source_sha256": digest,
            "stored_bytes": len(content), "stored_sha256": digest, "storage_encoding": None,
            "format": path.suffix.lstrip("."), "run_log": "12_logs/codex_execution/01.11.md"
                if evidence_id == "GPT-PHASE01" else "12_logs/codex_execution/00.01.md",
        })
    for evidence_id, filename, role in [
        ("CAPABILITIES-REPORT", "phase_00_capabilities.json", "capability_test"),
        ("CLOUD-STATUS", "cloud-status.json", "environment_observation"),
    ]:
        path = ROOT / "11_validation/audit_reports" / filename
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        evidence.append({
            "id": evidence_id, "system": "PROJECT", "publisher": "Codex",
            "role": role, "version": None, "version_basis": None, "source_url": None,
            "effective_url": None, "retrieved_at": read_json(path).get("run_at")
                or datetime.fromtimestamp(path.stat().st_mtime, TZ).isoformat(timespec="seconds"),
            "path": path.relative_to(ROOT).as_posix(), "http_status": None,
            "source_bytes": len(content), "source_sha256": digest,
            "stored_bytes": len(content), "stored_sha256": digest, "storage_encoding": None,
            "format": "json", "run_log": "12_logs/codex_execution/00.04.md",
        })

    for phase in ("phase_02", "phase_03"):
        registry = EVIDENCE / phase / "registry.json"
        if registry.is_file():
            evidence.extend(read_json(registry)["evidence"])
    dump(EVIDENCE / "evidence_registry.json", {"schema_version": 1, "evidence": evidence})
    saved = {row["id"] for row in evidence}
    systems = []
    for system, meta in metadata["systems"].items():
        ids = [item["id"] for item in requests if item["system"] == system]
        derived = [row["id"] for row in evidence if row["system"] == system and row.get("derived_from")]
        systems.append({
            "id": system, **meta,
            "evidence_ids": [eid for eid in ids if eid in saved] + derived,
            "unfilled_requests": [{
                "id": eid, "request_url": assigned[eid]["url"],
                "attempts": [{k: row[k] for k in
                              ("status", "http_status", "curl_exit", "error", "effective_url", "run_log")}
                             for row in attempts.get(eid, [])],
            } for eid in ids if eid not in saved],
        })
    dump(BASE / "SOURCES.json", {"schema_version": 1, "systems": systems})
    print(f"registered evidence: {len(evidence)}; source families and institutional cases: {len(systems)}")


if __name__ == "__main__":
    main()
