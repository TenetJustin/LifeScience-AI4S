#!/usr/bin/env python3
"""Build the E submission and the separate A/E audit packet."""

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from openpyxl import Workbook, load_workbook

from catalog_design import BASE, E_CRITERIA, OLD_TYPE_CODES, RULES, SEGMENT, VERSION

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "recruitment_ae"
sys.path.insert(0, str(OLD))
from build import md_table, workbook_table  # shared rendering helpers


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(name, obj):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get_numbers(track):
    pin = f"{BASE}:02_taxonomy/phase_03/baseline/taxonomy_{track.lower()}.json"
    nodes = json.loads(subprocess.check_output(["git", "show", pin], cwd=ROOT))["nodes"]
    result, per_parent = {}, defaultdict(set)
    for n in sorted(nodes, key=lambda row: (row["level"], row["node_id"] not in SEGMENT, row["node_id"])):
        key, parent = n["node_id"], n["parent_id"]
        if not parent:
            result[key] = dict(n, number=track, segment=track, parent_prefix="")
            continue
        prefix = result[parent]["number"]
        words = re.findall(r"[A-Za-z]+", n["name_en"].upper())
        if key in SEGMENT:
            base = SEGMENT[key]
        else:
            useful = [w for w in words if len(w) > 2 and w not in {"THE","AND","FOR","WITH","RELATED","OTHER"}]
            assert useful, key
            if len(useful) > 1:
                base = (useful[0][:2] + useful[1][:1]).upper()
            else:
                term = useful[0].upper()
                base = (term[0] + re.sub("[AEIOU]", "", term[1:]) + term[1:])[:3]
        used = per_parent[parent]
        token = base
        for suffix in range(1, 100):
            if token not in used:
                break
            token = f"{base}{suffix:02}"
        assert token not in used and re.fullmatch(r"[A-Z][A-Z0-9]{2}(?:[0-9]{2})?", token), (key, token)
        used.add(token)
        result[key] = dict(n, number=prefix+"."+token, segment=token, parent_prefix=prefix)
    assert len({n["number"] for n in result.values()}) == len(result)
    return result


def load_sources():
    old = read_json(OLD / "assets.json")
    old_sources = read_json(OLD / "evidence_index.json")["sources"]
    extra = read_json(HERE / "supplementary.json")
    types = {OLD_TYPE_CODES[k]: v for k, v in old["types"].items()}
    records = []
    sources = {}
    for old_row in old["assets"]:
        r = {k: v for k,v in old_row.items() if k not in {"ai","split"}}
        r["kind"] = OLD_TYPE_CODES[r["kind"]]
        refs = []
        for ref in r["references"]:
            ev = old_sources[ref["source"]]
            sources[ref["source"]] = ev
            refs.append(dict(source=ref["source"], field=ref["field"], locator=ref["locator"], url=ref["url"]))
        r["references"] = refs
        records.append(r)
    types.update(extra["types"])
    records.extend(extra["assets"])
    sources.update(extra["sources"])
    return types, records, sources


def decorate(trees, types, records, sources):
    assert Counter(r["kind"] for r in records) == {k: 2 for k in types}
    assert len({r["id"] for r in records}) == len(records)
    assert len({r["identity"] for r in records}) == len(records)
    for r in records:
        assert re.fullmatch(r"[A-Z0-9]{3}", r["kind"])
        for tr, nodes in trees.items():
            label = r[tr]
            node = nodes[label["node"]]
            label.update(number=f"{node['number']}.{r['kind']}", path=node["path_zh"],
                         parent_prefix=node["number"], version=VERSION)
        assert all(r[k] for k in ("object","unit","count","context","rights","access","page","download"))
        assert r["page"].startswith("https://") and r["download"].startswith("https://")
        assert r["references"]
        for ev in r["references"]:
            assert ev["source"] in sources
            assert ev["url"].startswith("https://")
            s = sources[ev["source"]]
            assert s.get("http_status", s.get("status")) in (200, 206), ev["source"]


def tree_rows(tree):
    return [[n["node_id"],n["number"],n["parent_prefix"],n["segment"],n["name_zh"],n["name_en"],
             n["path_zh"],n["definition"],n["inclusion_scope"],n["exclusion_scope"],n["definition_status"]]
            for n in sorted(tree.values(), key=lambda n: n["node_id"])]


