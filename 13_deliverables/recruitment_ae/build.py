#!/usr/bin/env python3
"""Build and verify the recruitment comparison from a pinned Git taxonomy."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from study import ASSETS, BASE, TYPES, VERSION

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A_ROOTS = "CROSS GEN MOL CELL PHYS ORGANISM ECO MED AGRI BIOENG METHODS IMMUNE MICRO PHARMA FOOD".split()
E_ROOTS = "CROSS LIFE ECO HEALTH AGRIFOOD ENGINEER METHODS".split()
CODES = {f"A{i:02d}": term for i, term in enumerate(A_ROOTS)}
CODES.update({f"E{i:02d}": term for i, term in enumerate(E_ROOTS)})
CODES.update({
    "A01.01": "GENOME", "A01.01.01": "REFGEN", "A02.01": "RNA", "A02.01.03": "TRANSCRIPT",
    "A02.03": "STRUCT", "A02.03.01": "MACROMOL3D", "A06.03": "COMMUNITY",
    "A06.03.02": "COMM-STRUCT", "A07.02": "CANCER", "A07.02.03": "CARE-PROGNOSIS",
    "A07.04": "INTERNAL", "A07.04.01": "CARDIO", "A07.08": "DIAGNOSTIC", "A07.08.01": "MEDIMAGE",
    "E01.01": "HEREDITY", "E01.01.01": "GENOME-ORG", "E01.01.01.01": "REFGEN",
    "E01.02": "EXPRESSION", "E01.02.02": "RNA", "E01.02.02.03": "TRANSCRIPT",
    "E01.04": "MOL-STRUCT", "E01.04.01": "MACROMOL", "E01.04.01.01": "MACROMOL3D",
    "E02.02": "POP-COMM", "E02.02.01": "COMM-PROCESS", "E02.02.01.02": "COMM-STRUCT",
    "E03.01": "DISEASE", "E03.01.02": "CANCER", "E03.01.02.03": "CARE-PROGNOSIS",
    "E03.02": "ORGAN", "E03.02.01": "INTERNAL", "E03.02.01.01": "CARDIO",
    "E03.03": "CLINICAL", "E03.03.02": "DIAGNOSTIC", "E03.03.02.01": "MEDIMAGE",
})
STOP_WORDS = {"AND", "OF", "FOR", "THE", "IN", "TO", "WITH", "RELATED", "OTHER"}
WORD_CODES = {
    "BIOLOGICAL": "BIO", "BIOLOGY": "BIO", "GENETIC": "GENETIC", "GENETICS": "GENETIC",
    "MOLECULAR": "MOL", "PROTEINS": "PROTEIN", "CELLULAR": "CELL", "DEVELOPMENTAL": "DEVELOP",
    "DEVELOPMENT": "DEVELOP", "MECHANISMS": "MECHANISM", "METABOLIC": "METAB",
    "REGULATION": "REG", "METHODS": "METHOD", "DISEASES": "DISEASE", "ENVIRONMENTAL": "ENV",
    "PHYSIOLOGICAL": "PHYSIOL", "POPULATION": "POP", "FUNCTIONAL": "FUNC",
    "ASSESSMENT": "ASSESS", "ECOLOGICAL": "ECOL", "TECHNOLOGIES": "TECH",
    "NEUROSCIENCE": "NEURO", "MICROBIOLOGY": "MICROBIO", "COMPUTATIONAL": "COMPUTE",
    "IMMUNOLOGICAL": "IMMUNE", "BIOGEOGRAPHY": "BIOGEO",
}
USE_CASES = [
    ("科研检索", "两轨原树路径、助记检索号、对象、测量方法及数据类型",
     "搜心血管主类，用 ECG 类型筛选，再区分记录级与逐拍标注。"),
    ("AI 模型研发", "观测单位、输入和标注、质量限制、用途建议、划分单位及许可",
     "PTB-XL 同一患者和同一记录的两个采样率留在同一划分。"),
    ("统一数据基础设施", "发布方、登录号或 DOI、版本、获取入口、组织格式和源哈希",
     "同一发行只建一个资产主记录，用两条轨道记录引用它。配对 GenBank/RefSeq 独立核验。"),
    ("科学知识库与科研 Agent", "数据—论文、软件、项目、规程或组件的有类型关联，附原证定位",
     "Agent 查询水稻组装时可回到 BioProject 和原始组装记录，说明配对记录是否可互换。"),
]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_slug(name):
    words = [WORD_CODES.get(w, w) for w in re.findall(r"[A-Z][A-Z0-9]*", name.upper()) if w not in STOP_WORDS]
    return "-".join(words)


def load_tree(track):
    git_ref = f"{BASE}:02_taxonomy/phase_03/baseline/taxonomy_{track.lower()}.json"
    tree = json.loads(subprocess.check_output(["git", "show", git_ref], cwd=ROOT))
    nodes = {}
    search_numbers = set()
    for node in sorted(tree["nodes"], key=lambda n: n["level"]):
        node_id = node["node_id"]
        parent = node["parent_id"]
        assert node_id not in nodes
        if not parent:
            token = number = track
        else:
            token = CODES.get(node_id, make_slug(node["name_en"]))
            number = f"{nodes[parent]['number']}.{token}"
        if not re.fullmatch(r"[A-Z][A-Z0-9-]*(?:\.[A-Z][A-Z0-9-]*)*", number) or number in search_numbers:
            raise ValueError(f"Malformed or duplicate search number: {node_id} {number}")
        nodes[node_id] = dict(node, token=token, number=number)
        search_numbers.add(number)
        assert number.count(".") == node["level"]
    return nodes


def workbook_table(wb, name, headings, rows, widths):
    ws = wb.create_sheet(name)
    ws.append(headings)
    for row in rows:
        ws.append(row)
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = width
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 27
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="184E50")
        cell.font = Font(name="Microsoft YaHei", color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        ws.row_dimensions[row[0].row].height = 46 if name.endswith("完整字典") else 58
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.font = Font(name="Microsoft YaHei", size=10, color="223841")
            if cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F0F7F6")
            val = cell.value
            if isinstance(val, str) and val.startswith("https://") and " " not in val:
                cell.hyperlink = val
                cell.font = Font(name="Microsoft YaHei", size=10, color="006B85", underline="single")
    return ws


def register_evidence(captures):
    path = HERE / "evidence_index.json"
    if captures is None:
        return json.loads(path.read_text(encoding="utf-8"))["sources"]
    all_sources = {r["key"]: r for r in json.loads((captures / "probe_receipt.json").read_text())}
    selected = {r["source"] for asset in ASSETS for r in asset["references"]}
    selected.update({"gwh","gsa","geo1","10x_primary_files","bird_manifest","plant_manifest"})
    sources = {}
    for key in sorted(selected):
        entry = dict(all_sources[key])
        if entry.get("status") == 200:
            source = (captures / f"{key}.source").read_bytes()
            assert len(source) == entry["bytes"]
            assert hashlib.sha256(source).hexdigest() == entry["sha256"]
        entry["capture_scope"] = "发布元数据、文件目录或下载清单，权限以发布方为准"
        if key == "geo1":
            entry["capture_scope"] = "响应为验证页，未用作研究事实。改用 NCBI ESummary 与 FTP 目录"
        if key.endswith("_manifest") and key in {"bird_manifest","plant_manifest"}:
            entry["capture_scope"] = "站点逐月 API 返回 403。已核固定发行门户与 DOI 元数据"
        if key == "10x_primary_files":
            entry["capture_scope"] = "数据文件超出元数据取证上限。由发布页确认文件链接，未完整取件"
        sources[key] = entry
    write_json(path, dict(version=VERSION, storage="供审查的证据索引。源响应校验和只对抓取响应，完整载荷未建立哈希。", sources=sources))
    return sources


def build_records(trees, sources):
    kinds = Counter(a["kind"] for a in ASSETS)
    assert kinds == {kind: 2 for kind in TYPES}
    assert len({a["identity"] for a in ASSETS}) == len(ASSETS)
    records = []
    for asset in ASSETS:
        record = dict(asset)
        for track in "AE":
            label = dict(asset[track])
            node = trees[track][label["node"]]
            label.update(path=node["path_zh"], number=f"{node['number']}.{asset['kind']}",
                         parent_prefix=node["number"], version=VERSION,
                         state="招聘交付试行")
            assert label["number"].startswith(f"{track}.")
            record[track] = label
        refs = []
        for entry in asset["references"]:
            source = sources[entry["source"]]
            assert source["status"] == 200 and source.get("sha256")
            refs.append(dict(entry, url=source["effective_url"], retrieved_utc=source["retrieved_utc"]))
        record["references"] = refs
        records.append(record)
    return records


def dictionary_rows(tree):
    for node in sorted(tree.values(), key=lambda row: row["node_id"]):
        parent = node["parent_id"]
        yield [
            node["node_id"], node["number"], node["token"], tree[parent]["number"] if parent else "",
            node["level"], node["name_zh"], node["name_en"], node["path_zh"],
            node["definition"], node["inclusion_scope"], node["exclusion_scope"],
            node["authority_reference"], node["definition_status"], VERSION,
        ]


def build_workbook(trees, records, sources):
    wb = Workbook()
    wb.remove(wb.active)
    workbook_table(wb, "阅读与四场景", ["用途","查用信息","示例"], USE_CASES, [25,55,64])
    types_rows = []
    for key, kind in TYPES.items():
        primary = {track: sorted({r[track]["number"] for r in records if r["kind"] == key}) for track in "AE"}
        platforms = [v for pair in kind["platforms"] for v in pair]
        platforms.extend([""] * (6 - len(platforms)))
        types_rows.append([key, kind["name"], kind["unit"], kind["include"], kind["exclude"], kind["fields"],
                           ", ".join(primary["A"]), ", ".join(primary["E"]), *platforms])
    workbook_table(wb, "数据类型与来源", ["类型码","类型","观测单位","收录范围","排除范围","类型专属标签","A 试行检索号","E 试行检索号",
                                        "来源1","入口1","来源2","入口2","来源3","入口3"], types_rows,
                   [16,24,36,42,40,49,42,48,23,42,23,42,24,42])
    headings = ["原树节点","检索前缀","助记段","父前缀","深度","中文","英文","原树路径","定义","收录","排除","权威引用","审查状态","字典版本"]
    for track, tree in trees.items():
        rows = list(dictionary_rows(tree))
        with (HERE / f"tag_dictionary_{track}.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headings)
            writer.writerows(rows)
        workbook_table(wb, f"{track}完整字典", headings, rows, [16,49,27,45,8,27,36,58,49,43,45,32,31,18])
    for track in "AE":
        codes = [(key, item["name"], r[track]["node"], r[track]["number"], r[track]["parent_prefix"], item["unit"], item["fields"])
                 for key, item in TYPES.items() for r in records if r["kind"] == key]
        workbook_table(wb, f"{track}类型挂载",
                       ["类型码","数据类型","原树节点","完整检索号","节点前缀","观测单位","专属标签"],
                       list(dict.fromkeys(codes)), [16,29,16,55,48,39,55])
        rows = [[r["id"], r["title"], r[track]["number"], r[track]["node"], r[track]["path"], r["kind"],
                 r[track]["facet"], r[track]["why"], r["identity"], r["release"], r["object"], r["unit"], r["count"],
                 r["context"], r["formats"], r["rights"], r["access"], r["ai"], r["split"],
                 r["related"]["type"], r["related"]["target"], r["page"], r["download"]]
                for r in records]
        workbook_table(wb, f"{track}样例标签",
                       ["样例ID","资产名称","试行检索号","原树编号","完整路径","类型码","专题标签","归类说明",
                        "资产标识","发行","对象","观测单位","规模/分母","专业上下文","格式","权利","获取条件",
                        "AI用途建议","建议划分单位","科学关联类型","科学关联对象","发布页","获取入口"],
                       rows, [14,29,53,17,52,14,37,50,31,30,32,40,38,51,22,40,49,42,55,20,33,46,46])
    workbook_table(wb, "字段与原证", ["样例ID","证据ID","字段","来源定位","原始链接","获取UTC","SHA-256"],
                   [[r["id"], ev["source"], ev["field"], ev["locator"], ev["url"], ev["retrieved_utc"],
                     sources[ev["source"]]["sha256"]] for r in records for ev in r["references"]],
                   [15,24,33,58,48,27,40])
    workbook_table(wb, "访问与限制", ["证据ID","原始请求","状态","取证说明"],
                   [[key,s["requested_url"],s.get("error",s.get("status")),s["capture_scope"]] for key,s in sources.items()],
                   [25,65,38,71])
    wb.save(HERE / "生命科学双轨标签与数据集.xlsx")
    counts = load_workbook(HERE / "生命科学双轨标签与数据集.xlsx", read_only=False)
    assert [counts[f"{x}完整字典"].max_row - 1 for x in "AE"] == [310,332]
    assert all(counts[f"{x}样例标签"].max_row - 1 == 12 for x in "AE")
    assert all(counts[f"{x}样例标签"]["W2"].hyperlink for x in "AE")
    counts.close()


def md_table(headers, rows):
    return "\n".join([
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(str(item).replace("|", "\\|") for item in row) + " |" for row in rows)
    ])


def build_markdown(records, sources):
    text = [
        "# 生命科学 AI 关键数据集建设方案与双轨标签示范",
        "面向我国从事科学智能研究的高校、院所与科研机构 · 2026 年 12 月 11 日",
        "本稿回答关键数据类型与来源、双轨标签及逐类示范两题。首批收录 6 种数据类型，每种提供 2 个有具体发布和获取入口的数据集。"
        "范围按科研可用性、资产边界和证据可回查性确定，覆盖序列、结构、表达、临床影像和生理测量、群落观测等代表性场景。",
        "## 一、应收录的数据类型与获取入口",
    ]
    rows = []
    for code, kind in TYPES.items():
        platforms = "、".join(f"[{name}]({url})" for name, url in kind["platforms"])
        links = "、".join(f"[{r['id']} 获取]({r['download']})" for r in records if r["kind"] == code)
        rows.append([kind["name"], kind["include"], platforms, links])
    text.extend([md_table(["数据类型","应获取什么","代表性平台","本稿具体发布/获取"], rows),
        "GWH 和 GSA 是国内检索入口。表中每条样例以自身发布和获取链接为准。",
        "## 二、双轨标签字典与标注",
        "A 从传统学科定位数据，A 专属标签侧重学科主题、研究对象和专业测量内容。E 从综合科学结构定位，E 专属标签强调科学角色、组织尺度和证据性质。"
        "两轨分别依据资产直接交付和来源材料选择单一示范路径，共用发布方、版本、许可、观测单位、质量和科学关联。同一数据集只登记一次资产事实。",
        "### 试行检索号",
        "检索号按「轨道.逐级英文助记段.数据类型段」生成。段内连字符连接词，点表示树层级。"
        "采用完整段边界的前缀检索，例如 `A.GEN.GENOME` 命中基因组学节点及其后代；仅匹配等于前缀或以此前缀加点起始的编号。"
        "检索号、发布版本、DOI 或数据库登录号分别存储。映射关系独立登记，跨轨检索不据名称自动改写主归。"
        "两套完整字典随工作簿提供，分别覆盖 A 的 310 个节点与 E 的 332 个节点，另有类型挂载表和原树编号，可按中英文和代码查询。",
        "拟南芥参考组装示例，A 用 `A.GEN.GENOME.REFGEN.REFASM`，E 用 `E.LIFE.HEREDITY.GENOME-ORG.REFGEN.REFASM`。"
        "这里 `GENOME` 表示基因组学，`REFGEN` 表示原树的参考基因组主题，`REFASM` 标明资产是参考组装。",
        "试行字典版本 AE-DEMO-0.1，绑定 Phase 03 V1.0。各段在本版固定。后续节点改名或迁移时从历史字典保留旧检索号，并登记新号、原因、生效版本与方向。"
        "原树节点编号继续作为对应键。范围拆分时保留多个迁移候选，由原资产证据决定接续路径。",
        "### 四类使用场景",
        md_table(["使用者场景","所需标签","使用示例"], USE_CASES),
        "### 数据类型专属字段",
        md_table(["类型","收录","排除","专属字段"], [[item["name"],item["include"],item["exclude"],item["fields"]] for item in TYPES.values()]),
        "### 已填好的十二条记录",
    ])
    for kind, values in TYPES.items():
        text.append(f"#### {values['name']} · {kind}")
        for r in records:
            if r["kind"] != kind:
                continue
            links = " · ".join(f"[{a['field']}]({a['url']})" for a in r["references"])
            text.extend([
                f"**{r['id']} · {r['title']}**",
                f"{r['publisher']} · {r['identity']} · {r['release']}。{r['object']}。观测单位为{r['unit']}。规模为{r['count']}。",
                f"- **A 标签**  `{r['A']['number']}`（{r['A']['node']}）。{r['A']['facet']}。{r['A']['why']}"
                + f"\n- **E 标签**  `{r['E']['number']}`（{r['E']['node']}）。{r['E']['facet']}。{r['E']['why']}"
                + f"\n- **数据与风险条件**  {r['context']}。格式为 {r['formats']}。{r['rights']}。{r['quality']}。"
                + f"\n- **AI 用途建议与关联**  {r['ai']}。{r['split']}。{r['related']['type']}为 {r['related']['target']}。",
                f"{r['access']}。 [发布页]({r['page']}) · [获取入口]({r['download']}) · {links}",
            ])
    text.extend(["### 证据和提交范围",
        "工作簿的「字段与原证」逐条保存取证时间、定位和快照哈希。当前核验到发布元数据、下载目录或清单；样例库保存的是标注题录。"
        "LIDC-IDRI 的病例与受试者两个分母、PTB-XL 的两种采样率、NEON 的出现与盖度分别保留，不作无证合并。"
        "NCBI 未取得可适用到指定发行的许可时保留待核。NEON 样例的固定发行门户和 DOI 已核，逐月 API 在本环境返回 403，实际下载按门户提供的访问方式进行。"
        "G2 仍处于开放状态，本稿检索号仅用于本稿和示范表。",
        f"[双轨研究基线](https://github.com/TenetJustin/LifeScience-AI4S/tree/{BASE}/02_taxonomy/phase_03) · [试行字典与数据集工作簿](生命科学双轨标签与数据集.xlsx)",
    ])
    (HERE / "README.md").write_text("\n\n".join(text) + "\n", encoding="utf-8")


def build_search(trees, records):
    from playwright.sync_api import sync_playwright

    data = {
        "nodes": {
            track: [
                dict(id=n["node_id"], path=n["path_zh"], en=n["name_en"], number=n["number"])
                for n in sorted(tree.values(), key=lambda item: item["node_id"])
            ] for track, tree in trees.items()
        },
        "assets": [
            dict({key: r[key] for key in ("title", "kind", "identity", "unit", "release", "download", "A", "E")},
                 type_name=TYPES[r["kind"]]["name"]) for r in records
        ],
    }
    embedded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    search_html = (HERE / "search_template.html").read_text().replace("__DATA__", embedded)
    (HERE / "双轨检索.html").write_text(search_html, encoding="utf-8")
    with sync_playwright() as runtime:
        with runtime.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"]) as browser:
            page = browser.new_page()
            page.set_content(search_html, wait_until="load")
            assert page.locator("#nodes tr").count() == 310
            search = page.locator("#query")
            search.fill("A.GEN.GENOME")
            assert page.locator("#assets tr").count() == 2
            assert all("A.GEN.GENOME." in row for row in page.locator("#assets tr").all_text_contents())
            search.fill("A.GEN.GENOM")
            assert page.locator("#assets tr").count() == 0
            page.locator("#track").select_option("E")
            assert page.locator("#nodes tr").count() == 332
            search.fill("E.LIFE.HEREDITY.GENOME-ORG")
            assert page.locator("#assets tr").count() == 2
            search.fill("心电")
            assert page.locator("#assets tr").count() == 2
            assert page.locator("#assets a").first.get_attribute("href").startswith("https://")


def build_pdf():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader

    with tempfile.TemporaryDirectory() as temp:
        page = Path(temp) / "submission.html"
        css = Path(temp) / "submission.css"
        css.write_text(
            """@page{size:A4;margin:15mm 14mm 15mm}
            html{color:#203137} body{margin:0 auto;max-width:185mm;font:10pt/1.52 'Noto Sans CJK SC',sans-serif}
            h1,h2,h3,h4{color:#104e52;line-height:1.3;break-after:avoid}
            h1{font-size:22pt;border-bottom:2px solid #226a66;padding-bottom:9pt}
            h2{font-size:15pt;border-bottom:1px solid #add3cf;padding-bottom:4pt}
            h3{font-size:12.5pt} h4{font-size:11.5pt} p{margin:6pt 0} ul{margin:4pt 0;padding-left:18pt}
            li{margin:3pt 0} a{color:#075b72;text-decoration:underline}
            code{font:8.5pt monospace;overflow-wrap:anywhere;background:#eff6f5;padding:1pt 2pt}
            table{width:100%;border-collapse:collapse;margin:8pt 0;table-layout:fixed}
            th,td{padding:4pt 5pt;border:1px solid #c3d9d6;vertical-align:top;overflow-wrap:anywhere}
            th{background:#e5f3ef;font-weight:700;text-align:left} thead{display:table-header-group}
            tr{break-inside:avoid} h4+p{break-after:avoid}""", encoding="utf-8")
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--standalone", "--embed-resources",
                        "--metadata", "pagetitle=生命科学 AI 关键数据集建设方案", "--css", str(css),
                        str(HERE / "README.md"), "-o", str(page)], check=True)
        with sync_playwright() as runtime:
            with runtime.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"]) as browser:
                tab = browser.new_page()
                tab.set_content(page.read_text(encoding="utf-8"), wait_until="load")
                tab.pdf(path=HERE / "生命科学AI关键数据集建设方案.pdf", print_background=True, prefer_css_page_size=True)
    doc = PdfReader(HERE / "生命科学AI关键数据集建设方案.pdf")
    pdf_text = "".join(page.extract_text() or "" for page in doc.pages)
    assert len(doc.pages) >= 4
    for name in ("PTB-XL", "LIDC-IDRI", "REFASM", "10.13026/kfzx-aw45", "9g4s-hq52"):
        assert name in pdf_text, name
    assert sum(len(p.get("/Annots", [])) for p in doc.pages) >= 30
    return len(doc.pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    trees = {track: load_tree(track) for track in "AE"}
    assert [len(t) for t in trees.values()] == [310, 332]
    sources = register_evidence(args.captures)
    records = build_records(trees, sources)
    write_json(HERE / "assets.json", dict(version=VERSION, taxonomy_commit=BASE, types=TYPES, assets=records))
    build_workbook(trees, records, sources)
    build_markdown(records, sources)
    build_search(trees, records)
    pages = build_pdf()
    checks = dict(version=VERSION, baseline=BASE, source_node_counts={t: len(n) for t,n in trees.items()},
                  checked_asset_count=len(records), assets_by_type=dict(Counter(r["kind"] for r in records)),
                  filled_track_labels=len(records)*2, unique_hierarchical_prefixes=True,
                  workbook_reopened=True, search_prefix_and_keyword_verified=True, pdf_pages=pages, pdf_internal_text_and_external_links=True,
                  verified_link_locators=sum(len(r["references"]) for r in records),
                  gates={"G2":"open","G3":"open"}, status="passed_scoped_delivery_checks")
    write_json(HERE / "verification.json", checks)
    print(json.dumps(checks, ensure_ascii=False))


if __name__ == "__main__":
    main()
