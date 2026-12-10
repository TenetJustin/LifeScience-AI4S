"""Check the three mapped requirements and their release boundaries."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "d05e2d69328a0627fbbcd667012827f329df6fb9"


def read(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def run():
    p = HERE / "README.md"
    content = p.read_text()
    tracker = json.loads(read("TASK_TRACKER.json"))
    brief = read("01_research/phase_00_protocol.md").decode()
    archive = json.loads(read("07_evidence/evidence_registry.json"))
    required = {"PROJECT-BRIEF", "PROJECT-USER-REQUIREMENTS", "PROJECT-PLAN"}
    phrases = ["识别数据类型与代表性平台并附具体链接", "为每类设计标签并标注 2 个真实数据集",
               "复盘 AI 在挖掘、标签和核验中的作用"]
    if any(phrase not in brief for phrase in phrases) or not required <= {entry["id"] for entry in archive["evidence"]}:
        raise ValueError("requirement scope or origin changed")
    rows = re.findall(r"^\| (Q[123]) .*\|$", content, re.M)
    if Counter(rows) != {"Q1": 1, "Q2": 2, "Q3": 1}:
        raise ValueError("deliverables no longer map all three questions")
    ids = set(re.findall(r"(?<![.\d])\d{2}\.\d{2}(?![.\d])", content)) - {"16.14"}
    for phase, first, last in re.findall(r"(\d{2})\.(\d{2})–\1\.(\d{2})", content):
        ids.update(f"{phase}.{number:02}" for number in range(int(first), int(last) + 1))
    statuses = {row["id"]: row["status"] for row in tracker["tasks"]}
    if not ids <= statuses.keys():
        raise ValueError(f"unregistered deliverable task: {ids - statuses.keys()}")
    links = {}
    for match in re.findall(r"\]\(([^)]+)\)", content):
        target = (HERE / match).resolve()
        if not target.is_relative_to(ROOT):
            raise ValueError(f"evidence escapes repository: {match}")
        name = target.relative_to(ROOT).as_posix()
        links[name] = sha256(read(name)).hexdigest()
    release = json.loads(read("04_standards/m1/formal_classification_registry.json"))
    types = json.loads(read("11_validation/audit_reports/g2_type_intake_batch7/g2_readiness.json"))
    if release["publications"] or types["formal_type_admissions_in_batch"] != 0:
        raise ValueError("re-evaluate actual release coverage")
    return {"baseline": BASELINE, "requirement_ids": sorted(required), "rows_per_question": dict(Counter(rows)),
            "evidence_sha256": links, "linked_task_states": {key: statuses[key] for key in sorted(ids)},
            "verified_formal_classification_publications": 0, "formal_type_coverage": None,
            "matrix_sha256": sha256(p.read_bytes()).hexdigest(), "external_submission": False}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
