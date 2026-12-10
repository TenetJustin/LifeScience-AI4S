"""Extract review candidates from archived standard and funder code-table images."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "07_evidence/evidence_registry.json"
BASE = ROOT / "01_research/classification_standards"
OUTPUT = BASE / "image_review"
GB_CODE = r"(?:[0-9]{7}|[0-9]{5}|[0-9]{3})"
NSFC_CODE = r"(?:[ABCDEFGHT][0-9]{4}|[ABCDEFGHT][0-9]{2})"


def read_json(path):
    return json.loads(path.read_bytes())


def ocr(image, model_dir, psm):
    with TemporaryDirectory() as directory:
        filename = Path(directory) / "source.png"
        image.save(filename)
        command = ["tesseract", str(filename), "stdout", "--tessdata-dir", str(model_dir),
                   "-l", "chi_sim+eng", "--psm", str(psm), "-c", "tessedit_create_tsv=1"]
        result = subprocess.run(command, env={**os.environ, "OMP_THREAD_LIMIT": "1"},
                                check=True, capture_output=True, text=True)
    lines = defaultdict(list)
    for row in csv.DictReader(StringIO(result.stdout), delimiter="\t"):
        if row["level"] == "5" and row["text"].strip():
            key = tuple(row[k] for k in ("block_num", "par_num", "line_num"))
            lines[key].append({"text": row["text"].strip(), **{
                field: int(row[field]) for field in ("left", "top", "width", "height")}})
    return lines.values()


def source_positions(pages, package):
    html = (ROOT / package["GB-ONLINE"]["path"]).read_text()
    tiles = re.findall(r'<div id="([0-9]+)" class="page" bg="([^"]+)"', html)
    unique = list(dict.fromkeys(src for _, src in tiles))
    if len(tiles) != 105 or len(unique) != 26:
        raise ValueError("Unexpected number of archived GB/T preview pages or tiles")
    result = [(f"GB-{int(index):03}", f"GB-PREVIEW-{unique.index(src) + 1:02}",
               pages / f"GB-{int(index):03}.png", int(index)) for index, src in tiles]
    for eid, entry in package.items():
        if re.fullmatch(r"NSFC-[ABCDEFGHT]-[0-9]{2}", eid):
            result.append((eid, eid, ROOT / entry["path"], None))
    return sorted(result)


def line_candidates(lines, pattern, offset, limit, unit_id, evidence, page):
    rows = []
    for line in lines:
        joined = " ".join(word["text"] for word in line)
        match = re.match(rf"^[“‘(\[\s]*({pattern})(?![A-Za-z0-9.])([\s\u4e00-\u9fff].*)?$", joined)
        if not match:
            continue
        code = match.group(1)
        text = match.group(2) or ""
        if page is not None and line[0]["left"] + offset > 590:
            continue
        if limit:
            text = "".join(
                (" " if i else "") + word["text"] for i, word in enumerate(line)
                if word["left"] + offset < limit
            )
            text = re.sub(rf"^[“‘(\[\s]*{code}", "", text, count=1)
        text = text.strip()
        text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
        text = text.lstrip("‘“”'·:： ")
        top = min(word["top"] for word in line)
        lo = min(word["left"] for word in line) + offset
        hi = max(word["left"] + word["width"] for word in line) + offset
        bottom = max(word["top"] + word["height"] for word in line)
        prefix = code[:-2] if len(code) in (5, 7) else None
        if page is None and len(code) == 3:
            prefix = code[0]
        rows.append(dict(code=code,label=text or None,parent_prefix=prefix,unit=unit_id,evidence_id=evidence,
                         viewer_page=page,box=[lo,top,hi,bottom]))
    return rows

def gb_table_candidates(lines, unit, evidence, page):
    words = [word for line in lines for word in line]
    labels = [word for word in words if 474 < word["left"] < 1283]
    for token in words:
        left, top = token["left"], token["top"]
        code = token["text"]
        if not 262 < left < 473 or not re.fullmatch(GB_CODE, code):
            continue
        center = top + token["height"] / 2
        aligned = sorted((word for word in labels
                          if abs(word["top"] + word["height"] / 2 - center) <= 15),
                         key=lambda word: word["left"])
        label = " ".join(word["text"] for word in aligned).strip()
        label = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", label)
        right = max([left + token["width"], *(word["left"] + word["width"] for word in aligned)])
        yield dict(code=code, label=label or None, parent_prefix=code[:-2] if len(code) > 3 else None,
                   unit=unit, evidence_id=evidence, viewer_page=page,
                   box=[left, top, right, top + token["height"]])



def detect(source, model_dir):
    unit, evidence, path, page = source
    with Image.open(path) as original:
        if page is None:
            halves = [(start, original.crop((start, 0, end, original.height))) for start, end in
                      [(0, original.width // 2), (original.width // 2, original.width)]]
            pattern = NSFC_CODE
        else:
            halves = [(0, original.copy())]
            pattern = GB_CODE
    passes = []
    for psm in (6, 11):
        guessed = []
        for offset, image in halves:
            image = ImageOps.grayscale(image)
            lines = ocr(image, model_dir, psm)
            if page is not None and 7 <= page <= 90:
                guessed.extend(gb_table_candidates(lines, unit, evidence, page))
            else:
                guessed.extend(line_candidates(lines, pattern, offset,
                                               1440 if page is not None else None, unit, evidence, page))
        passes.append(guessed)
    return source[:2], page, passes


def process(results, baseline):
    rows = []
    unit_checks = []
    for (unit, evidence), page, passes in results:
        primary, secondary = passes
        index = defaultdict(list)
        for item in secondary:
            index[item["code"]].append(item)
        matched = set()
        for item in primary:
            candidates = [i for i in index[item["code"]]
                          if abs(i["box"][0] - item["box"][0]) < 110 and
                          abs(i["box"][1] - item["box"][1]) < 55]
            same_label = bool(item["label"]) and any(i["label"] == item["label"] for i in candidates)
            record = dict(item, code_passes=2 if candidates else 1, label_agreed=same_label,
                          ocr_modes=[6, 11] if candidates else [6],
                          review_status="needs_visual_review")
            key=(evidence,page,item["code"])
            if key in baseline:
                record["existing_visual_label"] = baseline[key]
            rows.append(record)
            matched.update(id(candidate) for candidate in candidates)
        for item in secondary:
            if id(item) not in matched:
                rows.append(dict(item,code_passes=1,label_agreed=False,ocr_modes=[11],review_status="needs_visual_review"))
        unit_checks.append({"unit":unit,"evidence_id":evidence,"viewer_page":page,
                            "section": ("application_table" if page is None else
                                        "base_table" if 7 <= page <= 90 else
                                        "amendment" if page >= 103 else
                                        "annex" if page >= 91 else "frontmatter"),
                            "psm6_code_rows":len(primary),"psm11_code_rows":len(secondary)})
    return rows, unit_checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gb-pages",type=Path,required=True)
    parser.add_argument("--tessdata",type=Path,required=True)
    args=parser.parse_args()
    evidence={x["id"]:x for x in read_json(REGISTRY)["evidence"]}
    original={}
    for item in read_json(BASE/"TRANSCRIPTIONS.json")["nodes"]:
        eid, locator = item["evidence_id"], item["locator"]
        match=re.search(r"viewer id=(\d+)",locator)
        page=int(match.group(1)) if match else None
        original[(eid,page,item["code"])]=item["label"]
    sources=source_positions(args.gb_pages,evidence)
    with ThreadPoolExecutor(max_workers=5) as pool:
        results=[]
        for result in pool.map(lambda src:detect(src,args.tessdata),sources):
            print(result[0][0], flush=True)
            results.append(result)
    rows, units=process(results,original)
    groups={}
    for prefix in ("GB-", "NSFC-"):
        group=[row for row in rows if row["unit"].startswith(prefix)]
        by_code=Counter(row["code"] for row in group)
        groups[prefix[:-1]]={
            "source_units":sum(x["unit"].startswith(prefix) for x in units),
            "candidate_rows":len(group),
            "unique_code_strings":len(by_code),
            "two_pass_code_rows":sum(x["code_passes"] == 2 for x in group),
            "two_pass_code_and_label_rows":sum(x["label_agreed"] for x in group),
            "existing_visual_codes_found":len({(x["evidence_id"],x["viewer_page"],x["code"]) for x in group if "existing_visual_label" in x}),
        }
    base_rows = [row for row in rows if row["viewer_page"] is not None and 7 <= row["viewer_page"] <= 90]
    groups["GB"]["base_table"] = {
        "source_units": 84,
        "candidate_rows": len(base_rows),
        "unique_candidate_codes": len({row["code"] for row in base_rows}),
        "two_pass_code_rows": sum(row["code_passes"] == 2 for row in base_rows),
        "two_pass_code_and_label_rows": sum(row["label_agreed"] for row in base_rows),
    }
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT/"candidates.jsonl").open("w",encoding="utf-8") as stream:
        for row in sorted(rows,key=lambda x:(x["unit"],x["box"][0]//850,x["box"][1],x["code"])):
            stream.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")
    report=dict(by_system=groups,units=units,
                engine=subprocess.check_output(["tesseract","--version"],text=True).splitlines()[0],
                model_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in args.tessdata.glob("*.traineddata") if p.stem in ("eng","chi_sim")})
    (OUTPUT/"audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(groups,ensure_ascii=False))


if __name__=="__main__":
    main()
