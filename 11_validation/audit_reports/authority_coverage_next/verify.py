"""Rebuild and check a visually transcribed GB branch extension."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from jsonschema import Draft202012Validator


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "a43124bd50640c6975553c278853c1aa532300f5"
STANDARD = "01_research/classification_standards"
SYSTEM = "GB-T-13745"
PAGE_SOURCES = {31: "GB-PREVIEW-08", 32: "GB-PREVIEW-08", 34: "GB-PREVIEW-09", 42: "GB-PREVIEW-11"}
PAGE_DIGESTS = {
    31: "2f59a4875ddf8d1758d446c8df99c847d8aa163ac19b6e969826ec460e205bc8",
    32: "1a87ee9ec5e890f54066321beffe09e5fa654cb5e17db422f645bbcf86685eea",
    34: "da53aff02af0a920bcdf182d23329839d9236f7483987fc4dcd511b6181a437f",
    42: "ce20ae870bec98042651492bed43ad6476c6eb053132e52beae372b712b3a134",
}


def pinned(path):
    return subprocess.run(["git", "show", f"{BASE}:{path}"], cwd=ROOT, check=True, capture_output=True).stdout


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def verify(retained_root):
    registry = {row["id"]: row for row in json.loads(pinned("07_evidence/evidence_registry.json"))["evidence"]}
    for ident in {"GB-ONLINE", *PAGE_SOURCES.values()}:
        record = registry[ident]
        data = (retained_root / record["path"]).read_bytes()
        assert len(data) == record["stored_bytes"] and sha256(data).hexdigest() == record["stored_sha256"], ident

    renderer = retained_root / "09_scripts/normalizers/render_gb_preview.py"
    with TemporaryDirectory(prefix="ai4s-gb-coverage-") as temp:
        subprocess.run(
            [sys.executable, "-B", str(renderer), "--output", temp, "--pages", *map(str, PAGE_SOURCES)],
            check=True, capture_output=True,
        )
        for page, digest in PAGE_DIGESTS.items():
            assert sha256((Path(temp) / f"GB-{page:03}.png").read_bytes()).hexdigest() == digest, page

    rows = read_tsv(HERE / "gb_branch_transcriptions.tsv")
    assert len(rows) == len({row["code"] for row in rows}) == 69
    assert Counter(row["code"][:3] for row in rows) == {"220": 50, "240": 19}
    assert Counter(int(row["viewer_page"]) for row in rows) == {31: 11, 32: 39, 34: 19}
    original = {
        row["source_code"]: row for row in map(json.loads, gzip.decompress(
            pinned(f"{STANDARD}/normalized/nodes.jsonl.gz")
        ).splitlines()) if row["system"] == SYSTEM
    }
    candidates = defaultdict(list)
    for row in map(json.loads, pinned(f"{STANDARD}/image_review/candidates.jsonl").splitlines()):
        candidates[(row["viewer_page"], row["code"])].append(row)
    one_pass = 0
    two_pass = 0
    label_review = []
    nodes = []
    edges = []
    code_set = {row["code"] for row in rows}
    amendments = json.loads(pinned(f"{STANDARD}/GB_AMENDMENTS.json"))["amendments"]
    assert not code_set.intersection(
        change["code"] for amendment in amendments for change in amendment["operations"]
    )
    for row in rows:
        code = row["code"]
        page = int(row["viewer_page"])
        label = row["label"]
        assert re.fullmatch(r"\d{3}(?:\d{2}){0,2}", code) and label, code
        matches = candidates[(page, code)]
        match = max(matches, key=lambda x: x["code_passes"])
        assert match["evidence_id"] == PAGE_SOURCES[page], code
        one_pass += match["code_passes"] == 1
        two_pass += match["code_passes"] == 2
        if match["label"] != label:
            label_review.append({"code": code, "candidate_label": match["label"], "visual_label": label})

        parent = code[:-2] if len(code) > 3 else None
        assert parent is None or parent in code_set, code
        node_id = f"{SYSTEM}:{code}"
        locator = f"GB-ONLINE / 表 1 / viewer id={page} / 印刷页 {page - 4} / 行 {code}"
        nodes.append({
            "id": node_id, "system": SYSTEM, "version": "GB/T 13745-2009", "label": label,
            "source_code": code, "kind": "classification", "deprecated": None,
            "evidence_id": PAGE_SOURCES[page], "locator": locator,
        })
        if parent is not None:
            edges.append({
                "child_id": node_id, "parent_id": f"{SYSTEM}:{parent}", "relation": "is_child_of",
                "evidence_id": PAGE_SOURCES[page], "locator": locator,
            })
    for kind, entries in (("node", nodes), ("edge", edges)):
        validator = Draft202012Validator(json.loads(pinned(f"{STANDARD}/schema/{kind}.schema.json")))
        for entry in entries:
            validator.validate(entry)

    roots = code_set & original.keys()
    assert roots == {"220", "240"} and all(
        original[row["source_code"]]["label"] == row["label"]
        for row in nodes if row["source_code"] in roots
    )
    notes = read_tsv(HERE / "gb_branch_notes.tsv")
    outgoing, = [row for row in notes if row["relation"] == "see_also_uncoded_row"]
    assert outgoing["code_or_parent"] == "22020" and outgoing["target_code"] not in code_set
    target, = candidates[(42, outgoing["target_code"])]
    assert target["label"] == outgoing["label_or_note"] and target["evidence_id"] == PAGE_SOURCES[42]
    assert len(edges) == 67 and len(notes) == 3 and one_pass + two_pass == 69

    clc = json.loads((HERE / "clc_retrieval.json").read_bytes())
    assert clc["exact_content_acquired"] is False
    assert clc["isbn"] == "9787501343935" and clc["catalog_findings"]["medium"] == "paper"
    report = {
        "baseline": BASE,
        "reviewed_branch_codes_including_existing_roots": 69,
        "new_codes": len(code_set - original.keys()),
        "new_hierarchy_edges": len(edges),
        "already_present_root_codes": sorted(roots),
        "overlapping_amendment_codes": 0,
        "ocr_one_pass_code_support": one_pass,
        "ocr_two_pass_code_support": two_pass,
        "ocr_label_disagreements_corrected_by_visual_review": label_review,
        "reconstructed_pages_matching_audit_hashes": PAGE_DIGESTS,
        "uncoded_cross_reference_target_verified_on_another_page": outgoing["target_code"],
        "clc_exact_fifth_edition_detail_retrieved": clc["exact_content_acquired"],
        "whole_tasks_recommended_for_closure": [],
    }
    return nodes, edges, report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retained-root", type=Path, default=Path("/workspace/LifeScience-AI4S"))
    parser.add_argument("--write", action="store_true", help="Regenerate locally checked extension outputs")
    options = parser.parse_args()
    nodes, edges, report = verify(options.retained_root)
    outputs = {
        "gb_branch_nodes.jsonl": "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in nodes),
        "gb_branch_edges.jsonl": "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in edges),
        "verification.json": json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    }
    for name, content in outputs.items():
        target = HERE / name
        if options.write:
            target.write_text(content, encoding="utf-8")
        else:
            assert target.read_text(encoding="utf-8") == content, name
    print(outputs["verification.json"], end="")
