#!/usr/bin/env python3
"""Generate the five public recruitment artifacts from one E catalog."""

import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from openpyxl import Workbook, load_workbook
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUBMISSION = HERE / "submission"
OLD = HERE.parent / "recruitment_e_v02"
sys.path.insert(0, str(OLD))
from publish import get_numbers, workbook_table, md_table
from catalog_design import E_CRITERIA, RULES

VERSION = "E-LEAF-1.0"
BASE = "ef0f63fa2d046f60b2ca6a9cf561fc1a843e4603"
BATCHES = (
    ("e01a", tuple(f"E01.{n:02d}" for n in range(1,7))),
    ("e01b", tuple(f"E01.{n:02d}" for n in range(7,11))),
    ("e03a", ("E03.01","E03.02","E03.03")),
    ("med_agri", ("E03.04","E03.05","E04.01","E04.02","E04.03")),
    ("eco_food", ("E02","E04.04","E04.05","E04.06")),
    ("engineering_methods", ("E05","E06","E00")),
)
FILENAMES = {
    "report": "生命科学关键数据集研究报告.pdf",
    "workbook": "生命科学数据资源与标签库.xlsx",
    "tree": "生命科学分类树.html",
    "demo": "生命科学数据资产目录Demo.html",
    "guide": "交付文件阅读指南.pdf",
}
FIELDS = [
    ("分类路径","主归 E 末端节点及完整路径","按数据主要交付选一条主路径","两例均必填"),
    ("短助记分类号","逐级短码与类型短码","支持完整段前缀检索","两例均必填"),
    ("数据类型","以实际交付定义的类型","按观测或表示单位识别","两例均必填"),
    ("名称与发布机构","发行正式名称与分发机构","便于引用与寻找具体发行","两例均必填"),
    ("资产标识与发行","登录号或 DOI 与数据版本","同一数据的不同版本分别识别","两例均必填"),
    ("对象与覆盖范围","物种、群体、区域或时间范围","描述资产适用范围","两例均必填"),
    ("观测或表示单位","一条记录、测次或图像代表什么","确定检索、比较和标注粒度","两例均必填"),
    ("规模与分母","记录数、对象数、时间覆盖或发行规模","标明单位，保留不同分母","两例均必填"),
    ("测量/数据来源条件","方法、采样、测量或计算上下文","区分实测、汇总、标注及计算结果","按实际适用"),
    ("文件格式","可读表示和结构","例如 CSV、WFDB 等","按发布填"),
    ("访问条件与许可","访问方式、适用许可及限制","对照实际发行，缺失留空或说明","按发布填"),
    ("获取入口","特定平台、发布或文件目录","保留可点击官方入口","两例均必填"),
    ("专属字段","与类型相符的粒度与参数","例如采样频率、样方面积、度量","按类型选择"),
    ("用途与限制","适用任务、边界及不适用的比较","区分发布方任务与建议用途","按证据填写"),
    ("知识关联","已知文件组件、规程、版本关系","带方向描述对象之间的关系","有明确关系时填"),
]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def format_unique(values):
    return list(dict.fromkeys(str(v).strip() for v in values if v and str(v).strip()))


def valid_url(url):
    p = urlsplit(url)
    return p.scheme == "https" and bool(p.hostname) and p.username is None and p.password is None


def norm_name(name):
    return re.sub(r"[\s·—–:：]+","",name.strip()).casefold()


def join_or_blank(values, sep=" / "):
    return sep.join(format_unique(values))


def load_batches(directory, nodes):
    leaf={k for k,n in nodes.items() if n["is_leaf"]}
    merged={}
    sources={}
    for name,prefixes in BATCHES:
        batch=read_json(directory/(name+".json"))
        expected={k for k in leaf if k.startswith(prefixes)}
        actual=[t["id"] for t in batch["rows"]]
        assert set(actual)==expected and len(actual)==len(expected), (name,sorted(expected-set(actual)), sorted(set(actual)-expected))
        for row in batch["rows"]:
            assert row["id"] not in merged
            assert row["question"].strip() and row["unit"].strip()
            row["batch"]=name
            merged[row["id"]]=row
        for source in batch["sources"]:
            url=source["url"]
            if not valid_url(url):
                continue
            # Prefer an HTTP or archival record that carries more source context.
            rank=lambda s: (int(source_readable(s.get("status"))),int(bool(s.get("sha256"))),len(str(s.get("locator",""))))
            if url not in sources or rank(source)>rank(sources[url]):
                sources[url]=source
    assert set(merged)==leaf and len(merged)==221
    return [merged[key] for key in sorted(merged)],sources


