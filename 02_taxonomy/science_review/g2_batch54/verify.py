"""Replay metadata-level contrasts for the natural macro-ecology boundary."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "26f466fca40191530dc3278aa56ec75e5f17c841"
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")
PARENT = "E02.02.01"
SPECIES = f"{PARENT}.01"
COMMUNITY = f"{PARENT}.02"
DISTRIBUTION = f"{PARENT}.03"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_tree(review):
    tree = json.loads(git(review["tree_path"]))
    rows = {node["node_id"]: node for node in tree["nodes"]}
    require(tree["g2"] == review["g2"] == "open", "candidate gate")
    require(rows[PARENT]["parent_id"] == "E02.02", "macro parent")
    require(rows[PARENT]["child_ids"] == [SPECIES, COMMUNITY, DISTRIBUTION], "three macro leaf scopes")
    for node_id, pinned in review["pinned_node_fields"].items():
        node = rows[node_id]
        text = json.dumps({field: node[field] for field in SCOPE_FIELDS}, ensure_ascii=False, sort_keys=True)
        require(hashlib.sha256(text.encode()).hexdigest() == pinned["scope_sha256"], node_id)
        require(node["parent_id"] == pinned["parent"] and node["child_ids"] == pinned["children"], node_id)
    for filename, digest in review["upstream_checks"].items():
        require(hashlib.sha256(git(filename)).hexdigest() == digest, filename)
    pending_path = next(path for path in review["upstream_checks"] if "level_two_exclusion_trace_next" in path)
    pending = json.loads(git(pending_path))
    require("A12.04" in pending["current_positive_scope_unresolved"], "A12.04 scope remains open")
    rows = {str(row["row"]): row for row in map(json.loads, git(review["mapping_path"]).splitlines())}
    for row, fields in review["pinned_mapping_89_to_94"].items():
        require({key: rows[row][key] for key in fields} == fields, row)
        require(fields["usable_for_automatic_conversion"] is fields["exact_match_authorized"] is False, row)


def abstract(item):
    text = next(entry["description"] for entry in item["descriptions"] if entry["descriptionType"] == "Abstract")
    return " ".join(text.split()).lower()


def validate_original(record, bodies):
    dryad = bodies["DRYAD_FOREST_RECORD"]["data"]["attributes"]
    component = bodies["DRYAD_FOREST_V1"]["data"]["attributes"]
    version = bodies["DRYAD_PUBLISHER_V1"]
    published = bodies["DRYAD_PUBLISHER_META"]
    usgs = bodies["USGS_RESULTS_2024"]["data"]["attributes"]
    require(dryad["doi"] == "10.5061/dryad.53p48" and dryad["types"]["resourceTypeGeneral"] == "Dataset",
            "Dryad dataset versus component")
    require(any(link["relationType"] == "IsCitedBy" and link["relatedIdentifier"] == "10.1111/ecog.02306"
                for link in dryad["relatedIdentifiers"]), "article distinct from dataset")
    require(component["doi"] == "10.5061/dryad.53p48/1" and component["types"]["resourceTypeGeneral"] == "Other",
            "separate component identity")
    require(any(link["relationType"] == "IsPartOf" and link["relatedIdentifier"] == dryad["doi"]
                for link in component["relatedIdentifiers"]), "registered component relation")
    require(version["versionNumber"] == published["versionNumber"] == 1 and
            version["publicationDate"] == published["publicationDate"] == "2016-04-26",
            "publisher v1 date")
    require(published["_links"]["stash:version"]["href"] == "/api/v2/versions/16285", "version endpoint")
    require("species composition in an intensively sampled bird community" in abstract(dryad) and
            "not reflected in species diversity" in abstract(dryad), "comparative composition and diversity")
    require("estimates are derived for each species" in abstract(usgs) and "annual indices" in abstract(usgs),
            "USGS outputs were species results")
    require(usgs["publicationYear"] == 2025 and usgs["version"] is None and usgs["doi"] == "10.5066/p13nu2pr",
            "2024 coverage does not imply a 2024 release, an exact date, or a version")
    require(all(not item["original_response_in_git"] for item in record["sources"]), "only receipts persisted")


def verify_sources(record, response_directory):
    receipts = {item["id"]: item for item in record["sources"]}
    require(len(receipts) == len(record["sources"]) == 5, "five publisher and registry responses")
    bodies = {}
    for key, receipt in receipts.items():
        require(receipt["response_bytes"] > 0 and len(bytes.fromhex(receipt["response_sha256"])) == 32
                and receipt["http_status"] == 200, key)
        if response_directory:
            response = (response_directory / f"{key}.raw").read_bytes()
            require(len(response) == receipt["response_bytes"], key)
            require(hashlib.sha256(response).hexdigest() == receipt["response_sha256"], key)
            bodies[key] = json.loads(response)
    require(receipts["DRYAD_PUBLISHER_V1"]["explicit_version"] == 1 and
            receipts["DRYAD_PUBLISHER_V1"]["exact_publication_date"] == "2016-04-26", "Dryad receipt")
    require(receipts["USGS_RESULTS_2024"]["publication_year"] == 2025 and
            receipts["USGS_RESULTS_2024"]["explicit_version"] is None and
            receipts["USGS_RESULTS_2024"]["exact_publication_date"] is None, "USGS receipt limited")
    require([row["status"] for row in record["limitations"]] == ["HTTP 403", "read_timeout"], "failed endpoints")
    if response_directory:
        validate_original(record, bodies)
    return receipts


def run(response_directory):
    review = load("review.json")
    record = load("source_receipts.json")
    require(BASELINE == review["baseline"] == record["baseline"], "pinned baseline")
    require(review["unresolved_target_not_adjudicated"] == "A12.04" and review["focused_parent"] == PARENT, "review scope")
    verify_tree(review)
    sources = verify_sources(record, response_directory)
    assessments = review["scientific_scope_assessments"]
    require([item["supported_candidate"] for item in assessments] == [COMMUNITY, SPECIES], "sibling contrast")
    require([item["possible_a_route"] for item in assessments] == ["A06.03.02", "A06.03.01"], "A candidate contrast")
    require(all(not item["supports_a12_04"] and item["unverified_claims"] for item in assessments), "scoped support")
    require({source for item in assessments for source in item["identity_sources"]} == sources.keys(), "source trace")
    expected = {"community_composition": COMMUNITY, "cooccurrence": COMMUNITY, "independent_species_trends": SPECIES,
                "geography_context_only": None, "unresolved_primary_output": None, "performance_only": None}
    fixtures = {}
    for case in review["synthetic_fixtures"]:
        route = expected[case["role"]]
        require(route == case["expected_candidate"] and case["interaction_eligible"] is False, case["id"])
        require(case["id"] not in fixtures, "duplicate fixture")
        fixtures[case["id"]] = route
    no_change = ("scientific_payloads_fetched", "taxonomy_field_edits", "mapping_edits", "formal_node_closures",
                 "full_scope_approved", "automatic_conversion")
    require(not any(review[key] for key in no_change) and not record["scientific_payloads_fetched"], "scope kept")
    return {
        "result": "passed_natural_community_and_population_results_contrast",
        "baseline": BASELINE,
        "parent": PARENT,
        "positive_scoped_natural_releases": {item["supported_candidate"]: item["canonical_doi"] for item in assessments},
        "source_responses": len(sources),
        "sister_scope_not_adjudicated": DISTRIBUTION,
        "target_without_positive_adjudication": "A12.04",
        "interaction_full_scope_verified": False,
        "synthetic_fixtures": fixtures,
        "scientific_payloads_fetched": 0,
        "formal_node_closures": 0,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optionally verify original metadata response hashes and fields")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
