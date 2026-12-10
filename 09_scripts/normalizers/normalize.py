"""Normalize archived classifications without interpreting cross-system equivalence."""

import argparse
from collections import Counter
import gzip
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from openpyxl import load_workbook

from additional_sources import anzc_activity_objective, gene_ontology, ncbi_taxonomy, openalex, scopus_asjc

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "01_research/classification_standards"
REGISTRY = ROOT / "07_evidence/evidence_registry.json"
OUTPUT = BASE / "normalized"


def read_json(path):
    return json.loads(path.read_bytes())


def clean(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


class Tables(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None


class Package:
    def __init__(self):
        self.evidence = {row["id"]: row for row in read_json(REGISTRY)["evidence"]}
        self.nodes = {}
        self.edges = []
        self.observations = {}

    def raw(self, evidence):
        return ROOT / self.evidence[evidence]["path"]

    def node(self, evidence, local_id, label, kind, locator, code=None, deprecated=None, system=None, definition=None):
        entry = self.evidence[evidence]
        system = system or entry["system"]
        identifier = f"{system}:{local_id}"
        if identifier in self.nodes:
            raise ValueError(f"Duplicate classification node {identifier}")
        self.nodes[identifier] = {
            "id": identifier, "system": system, "version": entry["version"], "label": label,
            "source_code": code, "kind": kind, "deprecated": deprecated,
            "evidence_id": evidence, "locator": locator,
        }
        if definition:
            self.nodes[identifier]["definition"] = definition
        return identifier

    def edge(self, child, parent, evidence, locator, relation="is_child_of"):
        self.edges.append({
            "child_id": child, "parent_id": parent, "relation": relation,
            "evidence_id": evidence, "locator": locator,
        })


def oecd(package, evidence, start, end):
    text = subprocess.check_output(["pdftotext", "-layout", str(package.raw(evidence)), "-"], text=True)
    extract = text.split(start, 1)[1].split(end, 1)[0]
    nodes = {}
    for line in extract.splitlines():
        for match in re.finditer(r"(?:^|\s{8,})([1-6](?:\.\d+|\.)) ([^\n]+?)(?=\s{8,}[1-6]\.\d+ |$)", line):
            code, label = match.groups()
            code = code.rstrip(".")
            if not label.strip() or (evidence == "FOS-2007" and len(code) == 1 and not re.fullmatch(
                    r"Natural sciences|Engineering and technology|Medical and Health sciences|Agricultural sciences|Social sciences|Humanities", label.strip())):
                continue
            if code == "2.2" and evidence == "FORD-2015":
                label += " information engineering"
            locator = f"{start.strip()} / {code}"
            nodes[code] = package.node(evidence, code, label.strip(), "classification", locator, code)
            if "." in code:
                package.edge(nodes[code], nodes[code.split(".")[0]], evidence, locator)
    if len(nodes) != 48:
        raise ValueError(f"{evidence}: expected 6 broad and 42 second-level entries, found {len(nodes)}")


def wos(package, evidence, grouped):
    row = read_json(package.raw(evidence))["article"]
    table, = Tables(row["body"]).tables
    parent_ids = []
    if grouped:
        for col, label in enumerate(table[0], 1):
            parent_ids.append(package.node(evidence, label, label, "broad_area",
                                           f"article {row['id']}, header column {col}"))
    for index, cells in enumerate(table[1:], 2):
        for col, label in enumerate(cells, 1):
            if not label:
                continue
            locator = f"article {row['id']}, table row {index} column {col}"
            local_id = f"{table[0][col - 1]} / {label}" if grouped else label
            child = package.node(evidence, local_id, label, "classification", locator)
            if grouped:
                package.edge(child, parent_ids[col - 1], evidence, locator)


def mesh(package, evidence):
    version = evidence.removeprefix("MESH-")
    assignments = {}
    with gzip.open(package.raw(evidence), "rb") as xml:
        for _, record in ET.iterparse(xml, events=("end",)):
            if record.tag != "DescriptorRecord":
                continue
            ui = record.findtext("DescriptorUI")
            label = record.findtext("DescriptorName/String")
            note = record.findtext("ConceptList/Concept[@PreferredConceptYN='Y']/ScopeNote")
            descriptor = package.node(evidence, f"{version}:{ui}", label, "descriptor", f"DescriptorUI={ui}", ui,
                                      definition=note)
            for tree in record.findall("TreeNumberList/TreeNumber"):
                assignments.setdefault(tree.text, []).append((ui, label, descriptor))
            record.clear()
    positions = {}
    for position, items in assignments.items():
        labels = {label for _, label, _ in items}
        label = next(iter(labels)) if len(labels) == 1 else position
        locator = f"TreeNumber={position}"
        child = package.node(evidence, f"{version}:{position}", label, "tree_position", locator, position)
        positions[position] = child
        for ui, _, descriptor in items:
            package.edge(child, descriptor, evidence, f"DescriptorUI={ui} / {locator}", "position_of")
    missing_parents = []
    for position, child in positions.items():
        if "." not in position:
            continue
        parent = position.rsplit(".", 1)[0]
        if parent in positions:
            package.edge(child, positions[parent], evidence, f"TreeNumber={position}")
        else:
            missing_parents.append({"tree_number": position, "parent_prefix": parent})
    package.observations[evidence] = {
        "shared_tree_numbers": {key: [ui for ui, _, _ in items] for key, items in assignments.items() if len(items) > 1},
        "missing_immediate_tree_prefix": missing_parents,
    }


def edam(package, evidence):
    ns = {
        "owl": "http://www.w3.org/2002/07/owl#",
        "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
        "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    }
    about = f'{{{ns["rdf"]}}}about'
    resource = f'{{{ns["rdf"]}}}resource'
    root = ET.parse(package.raw(evidence)).getroot()
    classes = {}
    for item in root.findall("owl:Class", ns):
        iri = item.get(about, "")
        if not re.fullmatch(r"https?://edamontology\.org/[a-z]+_\d+", iri):
            continue
        label = item.findtext("rdfs:label", namespaces=ns)
        code = iri.rsplit("/", 1)[1]
        deprecated = item.findtext("owl:deprecated", namespaces=ns) == "true"
        definition = item.findtext("{http://www.geneontology.org/formats/oboInOwl#}hasDefinition")
        identifier = package.node(evidence, code, label, "owl_class", iri, code, deprecated, definition=definition)
        classes[iri] = (identifier, item)
    for iri, (child, item) in classes.items():
        for parent in item.findall("rdfs:subClassOf", ns):
            target = parent.get(resource)
            if target in classes:
                package.edge(child, classes[target][0], evidence, f"{iri} rdfs:subClassOf {target}")


def institutions(package):
    pku = package.raw("PKU-LIFE").read_text()
    sentence = re.search(r"学院现拥有([^，]+)5个国家重点学科，([^。]+)8个博士学位授权一级学科", pku)
    for index, (text, kind) in enumerate(zip(sentence.groups(), ["key_discipline", "doctoral_field"]), 1):
        labels = re.split(r"、(?![^（]*）)", text.replace("和生物化学", "、生物化学") if index == 1 else text)
        for label in labels:
            package.node("PKU-LIFE", f"{kind}/{label}", label, kind, f"学院介绍 / {sentence.group(0)}")
    cas = package.raw("CAS-IBP").read_text()
    for label_html in re.findall(r'<div class="info-title"><span>([^<]*(?:<br\s*/?>[^<]*)?)</span></div>', cas):
        label = re.sub(r"<br\s*/?>", "", label_html)
        if "全国重点实验室" in label:
            package.node("CAS-IBP", label, label, "research_unit", f"主页 / 重点实验室 / {label}")
    mit = package.raw("MIT-BIOLOGY").read_text()
    for url, title in re.findall(r'class="research-item" href="([^"]+)">.*?<h2>(.*?)</h2>', mit, re.S):
        package.node("MIT-BIOLOGY", url.rsplit("/", 2)[-2], clean(title), "research_area", url)
    embl = package.raw("EMBL-RESEARCH").read_text()
    section = embl.split(">Research Units</h2>", 1)[1].split("</ul>", 2)
    for url, title in re.findall(r'class="vf-list__link" href="([^"]+)">(.*?)</a>', "</ul>".join(section[:2]), re.S):
        package.node("EMBL-RESEARCH", url.removesuffix("/").rsplit("/", 1)[-1], clean(title),
                     "research_unit", url)


def nsfc_index(package):
    evidence = "NSFC-2026"
    html = package.raw(evidence).read_text()
    links = re.findall(r'<a href="([^"]+/4002/\d+\.html)"[^>]*>\s*([ABCDEFGHT])\.\s*([^<]+)</a>', html)
    if len(links) != 9:
        raise ValueError("Official NSFC index no longer lists nine departments")
    for path, code, label in links:
        package.node(evidence, code, label.strip(), "department", path, code)


def scopus(package):
    evidence = "SCOPUS-SUBJAREA"
    if evidence not in package.evidence:
        return
    html = package.raw(evidence).read_text()
    groups = {}
    term_prefix = "Subject Area search for "
    for table in Tables(html).tables:
        for row in table:
            if len(row) != 5:
                continue
            criterion, term = row[1:3]
            if criterion.startswith("SUBJAREA("):
                criterion, term = term, criterion
            formula = re.fullmatch(r"SUBJAREA\(([A-Z]{4})\)", term)
            if not formula or not criterion.startswith(term_prefix):
                continue
            group = row[0]
            if group not in groups:
                groups[group] = package.node(evidence, group, group, "broad_area",
                                             f"Advanced search / Subject Areas / {group}")
            label = criterion.removeprefix(term_prefix)
            code, = formula.groups()
            locator = f"Advanced search / Subject Areas / {term}"
            child = package.node(evidence, code, label, "search_subject_area", locator, code)
            package.edge(child, groups[group], evidence, locator)



def anzsrc(package):
    evidence = "ANZSRC-FOR-XLSX"
    book = load_workbook(package.raw(evidence), read_only=True, data_only=True)
    try:
        definitions = {}
        for a, b, _, definition in book["Table 4"].iter_rows(min_col=1, max_col=4, min_row=10, values_only=True):
            if definition and re.fullmatch(r"\d{2}|\d{4}", str(a or b)):
                definitions[str(a or b)] = definition.strip()
        for index, row in enumerate(book["Table 3"].iter_rows(min_col=1, max_col=4, min_row=11, values_only=True), 11):
            code_column = next((col for col, value in enumerate(row[:3])
                                if re.fullmatch(r"\d{2}|\d{4}|\d{6}", str(value))), None)
            if code_column is None:
                continue
            code = str(row[code_column])
            label = row[code_column + 1].strip()
            locator = f"Table 3 row {index} / {code}"
            definition = definitions.get(code)
            if definition:
                locator += " / definition in Table 4"
            child = package.node(evidence, code, label, "classification", locator, code, definition=definition)
            if len(code) > 2:
                package.edge(child, f"ANZSRC-FOR:{code[:-2]}", evidence, locator)
    finally:
        book.close()


def education_directory(package):
    evidence = "MOE-PDF-HUDONG"
    output = subprocess.check_output(["pdftotext", "-layout", str(package.raw(evidence)), "-"], text=True)
    for page, contents in enumerate(output.split("\f"), 1):
        for code, label in re.findall(r"^ *([0-9]{2}|[0-9]{4}) +([^\n]+)", contents, re.M):
            locator = f"PDF page {page} / {code}"
            label = label.strip().split("（可授", 1)[0].rstrip("*")
            kind = "discipline_group" if len(code) == 2 else (
                "degree_category" if int(code[2]) >= 5 else "discipline"
            )
            child = package.node(evidence, code, label, kind, locator, code)
            if len(code) == 4:
                package.edge(child, f"MOE-DISCIPLINES:{code[:2]}", evidence, locator)


def library_schedules(package):
    evidence = "CLC-FUDAN"
    class Codes(HTMLParser):
        def handle_data(self, text):
            term = " ".join(text.split())
            match = re.fullmatch(r"([QRS]\d{0,2}) (.*[一-鿿].*)", term)
            if not match or len(term) > 75:
                return
            code, label = match.groups()
            locator = f"第五版类目简表 / {code}"
            node = package.node(evidence, code, label, "classification_excerpt", locator, code)
            if len(code) > 1:
                package.edge(node, f"CLC:{code[0]}", evidence, locator, "listed_under_broad_class")

    Codes().feed(package.raw(evidence).read_text())

    for code in "QRST":
        evidence = f"LCC-OUTLINE-{code}"
        text = subprocess.check_output(["pdftotext", "-layout", str(package.raw(evidence)), "-"], text=True)
        page = text.split("\f", 1)[0]
        title = re.search(rf"CLASS {code} - (.+)", page).group(1).strip()
        top = package.node(evidence, code, title, "classification", f"PDF page 1 / Class {code}", code)
        for subclass, label in re.findall(r"^ *Subclass +([A-Z]+) +(.+)", page, re.M):
            if subclass == code:
                continue
            locator = f"PDF page 1 / Subclass {subclass}"
            sub = package.node(evidence, subclass, label.strip(), "classification", locator, subclass)
            package.edge(sub, top, evidence, locator)


def cambridge(package):
    evidence = "CAMBRIDGE-THEMES"
    text = package.raw(evidence).read_text()
    listing = text.split(">Explore our Research Themes</h2>", 1)[1].split("</ul>", 1)[0]
    for url, label in re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', listing):
        package.node(evidence, url.rsplit("/", 1)[-1], clean(label), "research_theme", url)


def transcribed(package):
    for row in read_json(BASE / "TRANSCRIPTIONS.json")["nodes"]:
        evidence, code, label, kind, locator = (
            row[key] for key in ("evidence_id", "code", "label", "kind", "locator")
        )
        child = package.node(evidence, code, label, kind, locator, code)
        if row.get("parent_code"):
            parent = f'{package.evidence[evidence]["system"]}:{row["parent_code"]}'
            package.edge(child, parent, evidence, locator)


def render(package):
    nodes = sorted(package.nodes.values(), key=lambda row: row["id"])
    edges = sorted(package.edges, key=lambda row: (row["child_id"], row["parent_id"], row["relation"]))
    counts = Counter(row["system"] for row in nodes)
    edge_counts = Counter(package.nodes[row["child_id"]]["system"] for row in edges)
    summary = {"nodes": len(nodes), "edges": len(edges), "observations": package.observations, "by_system": {
        key: {"nodes": value, "edges": edge_counts[key]} for key, value in sorted(counts.items())
    }}
    def ndjson(rows):
        return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    return {"nodes.jsonl": ndjson(nodes), "edges.jsonl": ndjson(edges),
            "summary.json": json.dumps(summary, ensure_ascii=False, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pkg = Package()
    oecd(pkg, "FORD-2015", "Table 2.2. Fields of R&D classification", "2.7. Examples of R&D")
    oecd(pkg, "FOS-2007", "THE REVISED FIELD OF SCIENCE AND TECHNOLOGY CLASSIFICATION", "ANNEX 2")
    wos(pkg, "WOS-CATEGORIES", grouped=False)
    wos(pkg, "WOS-AREAS", grouped=True)
    for version in ("2026", "2027"):
        mesh(pkg, f"MESH-{version}")
    edam(pkg, "EDAM-OWL")
    institutions(pkg)
    nsfc_index(pkg)
    scopus(pkg)
    scopus_asjc(pkg, Tables)
    transcribed(pkg)
    anzsrc(pkg)
    anzc_activity_objective(pkg)
    openalex(pkg)
    gene_ontology(pkg)
    ncbi_taxonomy(pkg)
    education_directory(pkg)
    library_schedules(pkg)
    cambridge(pkg)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, content in render(pkg).items():
        target = OUTPUT / name
        if args.check:
            if target.read_bytes() != content.encode():
                raise ValueError(f"Regenerated output differs: {name}")
        else:
            target.write_text(content, encoding="utf-8")
    print((OUTPUT / "summary.json").read_text(), end="")


if __name__ == "__main__":
    main()