def add_pilot_types(rows, sources):
    old=read_json(OLD/"evidence_index.json")
    for leaf,name,url,unit,minimum,use,key in [
        ("E03.02.01.01","临床心电波形与记录级标注","https://physionet.org/content/ptb-xl/1.0.3/",
         "一次心电记录","版本、时长、导联、采样率、记录级声明、参考词典及受试者分组键","记录级心电分类及患者分组评价","ptb"),
        ("E02.02.01.02","野外样方物种出现与盖度","https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026",
         "样方 × 测次 × 物种","样方尺度、测次、物种、出现状态或盖度、采样设计","植物群落组成与同尺度盖度分析","plant_release_page"),
    ]:
        selected=next(row for row in rows if row["id"]==leaf)
        selected["data_types"].append(dict(name=name,unit=unit,minimum=minimum,use=use,sources=[url]))
        origin=old[key] if key in old else next(v for v in old.values() if v.get("url")==url or v.get("effective_url")==url)
        sources[url]=dict(origin,url=url,title="PTB-XL v1.0.3" if key=="ptb" else "NEON 植物出现与盖度 RELEASE-2026",
                          publisher="PhysioNet" if key=="ptb" else "NEON")


def source_readable(status):
    status=str(status)
    return (status in {"200","206","已核","captured_200","retrieved","verified_bounded"}
            or bool(re.match(r"^(?:HTTP )?(?:200|206)(?:[ :]|$)",status,re.I)))


def resource_role(url, source):
    if source.get("role") in {"官方数据或固定发行","官方数据门户","标准或研究参考"}:
        return source["role"]
    if not source_readable(source.get("status")):
        return "待补或受限"
    host=urlsplit(url).hostname
    path=urlsplit(url).path.lower()
    data_paths={
        "physionet.org":("/content/",), "data.neonscience.org":("/data-products/","/api/v0/products/"),
        "zenodo.org":("/records/","/api/records/"), "osf.io":("/",""), "data.mendeley.com":("/datasets/",),
        "datadryad.org":("/stash/dataset","/api/v2/versions/"), "ncbi.nlm.nih.gov":("/geo/query/","/datasets/genome/"),
        "www.ncbi.nlm.nih.gov":("/geo/query/","/datasets/genome/"), "ftp.ncbi.nlm.nih.gov":("/geo/series/","/genomes/all/"),
        "www.rcsb.org":("/structure/",), "registry.opendata.aws":("/",), "data.rcsb.org":("/rest/v1/core/entry/",),
        "www.cancerimagingarchive.net":("/collection/",), "clinicaltrials.gov":("/study/","/api/v2/studies/"),
        "www.metabolomicsworkbench.org":("/rest/study/","/data/"), "www.ipb.uni-bonn.de":("/data/pheno4d",),
        "www.ebi.ac.uk":("/pride/ws/archive/v2/projects/","/pride/archive/projects/"),
        "www.fao.org":("/faostat/","/wiews/","/dad-is/"), "www.ers.usda.gov":("/data-products/",),
        "www.ams.usda.gov":("/market-news/",), "zenodo.org":("/records/","/api/records/"),
        "www.cdc.gov":("/brfss/annual_data/","/nchs/nhanes/"), "wwwn.cdc.gov":("/nchs/data/nhanes/public/",),
        "data.cdc.gov":("/",), "www.fda.gov":("/drugs/drug-approvals-and-databases/drugsfda-data-files",
            "/safety/recalls-market-withdrawals-safety-alerts","/drugs/surveillance-post-drug-approval-activities/fda-adverse-event-monitoring-system-aems"),
        "fdc.nal.usda.gov":("/download-datasets",), "www.gov.uk":("/government/publications/composition-of-foods-integrated-dataset-cofid",),
    }
    if path.startswith(data_paths.get(host,("!missing!",))):
        return "官方数据或固定发行"
    if host in {"api.gbif.org","www.gbif.org","www.biodiversitylibrary.org","www.checklistbank.org","www.catalogueoflife.org",
                "www.usanpn.org","www.humancellatlas.org","cellxgene.cziscience.com","www.biodiversity.aq",
                "search.earthdata.nasa.gov","www.ebi.ac.uk"}:
        platform_markers = ("/gxa/home","/gxa/sc/","/bioimage-archive","/gwas/","/biostudies","/datasets","/search","/api")
        if host!="www.ebi.ac.uk" or path.startswith(platform_markers):
            return "官方数据门户"
    if "harvardforest" in host and any(x in path for x in ("showdata","/data/")) and not path.endswith(".xml"):
        return "官方数据或固定发行"
    return "标准或研究参考"