DICTIONARY_HEADER = ["原树节点","检索前缀","父级前缀","助记段","中文","英文","完整路径","定义","收录","排除","研究状态"]


def export_csv(name, heads, rows):
    with (HERE / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(heads)
        writer.writerows(rows)


def build_internal(trees, records):
    export_csv("internal_a_dictionary.csv", DICTIONARY_HEADER, tree_rows(trees["A"]))
    export_csv("internal_ae_alignment.csv",
               ["样例","类型","发行身份","A检索号","A路径","A独立判据","E检索号","E路径","E独立判据","官方证据"],
               [[r["id"],r["kind"],r["identity"],r["A"]["number"],r["A"]["path"],r["A"]["why"],
                 r["E"]["number"],r["E"]["path"],r["E"]["why"],r["page"]] for r in records])
    path = ROOT / "01_research/phase_05/m1/demand_registry_m1.jsonl"
    candidates = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(candidates) == len({r["demand_id"] for r in candidates}) == 698
    normalized = []
    for r in candidates:
        e_paths = r["source_e_nodes"]
        a = r["source_a_node"]
        assert a in trees["A"]
        in_e = [e for e in e_paths if e in trees["E"]]
        normalized.append([r["demand_id"],a,trees["A"][a]["number"],";".join(e_paths),
                           ";".join(trees["E"][e]["number"] for e in in_e),r["observation_form"],r["scientific_review"]])
    export_csv("internal_dreq_candidate_index.csv",
               ["原候选ID","A基线节点","A前缀","E原候选节点","E可定位前缀","原观测形式","原科学审查状态"], normalized)
    return {
        "source_dreq_count": len(candidates),
        "observation_form_counts": dict(Counter(r["observation_form"] for r in candidates)),
        "e_first_level_candidate_counts_nonexclusive": dict(Counter(e[:3] for r in candidates
                                                                  for e in set(n[:3] for n in r["source_e_nodes"]))),
        "formal_dreq_admissions": 0,
    }


def build_public_xlsx(types, records, e, sources):
    wb = Workbook()
    wb.remove(wb.active)
    workbook_table(wb,"E一级分类",["研究编号","短码","分类","归类判据","边界示例"],E_CRITERIA,[14,12,33,57,63])
    workbook_table(wb,"E归类规则",["步骤","判据"],RULES,[21,105])
    workbook_table(wb,"数据类型与获取",["类型码","数据类型","观测单位","纳入范围","排除范围","类型字段","来源入口1","来源入口2",
                                         "样例1入口","样例2入口"],
                   [[k,t["name"],t["unit"],t["include"],t["exclude"],t["fields"],
                     *(list(u for _,u in t["platforms"]) + ["",""])[:2],
                     *(r["download"] for r in records if r["kind"] == k)] for k,t in types.items()],
                   [13,29,43,49,47,58,51,51,51,51])
    rows = tree_rows(e)
    export_csv("E标签字典.csv", DICTIONARY_HEADER, rows)
    workbook_table(wb,"E完整字典",DICTIONARY_HEADER,rows,[18,37,31,13,28,34,54,62,56,51,32])
    workbook_table(wb,"E发行标注",["样例ID","数据集","类型","试行检索号","E原编号","科学路径","E专题标签","选路理由",
                                    "发布方","发行标识","发布版本","观测对象","观测单位","规模","专业上下文","格式",
                                    "使用条款","访问条件","核验说明","发布页","获取入口"],
                   [[r["id"],r["title"],r["kind"],r["E"]["number"],r["E"]["node"],r["E"]["path"],r["E"]["facet"],
                     r["E"]["why"],r["publisher"],r["identity"],r["release"],r["object"],r["unit"],r["count"],
                     r["context"],r["formats"],r["rights"],r["access"],r["quality"],r["page"],r["download"]] for r in records],
                   [14,32,12,36,13,59,37,55,33,34,35,35,42,40,58,23,50,55,58,52,52])
    workbook_table(wb,"字段与原证",["样例","证据ID","核验字段","原证定位","来源","获取时间","原响应SHA-256"],
                   [[r["id"],x["source"],x["field"],x["locator"],x["url"],
                     sources[x["source"]].get("retrieved_at",sources[x["source"]].get("retrieved_utc","")),
                     sources[x["source"]].get("sha256","")] for r in records for x in r["references"]],
                   [14,25,37,66,53,26,38])
    path = HERE / "E标签字典与数据集标注.xlsx"
    wb.save(path)
    result = load_workbook(path, read_only=False)
    assert result["E完整字典"].max_row == 333
    assert result["E发行标注"].max_row == len(records)+1
    assert all(r[-1].hyperlink for r in result["E发行标注"].iter_rows(min_row=2))
    assert all(not s.startswith("A") for s in result.sheetnames)
    result.close()


def report(types, records, coverage):
    def clean(value):
        return str(value).rstrip("。；. ")

    groups = defaultdict(set)
    for r in records:
        groups[r["E"]["node"][:3]].add(r["kind"])
    out = [
        "# 生命科学 AI 关键数据集建设方案",
        "面向我国从事科学智能研究的高校、院所与科研机构",
        ("研究以数据能回答的科学问题和可核验的发行边界组织目录。推荐一套 E 标签体系。E 用科学内容确定主路径，"
         "用数据类型和事实字段补充检索。报告分别说明分类标准、数据来源与真实发行标注。"),
        f"正文按 {len(types)} 类列出 {len(records)} 个具体发行，实证覆盖 E 的六个科学一级类。完整 E 字典和发行标注见随附工作簿。",
        "## 一、E 分类的定义与判据",
        md_table(["一级类","定义","归类例与边界"],[[f"{r[0]} · {r[2]}",r[3],r[4]] for r in E_CRITERIA]),
        "### 遇到交叉资产，如何判主类",
        "\n".join(f"{i}. **{n}**　{d}" for i,(n,d) in enumerate(RULES,1)),
        ("例如，同属胸部 CT，LIDC-IDRI 以肺结节阅片与诊断证据为主，归跨疾病医学影像与诊断。"
         "NSCLC-Radiomics 以明确的肺癌队列、治疗前影像与结局背景为主，归肿瘤诊疗与预后。CT 类型标签保持可横向检索。"),
        "## 二、应收录的数据类型和获取来源",
        (f"本稿在分子、组织、个体、人群、生产、群落和研究方法尺度组织 {len(types)} 个有实际发行证据的编目类型。"
         f"每类给出两个可独立定位的发布示范，共 {len(records)} 项。类型以主要交付物和观测单位界定。同一类型可出现在不同 E 分支。"),
        md_table(["E 科学类","本版有实际发行支持的数据类型"],
                 [[row[0]+" · "+row[2],"、".join(types[k]["name"] for k in types if k in groups[row[0]])]
                  for row in E_CRITERIA if row[0]!="E00"]),
        ("研究中的 698 项需求保留候选身份。用于检查覆盖的观测形式包括表示、测量、影像或信号、纵向变化、配对观测、临床事件、"
         "预测模拟、注释、证据与文献、集合、质量与阴性结果、治理、基准评测。候选需求、证据角色和正式类型分别记录。"),
        md_table(["数据类型","收录与获取对象","代表性入口","具体获取"],[
            [t["name"],t["include"],"、".join(f"[{n}]({u})" for n,u in t["platforms"]),
             "、".join(f"[{r['id']}]({r['download']})" for r in records if r["kind"] == k)] for k,t in types.items()]),
        ("全域覆盖按两个维度理解。E 负责学科与科学目的，类型描述实际交付，证据状态供横向筛选。"
         "例如独立发布的成像、时序、分类名录或模型输出，均可在有相同交付粒度时跨研究领域使用同一类型标签。"
         "同一研究中若组件能独立定位，就随自己的范围编目。"),
        ("对照 698 项历史需求还可识别空间与显微成像、多模态配对、细胞和个体表型、专项畜牧水产、"
         "实验条件与响应、科学证据与文献、独立质量或失败档案等细分范围。"
         "当前证据能支撑上表的逐类示范。更细类型依其独立发行、观测单位和证据分别验收。"),
        "## 三、E 标签体系与两例标注",
        "### 检索号和标签字段",
        ("检索号为「E 轨 · 逐级短助记段 · 数据类型短码」。每段以三个字母或字母数字组合为主，同一父节点冲突时追加两位消歧号。"
         "层级边界以点标识，字典保存短码、中文释义、原节点编号和父级前缀。"
         "例如拟南芥参考组装用 `E.MEC.HER.GNO.RFG.ASM`，可从 `E.MEC.HER` 核对遗传信息分支，末段 `ASM` 表示参考组装。"
         "检索时用完整段前缀聚合，发行号或 DOI 另存。试行编号绑定 E 研究基线版本。"),
        ("通用字段包括具体发布、资产边界、主分类、对象、观测单位、规模与统计分母、方法或上下文、格式、访问、权利、原始证据。"
         "字段值体现发行商声明，权利和版本缺证时保留待核，并在工作簿登记来源。"),
        md_table(["类型","观测单位","排除范围","专属数据标签"],[
            [t["name"],t["unit"],t["exclude"],t["fields"]] for t in types.values()]),
        "### E 标签示范",
    ]
    for kind, typ in types.items():
        out.append(f"#### {typ['name']} · {kind}")
        for r in records:
            if r["kind"] != kind:
                continue
            e=r["E"]
            links=" · ".join(f"[{v['field']}]({v['url']})" for v in r["references"])
            out.extend([
                f"**{r['id']} · {r['title']}**",
                f"{r['publisher']} · {r['identity']} · {clean(r['release'])}。",
                f"- **E 标签**　`{e['number']}`（{e['node']}），{e['path']}。{clean(e['why'])}。\n"
                f"- **对象与观测单位**　{clean(r['object'])}。{clean(r['unit'])}。规模及分母为 {clean(r['count'])}。\n"
                f"- **上下文与权利**　{clean(r['context'])}。格式 {clean(r['formats'])}。{clean(r['rights'])}。{clean(r['quality'])}。",
                f"{clean(r['access'])}。 [发行原页]({r['page']}) · [获取入口]({r['download']}) · {links}",
            ])
    out.extend([
        "### 核验和使用",
        "项目还保留按传统学科组织的 A 路径供内部交叉校对。",
        ("本稿标注依据为官方发行、版本化元数据、可取得的目录或公开清单。字段、原证定位和取证状态可从附表回查。"
         "不同表中病例、受试者、样品、测次、文件数和模型预估数分别保留。正式下载权限和再使用权按各发行条款处理。"),
        "[完整 E 标签字典及数据集标注](E标签字典与数据集标注.xlsx) · "
        f"[E 研究基线](https://github.com/TenetJustin/LifeScience-AI4S/tree/{BASE}/02_taxonomy/phase_03)",
    ])
    path=HERE/"README.md"
    path.write_text("\n\n".join(out)+"\n", encoding="utf-8")
    return path


def build_public_search(records, e, kinds):
    from playwright.sync_api import sync_playwright

    index = {
        "nodes":{"E":[dict(id=n["node_id"],path=n["path_zh"],en=n["name_en"],number=n["number"])
                      for n in e.values()]},
        "assets":[dict({k:r[k] for k in ("title","kind","identity","unit","release","download","E")},
                       type_name=kinds[r["kind"]]["name"]) for r in records],
    }
    template=(OLD/"search_template.html").read_text(encoding="utf-8")
    template=template.replace("A/E 双轨检索","E 分类检索")
    template=template.replace('<option value="A">A · 学科</option><option value="E">E · 综合</option>',
                              '<option value="E">E · 综合</option>')
    template=template.replace("如 A.GEN.GENOME、CARDIO、心电","如 E.MEC.HER、CVS、心电")
    encoded=json.dumps(index,ensure_ascii=False).replace("<","\\u003c")
    output=template.replace("__DATA__",encoded)
    (HERE/"E分类检索.html").write_text(output,encoding="utf-8")
    with sync_playwright() as p:
        with p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"]) as browser:
            page=browser.new_page()
            page.set_content(output,wait_until="load")
            assert page.locator("#nodes tr").count()==332
            assert page.locator("#assets tr").count()==len(records)
            search=page.locator("#query")
            search.fill("E.MEC.HER.GNO")
            assert page.locator("#assets tr").count()==2
            search.fill("E.MEC.HE")
            assert page.locator("#assets tr").count()==0
            search.fill("心电")
            assert page.locator("#assets tr").count()>=2


def pdf(md, records):
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader

    with tempfile.TemporaryDirectory() as tmp:
        output=Path(tmp)/"report.html"
        css=Path(tmp)/"style.css"
        css.write_text(
            """@page{size:A4;margin:15mm 14mm}
            body{color:#19353c;font:10pt/1.5 'Noto Sans CJK SC',sans-serif;max-width:185mm;margin:0 auto}
            h1,h2,h3,h4{color:#124d4f;break-after:avoid;line-height:1.28}
            h1{font-size:22pt;padding-bottom:10pt;border-bottom:1.5px solid #216a60}
            h2{font-size:15pt;padding-bottom:4pt;border-bottom:1px solid #c4d9d4}h3{font-size:12.4pt}
            h4{font-size:11.5pt}a{color:#175970}ul{padding-left:17pt}
            p,ul{margin:6pt 0}li{margin:3pt 0}p,li{orphans:2;widows:2}
            table{border-collapse:collapse;width:100%;table-layout:fixed;margin:8pt 0}th,td{border:1px solid #c9dcda;vertical-align:top;padding:4pt 5pt;overflow-wrap:anywhere}
            th{background:#e3f0ec;text-align:left}thead{display:table-header-group}tr{break-inside:avoid}
            code{font:8.6pt monospace;background:#eaf4f2;padding:1pt 2pt;overflow-wrap:anywhere}""",
            encoding="utf-8")
        subprocess.run(["pandoc","-f","gfm","-t","html5","--standalone","--embed-resources",
                        "--metadata","pagetitle=生命科学 AI 关键数据集建设方案","--css",str(css),str(md),"-o",str(output)],check=True)
        with sync_playwright() as p:
            with p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"]) as browser:
                page=browser.new_page()
                page.set_content(output.read_text(encoding="utf-8"),wait_until="load")
                page.pdf(path=HERE/"生命科学AI关键数据集建设方案_E.pdf",print_background=True,prefer_css_page_size=True)
    reader=PdfReader(HERE/"生命科学AI关键数据集建设方案_E.pdf")
    text_to_check="".join(p.extract_text() or "" for p in reader.pages)
    assert all(r["id"] in text_to_check for r in records)
    assert "E.MEC.HER.GNO.RFG.ASM" in text_to_check
    assert sum(len(p.get("/Annots",[])) for p in reader.pages) >= len(records)*3
    assert "A.GEN." not in text_to_check
    return len(reader.pages)


if __name__ == "__main__":
    trees={k:get_numbers(k) for k in "AE"}
    assert [len(trees[k]) for k in "AE"] == [310,332]
    types,records,sources=load_sources()
    decorate(trees,types,records,sources)
    coverage=build_internal(trees,records)
    build_public_xlsx(types,records,trees["E"],sources)
    build_public_search(records,trees["E"],types)
    md=report(types,records,coverage)
    pages=pdf(md,records)
    write_json("E发行注册表.json",{"version":VERSION,"taxonomy_commit":BASE,"types":types,
                                "assets":[{k:v for k,v in r.items() if k!="A"} for r in records]})
    write_json("evidence_index.json",sources)
    check={"version":VERSION,"baseline":BASE,"e_dictionary_nodes":332,"a_internal_dictionary_nodes":310,
           "types":len(types),"assets":len(records),"public_track":"E","labels_in_audit":len(records)*2,
           "public_xlsx_sheets_reopened":True,"pdf_pages":pages,"pdf_contains_all_assets_and_links":True,
           "retrieval_prefixes_checked":True,"source_index_handles":len(sources),
           "field_references":sum(len(r["references"]) for r in records),"coverage_audit":coverage,
           "gates":{"G2":"open","G3":"open"}}
    write_json("verification.json",check)
    print(json.dumps(check,ensure_ascii=False))
