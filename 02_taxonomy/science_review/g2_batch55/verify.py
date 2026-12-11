"""Replay the bounded 300307 agricultural water-environment proposal."""

import argparse
import hashlib
from html import unescape
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "189c36aead0c1144cc37990d8d80852997cb765a"
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")


def load(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


class Metadata(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.fields = {}
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attributes):
        pairs = dict(attributes)
        if tag == "meta" and "name" in pairs and "content" in pairs:
            plain = re.sub(r"<[^>]*>", " ", unescape(pairs["content"]))
            self.fields[pairs["name"]] = " ".join(plain.lower().split())


def verify_original(bodies, cells):
    from openpyxl import load_workbook

    table = load_workbook(BytesIO(bodies["ABS_FOR_WORKBOOK"]), data_only=True, read_only=True)
    try:
        for address, value in cells.items():
            sheet, cell = address.split("!")
            check(table[sheet][cell].value == value, address)
    finally:
        table.close()
    hess = Metadata(bodies["HESS_RIVER_OBS"]).fields
    mdpi = Metadata(bodies["WATER_LAND_COVER_OBS"]).fields
    crossref = json.loads(bodies["WATER_LAND_COVER_CROSSREF"])["message"]
    check("livestock density" in hess["citation_abstract"] and
          "median visual water clarity was best predicted inversely by areal coverage of intensively managed pastures"
          in hess["citation_abstract"], "HESS scope and association")
    check(hess["citation_publication_date"] == "2017/02/23", "HESS publication")
    check("plantation forestry and livestock grazing" in mdpi["citation_title"] and
          "turbidity, and visual clarity" in mdpi["citation_abstract"], "Water context and outcome")
    check(crossref["DOI"] == "10.3390/w8100436" and
          crossref["published"]["date-parts"] == [[2016, 10, 4]], "Water publisher deposit")


def verify_receipts(record, directory):
    sources = {source["id"]: source for source in record["official_sources"]}
    check(len(sources) == len(record["official_sources"]) == 4, "four original responses")
    original = {}
    for key, source in sources.items():
        check(source["http_status"] == 200 and source["response_bytes"] > 0 and
              len(bytes.fromhex(source["sha256"])) == 32 and not source["response_in_repository"], key)
        if directory:
            body = (directory / f"{key}.raw").read_bytes()
            check(len(body) == source["response_bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"], key)
            original[key] = body
    cells = record["anzsrc_cells"]
    check(cells["Table 3!B36"] == 3003 and cells["Table 3!C36"] == "Animal production", "authority group")
    check(cells["Table 3!C43"] == 300307 and
          cells["Table 3!D43"].strip() == "Environmental studies in animal production", "authority endpoint")
    check(cells["Contents!A2"].endswith("2020") and cells["Contents!A4"].endswith("24 October 2025"),
          "distinguish classification edition and workbook date")
    if directory:
        verify_original(original, cells)
    return sources


def verify_candidate(review):
    tree = json.loads(git(review["tree_path"]))
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    check(tree["g2"] == review["g2"] == "open", "gate open")
    check(tree["version"] == review["candidate_version"], "candidate version")
    for key, record in review["pinned_nodes"].items():
        node = nodes[key]
        selected = {field: node[field] for field in SCOPE_FIELDS}
        encoded = json.dumps(selected, sort_keys=True, ensure_ascii=False).encode()
        check(node["parent_id"] == record["parent"] and
              hashlib.sha256(encoded).hexdigest() == record["scope_sha256"], key)
    check(nodes["A08.04.02"]["parent_id"] == "A08.04", "A parent")
    check(nodes["E04.05.01.02"]["parent_id"] == "E04.05.01" and
          nodes["E04.05.01"]["parent_id"] == "E04.05", "E parents")
    check(hashlib.sha256(git(review["previous_gap_path"])).hexdigest() == review["previous_gap_sha256"],
          "previous authority gap unchanged")
    seen = set()
    for delta in review["candidate_deltas"]:
        node, field = delta["node"], delta["field"]
        check((node, field) not in seen and field in SCOPE_FIELDS, "unique proposed field")
        check(nodes[node][field] == delta["before"] != delta["candidate_after"], f"{node}/{field}")
        if field == "candidate_exclusion":
            check(delta["candidate_after"].startswith(delta["before"]), "retain existing exclusions")
        seen.add((node, field))
    check(len(seen) == 12, "two leaf and three ancestor proposals")


def classify(case):
    if case["primary"] == "receiver":
        return {"paired": "paired_production_association", "mixed": "mixed_production_association"}[case["link"]]
    return {
        "context": "agro_scope_unconfirmed",
        "resources": "resource_role_only",
        "animal": "animal_role_only",
        "natural": "review_ecosystem_role",
        "unknown": "identity_pending",
    }[case["primary"]]


def run(response_directory):
    review = load("review.json")
    record = load("source_receipts.json")
    check(review["baseline"] == record["baseline"] == BASELINE, "fixed baseline")
    sources = verify_receipts(record, response_directory)
    verify_candidate(review)
    check(review["authority"]["relationship"] == "related_candidate_only" and
          not review["authority"]["formal_equivalence"], "no authority equivalence")
    cases = review["publication_cases"]
    check([case["evidence_level"] for case in cases] ==
          ["agricultural_land_use_association_proxy", "mixed_production_landscape_association"], "bounded evidence")
    for case in cases:
        check(case["publication_role"] == "original_observational_results_article" and
              all(sources[key]["doi"] == case["doi"] for key in case["sources"]), case["id"])
    check(review["existing_non_outcome"]["evidence_level"] == "resource_use_estimate" and
          review["existing_non_outcome"]["excluded_from_receiver_outcome"], "resource estimate exclusion")
    fixtures = {}
    for case in review["synthetic_fixtures"]:
        result = classify(case)
        check(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    no_action = ("apply_candidate_deltas", "new_codes", "formal_node_closures", "scientific_payloads_fetched")
    check(not any(review[key] for key in no_action) and record["scientific_payloads_fetched"] == 0, "shadow scope only")
    return {
        "result": "passed_bounded_animal_production_ambient_water_scope_replay", "baseline": BASELINE,
        "authority": "ANZSRC 2020:300307", "official_response_count": len(sources),
        "observational_articles": [case["doi"] for case in cases],
        "bounded_candidate_paths": review["routing"]["bounded_production_receiver_candidate"],
        "proposed_field_count": len(review["candidate_deltas"]),
        "unverified": ["animal_only_attribution", "soil_scope", "air_scope", "formal_equivalence"],
        "synthetic_fixtures": fixtures, "affected_live_fields": 0, "formal_node_closures": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optionally verify source byte hashes and anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