def add_access_supplements(rows, sources, directory):
    for path in sorted(directory.glob("*_access.json")):
        obj=read_json(path)
        for entry in obj["entries"]:
            if not source_readable(entry.get("status")) or not valid_url(entry["url"]):
                continue
            exact=[part for row in rows if row["id"]==entry["id"] for part in row["data_types"] if part["name"]==entry["name"]]
            assert len(exact)==1,(path.name,entry["id"],entry["name"])
            exact[0].setdefault("sources",[]).append(entry["url"])
            locator=str(entry.get("locator",""))
            resource="官方数据或固定发行"
            if "跨物种目录字段对照" in locator:
                resource="标准或研究参考"
            elif any(hint in locator for hint in ("申请","受控","购买","数据字典","元数据入口")):
                resource="官方数据门户"
            sources[entry["url"]]=dict(entry,role=resource)


def reference_link(url, sources):
    source=sources.get(url,{})
    role=resource_role(url,source)
    locator=str(source.get("locator",""))
    access=("需按发布方流程申请或购买" if any(k in locator for k in ("购买","受控","数据申请","认证")) else
            "获取按发布方条件")
    return {
        "url":url,"title":source.get("title") or urlsplit(url).hostname,
        "publisher":source.get("publisher") or urlsplit(url).hostname,
        "role":role,
        "access":(access if role.startswith("官方") else
                  "参考页面，具体数据获取待核" if role=="标准或研究参考" else "获取状态待确认"),
        "checked":role.startswith("官方"),
    }

def build_catalog(rows, sources, nodes, aliases, excluded):
    types={}
    detail=[]
    rowviews=[]
    for row in rows:
        key=row["id"]
        view=dict(row, path=nodes[key]["path_zh"], number=nodes[key]["number"], types=[], auxiliary=[])
        for item in row["data_types"]:
            proposal=item["name"].strip()
            if (key,proposal) in excluded or key.startswith(("E00","E01.10.03")) or any(word in proposal for word in (
                "主题审计", "来源审计", "证据角色审计", "登记占位", "声明溯源记录",
            )):
                view["auxiliary"].append(proposal)
                continue
            standard=aliases.get(proposal,proposal)
            tkey=norm_name(standard)
            group=types.setdefault(tkey,{"name":standard,"unit":[],"minimum":[],"use":[],"leaf":[],"urls":[]})
            group["unit"].append(item.get("unit") or row["unit"])
            group["minimum"].append(item["minimum"])
            group["use"].append(item["use"])
            group["leaf"].append(key)
            links=[u for u in item.get("sources",[]) if isinstance(u,str) and valid_url(u)]
            group["urls"].extend(links)
            view["types"].append(tkey)
            detail.append(dict(leaf=key,type_key=tkey,local_name=proposal,minimum=item["minimum"],use=item["use"],sources=links))
        view["types"]=format_unique(view["types"])
        rowviews.append(view)
    for pos,(key,x) in enumerate(sorted(types.items()),1):
        x["id"]=f"T{pos:03d}"
        for k in ("unit","minimum","use","leaf","urls"):
            x[k]=format_unique(x[k])
        x["links"]=[reference_link(u,sources) for u in x["urls"]]
    return rowviews,types,detail


