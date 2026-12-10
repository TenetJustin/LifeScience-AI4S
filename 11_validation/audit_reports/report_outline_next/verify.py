"""Check the formal report chapter layout against the documented request anchors."""

import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTLINE = ROOT / "13_deliverables/report/REPORT_OUTLINE.md"


def verify():
    raw = OUTLINE.read_bytes()
    content = raw.decode("utf-8")
    references = re.findall(r"\]\(([^)]+)\)", content)
    linked = set()
    for ref in references:
        source = (OUTLINE.parent / ref).resolve()
        if not source.is_relative_to(ROOT) or not source.is_file():
            raise ValueError(f"unresolved evidence - {ref}")
        linked.add(source.relative_to(ROOT).as_posix())
    chapters = re.findall(r"^\| (?:摘要|[1-8]\.|附录)", content, flags=re.MULTILINE)
    entries = re.findall(r"^([1-3])\. ", content, flags=re.MULTILINE)
    if len(chapters) != 10 or entries != ["1", "2", "3"]:
        raise ValueError("incomplete chapter structure or request mapping")
    if not {"01_research/phase_00_protocol.md", "MASTER_PLAN.md", "08_governance/GATE_AUTHORITY.md"} <= linked:
        raise ValueError("missing authority or project request sources")
    registry = json.loads((ROOT / "07_evidence/evidence_registry.json").read_text(encoding="utf-8"))
    ids = {entry["id"] for entry in registry["evidence"]}
    source_ids = ["PROJECT-BRIEF", "PROJECT-PLAN", "PROJECT-USER-REQUIREMENTS"]
    if not set(source_ids) <= ids:
        raise ValueError("request evidence unregistered")
    return {"outline_sha256": hashlib.sha256(raw).hexdigest(), "chapters": len(chapters), "requirement_entries": len(entries),
            "references_with_local_targets": len(references), "registered_project_input_ids": source_ids,
            "final_report_produced": False, "external_submission_made": False}


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
