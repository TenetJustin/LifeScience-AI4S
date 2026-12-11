"""Replay observed forest structure and published management context without changing the tree."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "db7de5532c463cc47d5a8c5e5722845a694636cd"
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_tree(review):
    tree = json.loads(git(review["tree"]))
    nodes = {item["node_id"]: item for item in tree["nodes"]}
    check(tree["g2"] == review["g2"] == "open" and tree["version"] == review["candidate_version"],
          "same open research baseline")
    for node, pinned in review["pinned_nodes"].items():
        selected = {field: nodes[node][field] for field in SCOPE_FIELDS}
        stable = json.dumps(selected, sort_keys=True, ensure_ascii=False).encode()
        check(hashlib.sha256(stable).hexdigest() == pinned["scope_sha256"] and nodes[node]["parent_id"] == pinned["parent"],
              node)
    check(nodes["A08.08.02"]["parent_id"] == "A08.08" and nodes["E04.03.03.01"]["parent_id"] == "E04.03.03",
          "distinct production parents")
    check(nodes["E02.03.01"]["parent_id"] == "E02.03" and
          {nodes[key]["parent_id"] for key in ("E02.03.01.02", "E02.03.01.04")} == {"E02.03.01"},
          "ecology parent and separate cousins")
    check({nodes[key]["parent_id"] for key in ("A06.04.02", "A06.04.04")} == {"A06.04"}, "A ecology parents")
    mappings = {str(row["row"]): row for row in map(json.loads, git(review["mappings"]).splitlines())}
    check(set(review["pinned_mappings"]) == {"98", "171"}, "prior mapping scope")
    for row, expected in review["pinned_mappings"].items():
        check({key: mappings[row][key] for key in expected} == expected, row)
        check(expected["usable_for_automatic_conversion"] is expected["exact_match_authorized"] is False, row)
    for filename, digest in review["pinned_comparator_sources"].items():
        check(hashlib.sha256(git(filename)).hexdigest() == digest, filename)


def verify_original(source, response):
    body = json.loads(response)
    if source["role"] == "publisher_deposited_abstract":
        publication = body["message"]
        abstract = " ".join(re.sub(r"<[^>]*>", " ", unescape(publication["abstract"])).lower().split())
        check(all(anchor in abstract for anchor in source["safe_locators"]), source["id"])
        check(publication["DOI"] == source["doi"] and publication["publisher"] == source["publisher"], source["id"])
        check(publication["published-online"]["date-parts"][0] == source["registered_online_date"], source["id"])
    else:
        record, = body["response"]["docs"]
        check(record["doiId_s"] == source["doi"] and record["uri_s"] == source["institutional_record_uri"], source["id"])
        check(source["institutional_record_version"] == "v1" and not source["published_article_verified_by_deposit"],
              "repository version cannot establish a publication version")


def verify_receipts(record, original_responses):
    sources = {source["id"]: source for source in record["official_responses"]}
    check(len(sources) == len(record["official_responses"]) == 3, "two articles, one independent record")
    check([entry["role"] for entry in sources.values()] ==
          ["publisher_deposited_abstract", "publisher_deposited_abstract", "institutional_identity_only"], "evidence roles")
    for key, source in sources.items():
        check(source["http_status"] == 200 and source["response_bytes"] > 0 and
              len(bytes.fromhex(source["response_sha256"])) == 32, key)
        check(not source["full_text_loaded"] and not source["response_committed"], key)
        if original_responses:
            body = (original_responses / f"{key}.raw").read_bytes()
            check(len(body) == source["response_bytes"] and hashlib.sha256(body).hexdigest() == source["response_sha256"],
                  key)
            verify_original(source, body)
    check(sources["BEECH_LONG_CROSSREF"]["registered_online_date"] == [2011, 4, 13] and
          sources["WILEY_TEMPERATE_CROSSREF"]["registered_online_date"] == [2022, 3, 15], "fixed online dates")
    return sources


def classify(case):
    if case["role"] == "stand_state":
        if case["bound_scale"] == "landscape":
            return "review_landscape_scope"
        return "ecology_parent_pending_leaf"
    if case["role"] == "production":
        if case["production_result"]:
            return "review_forest_production"
        return "hold_production_claim"
    return {"ecological_response": "review_ecological_response", "governance": "governance_record_only",
            "mixed": "hold_primary_scope"}[case["role"]]


def run(original_responses):
    review = load("review.json")
    record = load("source_receipts.json")
    check(review["baseline"] == record["baseline"] == BASELINE, "fixed baseline")
    verify_tree(review)
    sources = verify_receipts(record, original_responses)
    stand, understory = review["publication_cases"]
    check(stand["classification"] == "ecology_parent_scope_leaf_pending" and
          stand["ecology_parent_paths"] == ["A06.04", "E02.03.01"], "stand is not landscape by default")
    check(understory["classification"] == "ecological_response_association_candidate" and
          understory["ecology_candidate_paths"] == ["A06.04.02", "E02.03.01.02"], "explicit ecological relationship")
    for case in review["publication_cases"]:
        check(all(sources[key]["doi"] == case["doi"] for key in case["source_ids"]), case["id"])
        check(not any(case[key] for key in ("validated_production_performance", "validated_landscape_scale", "verified_dataset")),
              case["id"])
    fixtures = {}
    for case in review["synthetic_cases"]:
        result = classify(case)
        check(result == case["expected"] and case["case"] not in fixtures, case["case"])
        fixtures[case["case"]] = result
    no_changes = ("mapping_edits", "candidate_field_edits", "asset_payloads_fetched", "formal_node_closures", "formal_acceptance")
    check(not any(review[k] for k in no_changes) and record["scientific_payloads_fetched"] == 0, "scope limited")
    return {
        "result": "passed_observed_stand_and_understory_boundary_replay",
        "baseline": BASELINE,
        "published_scope_comparators": [case["doi"] for case in review["publication_cases"]],
        "official_receipts": len(sources),
        "landscape_scope_verified": False,
        "direct_forest_management_performance_verified": False,
        "candidate_fields_changed": 0,
        "synthetic_fixtures": fixtures,
        "formal_node_closures": 0,
        "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optionally verify the original metadata response bytes")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