def get_pilots(types):
    old=read_json(OLD/"E发行注册表.json")["assets"]
    out=[]
    for original,no,tag,search,special,purpose in [
        ("ECG-01","01","ECG","搜「心电」，选择医学与心血管疾病分支，再按记录级标签筛选。",
         "12 导联；10 秒；500 Hz 原版与 100 Hz 降采样；SCP-ECG 记录级声明；患者级划分。",
         "适用于有证据支持的记录级心电分类。以患者划分训练或评价，两个采样率共享一组记录标签。"),
        ("ECO-02","02","FLD","搜「盖度」，选择生态与群落结构分支，再按样方观测与百分比盖度筛选。",
         "样方 × 测次 × 分类单元；1 m² 子样方盖度；10 m² 与 100 m² 子样方出现；400 m² 样地。",
         "可比较植物群落组成或相同尺度下的盖度。筛选站点和月份，并将不同尺度的出现与盖度分别分析。"),
    ]:
        a=next(row for row in old if row["id"]==original)
        asset={k:a[k] for k in ("title","publisher","identity","release","object","unit","count","context","formats","rights","access","download","page","E","related")}
        candidate=[]
        for t in types.values():
            if a["E"]["node"] not in t["leaf"]:
                continue
            word="心电" if tag=="ECG" else "盖度"
            if word in t["name"] or any(word in x for x in t["minimum"]):
                candidate.append(t)
        selector=next((item for item in candidate if item["name"] in {"临床心电波形与记录级标注","野外样方物种出现与盖度"}),
                      candidate[0] if candidate else None)
        if tag=="FLD":
            asset["access"]="打开固定发行门户，按站点和月份选择。"
        asset.update(id=f"样例{no}",purpose=purpose,search=search,special=special,
                     tag=a["E"]["parent_prefix"]+"."+tag,
                     type_name=selector["name"] if selector else ("临床心电波形及记录级声明" if tag=="ECG" else "样方植物出现与盖度"),
                     type_id=selector["id"] if selector else "",
                     access_tag="公开入口",
                     source_role="临床实测与发布方记录级标注" if tag=="ECG" else "原位直接观测")
        asset["related"]=dict(asset["related"],url=(
            "https://physionet.org/content/ptb-xl/1.0.3/#description" if tag=="ECG"
            else "https://data.neonscience.org/api/v0/products/DP1.10058.001"
        ))
        out.append(asset)
    assert len({a["identity"] for a in out})==2
    return out


def safe(value):
    if isinstance(value,str) and value.startswith(("=","+","-","@")):
        return "'"+value
    return value


