"""Normalize additional publisher classifications without combining their namespaces."""

from collections import defaultdict
import csv
import gzip
import json
import re

from openpyxl import load_workbook


def scopus_asjc(package, tables):
    evidence = "ASJC-WAYBACK-15181"
    body = package.raw(evidence).read_text()
    (rows,) = [table for table in tables(body).tables
               if table and table[0] == ["Code", "Field", "Subject area"]]
    groups = {}
    for i, (code, label, area) in enumerate(rows[1:], 2):
        if not re.fullmatch(r"[0-9]{4}", code):
            raise ValueError(f"Non-ASJC row {i}: {code}")
        locator = f"Elsevier help answer 15181 / table row {i} / {code}"
        if area not in groups:
            groups[area] = package.node(evidence, f"area/{area}", area, "broad_area",
                                        f"Elsevier help answer 15181 / Subject area / {area}")
        node = package.node(evidence, code, label, "classification", locator, code)
        package.edge(node, groups[area], evidence, locator, "listed_under_broad_class")
    if len(rows) != 335:
        raise ValueError(f"Expected 334 historical ASJC numeric codes, found {len(rows) - 1}")


def anzc_activity_objective(package):
    evidence = "ANZSRC-TOA"
    book = load_workbook(package.raw(evidence), read_only=True, data_only=True)
    try:
        for index, (label, definition) in enumerate(book["Table 1"].iter_rows(
                min_row=9, max_row=12, max_col=2, values_only=True), 9):
            package.node(evidence, label, label, "category", f"Table 1 row {index}", definition=definition)
    finally:
        book.close()

    evidence = "ANZSRC-SEO"
    book = load_workbook(package.raw(evidence), read_only=True, data_only=True)
    try:
        definitions = {}
        for one, two, _, definition in book["Table 4"].iter_rows(min_row=10, max_col=4, values_only=True):
            if definition and re.fullmatch(r"[0-9]{2}|[0-9]{4}", str(one or two)):
                definitions[str(one or two)] = definition.strip()
        for index, row in enumerate(book["Table 3"].iter_rows(min_row=11, max_col=4, values_only=True), 11):
            for column, value in enumerate(row[:3]):
                code = str(value)
                if not re.fullmatch(r"[0-9]{2}|[0-9]{4}|[0-9]{6}", code):
                    continue
                locator = f"Table 3 row {index} / {code}"
                definition = definitions.get(code)
                if definition:
                    locator += " / definition in Table 4"
                node = package.node(evidence, code, row[column + 1].strip(), "classification",
                                    locator, code, definition=definition)
                if len(code) > 2:
                    package.edge(node, f"ANZSRC-SEO:{code[:-2]}", evidence, locator)
                break
    finally:
        book.close()


def openalex(package):
    def read(group):
        evidence = f"OPENALEX-V2-{group.upper()}"
        with package.raw(evidence).open(encoding="utf-8", newline="") as stream:
            return evidence, list(csv.DictReader(stream))

    by_level = {}
    for plural, kind in (("domains", "domain"), ("fields", "field"), ("subfields", "subfield"), ("topics", "topic")):
        evidence, rows = read(plural)
        key = f"{kind}_id"
        by_level[kind] = {}
        for index, row in enumerate(rows, 2):
            code = row[key]
            label = row["display_name"]
            node = package.node(evidence, f"{kind}/{code}", label, kind,
                                f"{plural}.csv row {index} / {code}", code)
            by_level[kind][code] = node
            if kind == "topic":
                package.edge(node, by_level["subfield"][row["subfield_id"]], evidence,
                             f"topics.csv row {index} / subfield_id")
            elif kind in ("domain", "field"):
                by_level[kind][label] = node

    grouping = defaultdict(set)
    for index, row in enumerate(rows, 2):
        grouping[("field", row["field"])].add((row["domain"], "domain"))
        grouping[("subfield", row["subfield_id"])].add((row["field"], "field"))
    if any(len(targets) != 1 for targets in grouping.values()):
        raise ValueError("Conflicting OpenAlex parents in official topics CSV")
    proof = {}
    for index, row in enumerate(rows, 2):
        proof.setdefault(("field", row["field"]), index)
        proof.setdefault(("subfield", row["subfield_id"]), index)
    for (kind, key), targets in grouping.items():
        (parent, parent_kind), = targets
        package.edge(by_level[kind][key], by_level[parent_kind][parent], evidence,
                     f"topics.csv row {proof[(kind, key)]} / {kind} and {parent_kind} columns")


def obo_term_blocks(stream):
    current = None
    for line in stream:
        line = line.rstrip("\n")
        if line.startswith("[") and line.endswith("]"):
            if current is not None:
                yield current
            current = defaultdict(list) if line == "[Term]" else None
        elif current is not None:
            key, sep, value = line.partition(": ")
            if sep:
                current[key].append(value)
    if current is not None:
        yield current


def gene_ontology(package):
    evidence = "GO-BASIC"
    with gzip.open(package.raw(evidence), "rt", encoding="utf-8") as stream:
        terms = list(obo_term_blocks(stream))
    ids = {}
    for fields in terms:
        code, = fields["id"]
        label, = fields["name"]
        namespace, = fields["namespace"]
        raw_def = next(iter(fields.get("def", [])), "")
        match = re.match(r'^"((?:[^"\\]|\\.)*)"', raw_def)
        definition = re.sub(r'\\(["\\])', r'\1', match.group(1)) if match else None
        ids[code] = package.node(evidence, code, label, namespace, f"[Term] / id: {code}", code,
                                 fields.get("is_obsolete") == ["true"], definition=definition)
    for fields in terms:
        code, = fields["id"]
        for value in fields.get("is_a", []):
            parent = value.split()[0]
            package.edge(ids[code], ids[parent], evidence, f"{code} / is_a: {parent}")


def ncbi_taxonomy(package):
    evidence = "NCBI-TAXONOMY-LINEAGES"
    response = json.loads(package.raw(evidence).read_bytes())
    reports = [row["taxonomy"] for row in response["reports"]]
    for taxon in reports:
        code = str(taxon["tax_id"])
        name = taxon["current_scientific_name"]["name"]
        kind = taxon.get("rank") or "rank_unspecified"
        package.node(evidence, code, name, kind, f"reports[].taxonomy.tax_id={code}", code)
    for taxon in reports:
        chain = taxon.get("parents", [])
        if chain:
            code, parent = taxon["tax_id"], chain[-1]
            package.edge(f"NCBI-TAXONOMY:{code}", f"NCBI-TAXONOMY:{parent}", evidence,
                         f"reports[].taxonomy.tax_id={code} / last parents entry={parent}")
