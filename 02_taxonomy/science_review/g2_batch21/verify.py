"""Replay the spatial ecology boundary without downloading any assets."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PAIR = ["A06.04.04", "E02.03.01.04"]
DISTRIBUTION = ["A06.03.03", "E02.02.01.03"]
PROTECTION = ["A06.05.01", "E02.03.02.01"]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, name):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{name}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_patch(review, patch, nodes, maps):
    staged = {"m1_candidate_nodes": deepcopy(nodes), "mapping_proposals": deepcopy(maps)}
    touched = set()
    for edit in patch["changes"]:
        registry, key = edit["registry"], edit["id"]
        field, = edit["field"]
        check(key in PAIR or (registry, key, field) == ("mapping_proposals", 98, "scope_condition"), "patch scope")
        identity = (registry, key, field)
        item = staged[registry][key]
        check(identity not in touched and item[field] == edit["before"] != edit["after"], identity)
        item[field] = edit["after"]
        touched.add(identity)
    old = {str(row): maps[row] for row in (91, 95, 98, 99)}
    check(review["baseline_mappings"] == old, "preserved mapping snapshots")
    check((maps[98]["a"], maps[98]["e"]) == tuple(PAIR), "specified candidate pair")
    check(staged["mapping_proposals"][98]["proposed_relation"] == "conditional_same_scope", "conditional relation")
    check(staged["mapping_proposals"][98]["status"] == "under_scientific_review", "science not signed")
    check(staged["mapping_proposals"][98]["usable_for_automatic_conversion"] is False, "conversion guard")
    for row in patch["untouched_mappings"]:
        check(staged["mapping_proposals"][row] == maps[row], "unchanged neighbor")
    for key in PAIR:
        item = staged["m1_candidate_nodes"][key]
        check("空间配置" in item["candidate_definition"], key)
        check("推断性质" in item["candidate_inclusion"], key)
        check(item["candidate_exclusion"].startswith(nodes[key]["candidate_exclusion"]), key)
    historical, = patch["history_notes"]
    earlier = json.loads(at_commit(review["baseline"], "science_review/g2_batch7/review.json"))
    gedi = next(row for row in earlier["cases"] if row["id"] == "S17-GEDI-L4B-BIOMASS")
    check(gedi["primary_paths"] == [], "GEDI remains undecided")
    reference, = [item for item in gedi["cross_references"] if item["pair"] == PAIR]
    check(historical["relation"] == reference["relation"] == "related_candidate_theme" and
          historical["same_field"] is False, "prior cross-reference, not a same-field patch")
    return len(touched)


def verify_sources(review, manifest):
    sources = {row["id"]: row for row in manifest["sources"]}
    check(len(sources) == len(manifest["sources"]), "unique receipts")
    cases = {row["id"]: row for row in review["cases"]}
    check(len(cases) == len(review["cases"]), "unique real cases")
    check(set.union(*(set(row["sources"]) for row in cases.values())) == sources.keys(), "source references")
    for entry in sources.values():
        check(entry["http_status"] == 200 and entry["bytes"] > 0, entry["id"])
        check(re.fullmatch("[a-f0-9]{64}", entry["sha256"]) is not None, entry["id"])
        check(entry["locator"] and entry["observed"]["scope"], entry["id"])
    v1 = sources["GLOBAL_FRAG_FIGSHARE_V1"]["observed"]
    registry = sources["GLOBAL_FRAG_DATACITE_V1"]["observed"]
    main = cases["GLOBAL_FRAG_V1"]
    check(main["asset_doi"] == v1["doi"] == registry["doi"], "versioned index DOI")
    check(main["asset_version"] == v1["version"] == 1 and registry["version"] is None, "publisher version authority")
    check(main["published"] == v1["published"] and not v1["metadata_only_record"], "asset metadata")
    check(v1["raster_labels"] == ["FFI2000.tif", "FFI2020.tif"], "both declared raster endpoints")
    check(main["paths"] == PAIR and main["observation_type"] == "derived_spatial_index", "landscape outputs")
    fl = cases["FLII_ARTICLE_AND_SERVICE"]
    check(fl["asset_doi"] is fl["asset_version"] is None and fl["paths"] == [], fl["id"])
    check(fl["evidence_doi"] == sources["FLII_PAPER"]["observed"]["doi"], "paper ID")
    check(fl["evidence_doi"] != sources["FLII_CORRECTION_NATIVE"]["observed"]["doi"], "correction ID separate")
    sm = sources["FLII_REWILD_SERVICE"]["observed"]
    check(fl["map_service_id"] == sm["item_id"] and sm["type"] == "Map Service", "public map-service identity")
    check(sources["FLII_AUTHOR_FORM"]["anchors"], "download blocker acknowledged")
    collection = sources["LANDSAT_COLLECTION_DOI"]["observed"]
    ls = cases["LANDSAT8_9_C2_L2"]
    check(ls["asset_doi"] == collection["doi"] and all(label in collection["title"] for label in ("Collection 2", "Level-2")), ls["id"])
    check(ls["paths"] == [] and ls["asset_version"] == "Collection 2 Level-2" and collection["version"] is None, "input role, collection label explicit")
    for designation in ("HABITAT", "RANGE"):
        row = cases[f"GAP_{designation}_CONUS_2001"]
        rec = sources[f"USGS_GAP_{designation}_DOI"]["observed"]
        check(row["asset_doi"] == rec["doi"] and row["publication_year"] == rec["publication_year"] == 2018, row["id"])
        check(row["asset_version"] is rec["version"] is None and row["release_label"] in rec["title"], row["id"])
        check(row["paths"] == DISTRIBUTION, "species distribution route")
    model = cases["GAP_HABITAT_CONUS_2001"]
    extent = cases["GAP_RANGE_CONUS_2001"]
    check(model["asset_doi"] != extent["asset_doi"] and model["observation_type"] != extent["observation_type"], "distinct GAP assets")
    return len(sources)


def verify_fixtures(fixtures, nodes):
    by_scope = {
        "main_landscape_index": PAIR,
        "input_covariate": [],
        "per_species_distribution": DISTRIBUTION,
        "protection_outcome": PROTECTION,
    }
    outputs = {}
    for case in fixtures:
        assignment = by_scope[case["scope"]] if case["fixed_release"] else []
        check(assignment == case["expected"] and set(assignment) <= nodes.keys(), case["id"])
        outputs[case["id"]] = assignment
    check(len(outputs) == len(fixtures), "unique fixtures")
    return outputs


def run():
    review = read("review.json")
    patch = read(review["patch"])
    manifest = read("source_receipts.json")
    baseline = review["baseline"]
    check(baseline == patch["baseline"] == manifest["baseline"], "fixed baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "classification not signed")
    check(review["asset_payloads_fetched"] == manifest["asset_payloads_fetched"] == 0, "metadata only")
    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "upstream G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    rows = at_commit(baseline, "science_review/mapping_proposals.jsonl").splitlines()
    maps = {row["row"]: row for row in map(json.loads, rows)}
    issues = json.loads(at_commit(baseline, "m1/conflict_review.json"))
    issue = next(row for row in issues["items"] if row["issue_id"] == review["issue"] == "S17")
    check(issue["m1_rule"] == review["baseline_issue"], "baseline issue untouched")
    fields = verify_patch(review, patch, nodes, maps)
    sources = verify_sources(review, manifest)
    return {
        "result": "passed_landscape_scope_source_identity_and_boundary_replay",
        "baseline": baseline, "issue": review["issue"], "mapping_row": 98,
        "relation": maps[98]["proposed_relation"], "candidate_fields_replayed": fields,
        "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["cases"]), "version_bound_role_positive_cases": 1,
        "synthetic_fixtures": verify_fixtures(review["synthetic_fixtures"], nodes),
        "source_receipts": sources, "asset_payloads_fetched": 0, "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