def xlsx(nodes, rows, types, details, pilots):
    wb=Workbook()
    wb.remove(wb.active)
    def sheet(name,headers,body,widths):
        return workbook_table(wb,name,headers,([safe(v) for v in row] for row in body),widths)
    sheet("E完整分类树",["原树编号","助记前缀","父编号","层级","中文","英文","路径","定义","纳入范围","排除范围","末端"],
          [[k,v["number"],v["parent_id"],v["level"],v["name_zh"],v["name_en"],v["path_zh"],v["definition"],
            v["inclusion_scope"],v["exclusion_scope"],"是" if v["is_leaf"] else ""] for k,v in sorted(nodes.items())],
          [19,30,18,9,27,35,59,62,44,44,9])
    sheet("末端主题与数据类型",["末端编号","完整路径","研究问题","观测或表示单位","候选类型","范围及关联说明"],
          [[r["id"],r["path"],r["question"],r["unit"],join_or_blank([types[k]["id"]+" "+types[k]["name"] for k in r["types"]] or r["auxiliary"]),
            join_or_blank([r.get("scope")])] for r in rows],
          [20,61,53,42,55,68])
    sheet("数据类型目录",["类型ID","类型名称","适用的E末端","观测或表示单位","最少需获取","可支持科研任务","入口数量"],
          [[t["id"],t["name"],join_or_blank(t["leaf"]),join_or_blank(t["unit"]),
            join_or_blank(t["minimum"]),join_or_blank(t["use"]),len(t["urls"])]
           for t in sorted(types.values(),key=lambda t:t["id"])],
          [15,28,52,50,65,60,13])
    sheet("平台与获取",["类型ID","类型","发布方或平台","资源名","具体入口","资源角色","获取状态"],
          [[t["id"],t["name"],x["publisher"],x["title"],x["url"],x["role"],x["access"]]
           for t in sorted(types.values(),key=lambda t:t["id"]) for x in (t["links"] or [
             dict(publisher="",title="适配的公开入口待补",url="",role="待补或受限",access="待定")])],
          [15,30,29,46,58,28,37])
    sheet("E标签字典",["字段","含义","使用规则","填报要求"],FIELDS,[24,47,60,25])
    sheet("两个真实数据集标注",
          ["样例","资产名称","发布者","版本标识","发行版本","E节点","短助记分类号","E路径","数据类型","对象","观测单位",
           "规模与分母","采样或测量","格式","访问","许可","数据来源性质","类型专属字段","用法","用途与限制","知识关联","具体获取","关联入口"],
          [[a["id"],a["title"],a["publisher"],a["identity"],a["release"],a["E"]["node"],a["tag"],a["E"]["path"],
            a["type_name"],a["object"],a["unit"],a["count"],a["context"],a["formats"],a["access"],a["rights"],
            a["source_role"],a["special"],a["search"],a["purpose"],a["related"]["type"]+"｜"+a["related"]["target"],a["download"],a["related"]["url"]]
           for a in pilots],
          [14,31,30,35,32,18,35,58,32,40,49,35,51,21,44,39,27,64,63,62,49,60,54])
    path=SUBMISSION/FILENAMES["workbook"]
    wb.save(path)
    book=load_workbook(path)
    assert book["E完整分类树"].max_row==333 and book["末端主题与数据类型"].max_row==222
    assert book["两个真实数据集标注"].max_row==3 and book["两个真实数据集标注"]["V2"].hyperlink
    assert book["两个真实数据集标注"]["W3"].hyperlink
    assert set(book.sheetnames)=={"E完整分类树","末端主题与数据类型","数据类型目录","平台与获取","E标签字典","两个真实数据集标注"}
    book.close()


def build_examples(pilots):
    chunks=[]
    for a in pilots:
        chunks.append(f'### {a["id"]} · {a["title"]}')
        chunks.append(a["search"]+a["purpose"])
        chunks.append(md_table(["字段","标注值"],[
            ("标识与版本",a["identity"]+" · "+a["release"]),
            ("E路径与分类号",a["E"]["path"]+" · "+a["tag"]),
            ("对象与观测单位",a["object"]+"。"+a["unit"]),
            ("规模与分母",a["count"]),("专属标签",a["special"]),
            ("格式、访问与许可",a["formats"]+"。"+a["access"]+"。"+a["rights"]),
            ("文件或规程关联",a["related"]["type"]+" · "+f'[ {a["related"]["target"]} ]({a["related"]["url"]})'),
        ]))
        chunks.append(f'[打开官方获取入口]({a["download"]})')
    return "\n\n".join(chunks)


def build_pdf(md, name):
    with tempfile.TemporaryDirectory() as td:
        td=Path(td)
        mp=td/"source.md"
        mp.write_text(md,encoding="utf-8")
        css=HERE/"print.css"
        hp=td/"page.html"
        subprocess.run(["pandoc","-f","gfm","-t","html5","--standalone","--embed-resources","--metadata","pagetitle=生命科学关键数据集建设",
                        "--css",str(css),str(mp),"-o",str(hp)],check=True)
        with sync_playwright() as p:
            with p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"]) as browser:
                page=browser.new_page()
                page.set_content(hp.read_text(),wait_until="load")
                page.pdf(path=SUBMISSION/name,prefer_css_page_size=True,print_background=True)
    return PdfReader(SUBMISSION/name)


def web(nodes, rows, types, pilots):
    rowmap={row["id"]:row for row in rows}
    tree=[dict(id=k,parent=n["parent_id"],title=n["name_zh"],english=n["name_en"],code=n["number"],
               path=n["path_zh"],definition=n["definition"],include=n["inclusion_scope"],
               exclude=n["exclusion_scope"],leaf=n["is_leaf"],
               types=[types[t]["id"]+" "+types[t]["name"] for t in rowmap.get(k,{}).get("types",[])],
               question=rowmap.get(k,{}).get("question",""),
               unit=rowmap.get(k,{}).get("unit","")) for k,n in nodes.items()]
    tree_json=json.dumps(tree,ensure_ascii=False).replace("<","\\u003c")
    demo_json=json.dumps(pilots,ensure_ascii=False).replace("<","\\u003c")
    for fn,data in (("tree",tree_json),("demo",demo_json)):
        v=(HERE/(fn+"_template.html")).read_text(encoding="utf-8").replace("__DATA__",data)
        (SUBMISSION/FILENAMES[fn]).write_text(v,encoding="utf-8")
    with sync_playwright() as p:
        with p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"]) as browser:
            page=browser.new_page()
            page.set_content((SUBMISSION/FILENAMES["tree"]).read_text(),wait_until="load")
            page.locator("#expand").click()
            assert page.locator("#tree button.node").count()==332
            page.locator("#query").fill("E.MEC.HER.GNO")
            assert page.locator("button.node[data-id='E01.01.01.01']").count()==1
            page.locator("button.node[data-id='E01.01.01.01']").click()
            assert "参考基因组" in page.locator("#detail").inner_text()
            page.set_content((SUBMISSION/FILENAMES["demo"]).read_text(),wait_until="load")
            assert page.locator("article.asset").count()==2
            page.locator("#query").fill("心电")
            assert page.locator("article.asset").count()==1
            page.locator("article.asset summary").click()
            assert page.locator("article.asset a.related").get_attribute("href")==pilots[0]["related"]["url"]
            assert page.locator("article.asset .download").get_attribute("href")==pilots[0]["download"]
            page.locator("#query").fill("")
            page.locator("#domain").select_option("E02")
            assert page.locator("article.asset").count()==1
            assert page.locator("article.asset .download").get_attribute("href")==pilots[1]["download"]
            page.set_viewport_size({"width":390,"height":820})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--batches",type=Path,default=HERE/"batches")
    parser.add_argument("--drafts",type=Path,default=HERE)
    args=parser.parse_args()
    nodes=get_numbers("E")
    rows,sources=load_batches(args.batches,nodes)
    add_pilot_types(rows,sources)
    add_access_supplements(rows,sources,args.batches)
    aliases=read_json(HERE/"aliases.json") if (HERE/"aliases.json").exists() else {}
    merge_review=read_json(HERE/"merge_review.json")
    excluded={(row["leaf"],name) for row in merge_review["exclude_from_scientific_type_count"] for name in row["names"]}
    rowviews,types,details=build_catalog(rows,sources,nodes,aliases,excluded)
    pilots=get_pilots(types)
    assert len(nodes)==332 and sum(bool(n["is_leaf"]) for n in nodes.values())==221
    assert len({n["number"] for n in nodes.values()})==332
    assert set(r["id"] for r in rowviews)=={k for k,n in nodes.items() if n["is_leaf"]}
    views_sources={u for t in types.values() for u in t["urls"]}
    refs_missing=sorted(views_sources-set(sources))
    assert not refs_missing, refs_missing
    access_by_type=Counter("有可定位入口" if any(x["checked"] for x in t["links"])
                           else "仅标准或研究参考" if any(x["role"]=="标准或研究参考" for x in t["links"])
                           else "待补或受限" for t in types.values())
    book_rows=Counter(r["id"][:3] for r in rowviews)
    by_domain=defaultdict(set)
    for row in rowviews:
        for key in row["types"]:
            by_domain[row["id"][:3]].add(key)
    rows_with_type=sum(bool(row["types"]) for row in rowviews)
    rows_with_catalog_entry=sum(any(x["checked"] for k in row["types"] for x in types[k]["links"]) for row in rowviews)
    portal_rows=[]
    for item in E_CRITERIA:
        key=item[0]
        if key=="E00":continue
        selections={}
        for t in types.values():
            if any(node.startswith(key) for node in t["leaf"]):
                for src in t["links"]:
                    if src["role"].startswith("官方"):
                        selections.setdefault(src["publisher"],(t["name"],src))
        portal_rows.append([key, " · ".join(f'{name} [{src["title"]}]({src["url"]})'
                                             for name,src in list(selections.values())[:2])
                            or "同一类型的具体获取入口仍待确认"])
    report=args.drafts/"report_draft.md"
    guide=args.drafts/"guide_draft.md"
    addenda={
        "__TYPE_COUNT__":str(len(types)), "__TYPE_WITH_SOURCE__":str(access_by_type["有可定位入口"]),
        "__TYPE_OPEN__":str(access_by_type["待补或受限"]), "__TYPE_REFERENCE__":str(access_by_type["仅标准或研究参考"]),
        "__LEAF_COUNT__":str(len(rows)), "__KEY_PORTALS__":md_table(["E类","数据类型及官方获取示例"],portal_rows),
        "__LEAF_SCOPE_ONLY__":str(221-rows_with_type), "__LEAVES_WITH_TYPE__":str(rows_with_type), "__LEAVES_WITH_SOURCE__":str(rows_with_catalog_entry),
        "__E_CRITERIA__":md_table(["一级节点","科学问题","归类判据","边界"],[[r[0]+" · "+r[1],r[2],r[3],r[4]] for r in E_CRITERIA]),
        "__E_RULES__":"\n".join(f"{n}. **{title}**　{desc}" for n,(title,desc) in enumerate(RULES,1)),
        "__FIELDS__":md_table(["字段","含义","使用规则","要求"],FIELDS),
        "__COVERAGE__":md_table(["E 类","末端主题","涉及的数据类型"],[[r[0],book_rows[r[0]],len(by_domain[r[0]])] for r in E_CRITERIA]),
        "__EXAMPLES__":build_examples(pilots),
    }
    SUBMISSION.mkdir(exist_ok=True)
    xlsx(nodes,rowviews,types,details,pilots)
    web(nodes,rowviews,types,pilots)
    report_text=report.read_text(encoding="utf-8")
    for k,v in addenda.items():
        report_text=report_text.replace(k,v)
    assert not re.search(r"__[A-Z_]+__",report_text)
    rd=build_pdf(report_text,FILENAMES["report"])
    texts=[unicodedata.normalize("NFKC", p.extract_text() or "") for p in rd.pages]
    markers={
        "__PAGE_E__":"02 E 标签体系",
        "__PAGE_DATA__":"03 数据需求和获取",
        "__PAGE_PILOTS__":"04 真实数据集示范",
        "__PAGE_REVIEW__":"05 研究过程和 AI",
    }
    gd=guide.read_text(encoding="utf-8")
    for k,title in markers.items():
        pages=[i for i,t in enumerate(texts,1) if re.sub(r"\s+","",title) in re.sub(r"\s+","",t)]
        assert pages,(title,texts[0][:320])
        gd=gd.replace(k,str(pages[0]))
    assert not re.search(r"__[A-Z_]+__",gd)
    guide_pdf=build_pdf(gd,FILENAMES["guide"])
    assert len(guide_pdf.pages)==1
    assert len(rd.pages)>=4
    first=texts[0]
    assert all(k in first for k in ("问题一","问题二","问题三"))
    overview=first.split("问题一",1)[1].split("02 E 标签体系",1)[0]
    q1,qrest=overview.split("问题二",1)
    q2,q3=qrest.split("问题三",1)
    assert "获取" in q1 and "标签" in q2 and "AI" in q3
    assert all(a["title"] in "".join(texts) for a in pilots)
    assert len([p for p in SUBMISSION.iterdir() if p.is_file()])==5
    write_json(HERE/"internal_catalog.json",dict(version=VERSION,baseline=BASE,rows=rowviews,types=types,sources=sources,
                                                 details=details,pilot_ids=[a["identity"] for a in pilots]))
    data=dict(version=VERSION,baseline=BASE,total_leaves=221,total_nodes=332,
             theme_counts=dict(book_rows),leaf_scope_only=221-rows_with_type,
             research_rows_with_candidate_types=rows_with_type,rows_linked_to_checked_public_entries=rows_with_catalog_entry,
             type_count=len(types),types_by_access=dict(access_by_type),labeled_assets=len(pilots),
             checked_public_source_count=sum(reference_link(u,sources)["checked"] for u in views_sources),
             scoped_catalog_checks="pass",report_pages=len(rd.pages),guide_pages=1,
             unchanged_gates=["G2","G3","G4","G5"])
    write_json(HERE/"verification.json",data)
    print(json.dumps(data,ensure_ascii=False))


if __name__=="__main__":
    main()
