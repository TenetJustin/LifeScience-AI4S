"""Replay A08 and E04's production-use versus natural ecology boundaries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
SCI = "02_taxonomy/science_review/"
ROOT_PAIR = ["A08", "E04"]
ECO = ["A06", "E02"]
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    result = subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=REPO, encoding="utf-8",
    )
    return json.loads(result)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def duplicated(nodes):
    return {
        node["node_id"] for node in nodes.values()
        if node["parent_id"] in {"A-ROOT", "E-ROOT"}
        and node["candidate_definition"] == node["candidate_exclusion"]
    }


def verify_tree(review, proposal):
    revision = review["baseline"]
    tree = at_commit(revision, "02_taxonomy/m1/candidate_nodes.json")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    check(tree["g2"] == "open" and proposal["affected_first_level"] == ROOT_PAIR, "maintain fixed tree gate")
    check([nodes[root]["parent_id"] for root in ROOT_PAIR] == ["A-ROOT", "E-ROOT"], "direct roots")
    check(set(review["baseline_first_level_fields"]) == set(ROOT_PAIR), "two root snapshots")

    history = at_commit(revision, proposal["prior_proposal_path"])
    old_proposals = [node for node in history["nodes"] if node["node_id"] in ROOT_PAIR]
    check(old_proposals == proposal["historical_first_level_proposal"], "preserved prior draft")
    for node in old_proposals:
        code = node["node_id"]
        values = {field: nodes[code][field] for field in FIELDS}
        check(values == review["baseline_first_level_fields"][code] == node["previous"], "exact baseline values")
    prev = at_commit(revision, proposal["prior_first_level_projection"])
    previous_reviewed = set(prev["reviewed_top_level_nodes"])
    previous_pending = set(prev["other_top_level_nodes_without_this_review"])
    check(len(previous_reviewed) == 6 and not (set(ROOT_PAIR) & previous_reviewed) and
          set(ROOT_PAIR) <= previous_pending and len(previous_pending) == 16, "new scope distinct from existing review")
    original = duplicated(nodes)
    check(len(original) == 22 and original == previous_reviewed | previous_pending, "actual duplicated base values")
    projection = {node_id: dict(node) for node_id, node in nodes.items()}
    edited = set()
    for row in proposal["changes"]:
        code, field = row["node_id"], row["field"]
        check(code in ROOT_PAIR and field in FIELDS and (code, field) not in edited, "just the assigned root fields")
        check(projection[code][field] == row["before"] != row["after"], f"exact previous {code}.{field}")
        projection[code][field] = row["after"]
        edited.add((code, field))
    check(edited == {(root, field) for root in ROOT_PAIR for field in FIELDS}, "all root fields checked")
    check(duplicated(projection) == original - set(ROOT_PAIR), "only proposed duplicates removed")
    watch = ["A06", "E02", "A14"]
    check(proposal["related_untouched_roots"] == watch and
          all(nodes[node_id] == projection[node_id] for node_id in watch), "preserve neighboring roots")
    check(nodes["A14"]["parent_id"] == "A-ROOT" and nodes["E04.06"]["parent_id"] == "E04" and
          proposal["food_scope_preservation"] == {
              "track_a":"A14", "track_e":"E04.06", "supported_independently_here":False,
          }, "retain distinct food linkage")
    check(all(len({projection[root][field] for field in FIELDS}) == 3 and
              "上岸" in projection[root]["candidate_inclusion"] for root in ROOT_PAIR), "qualitative separation")
    check(proposal["root_equivalence"] is False, "related productive coverage without root equivalence")
    return len(edited), len(previous_pending - set(ROOT_PAIR))


def verify_evidence(review, receipts, response_dir):
    sources = {item["id"]: item for item in receipts["accepted"]}
    cases = {case["id"]: case for case in review["current_cases"]}
    check(len(sources) == len(receipts["accepted"]) == 8 and len(cases) == len(review["current_cases"]) == 6,
          "evidence and component counts")
    check(set(sources) == {key for case in cases.values() for key in case["source_ids"]}, "source coverage")
    wrong, = receipts["wrong_release"]
    target = sources[wrong["fallback"]]
    check(wrong["http_status"] == 200 and wrong["used"] is False and wrong["expected_release"] == "2025" and
          wrong["observed_release"] == "2021" and wrong["id"] not in sources, "reject plausible but wrong forestry version")
    check("forestry-statistics-2021/" in wrong["effective_url"] and
          "forestry-statistics-2025/" in target["effective_url"], "release link verified")
    for item in [*sources.values(), wrong]:
        check(item["http_status"] == 200 and item["bytes"] > 0 and
              re.fullmatch("[a-f0-9]{64}", item["sha256"]), item["id"])
        if response_dir:
            raw = (response_dir / f'{item["id"]}.raw').read_bytes()
            check(len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"], item["id"])

    crop = cases["AUK2024_CROPS_CHAPTER7"]
    livestock = cases["AUK2024_LIVESTOCK_CHAPTER8"]
    for case, chapter in ((crop, 7), (livestock, 8)):
        issue, component = (sources[key]["observed"] for key in case["source_ids"])
        check(issue["edition"] == "Agriculture in the United Kingdom 2024" and
              issue["issued"] == component["issued"] == case["issued"] == "2025-07-10" and
              component["chapter"] == chapter and case["report_year"] == 2024 and case["scope_paths"] == ROOT_PAIR,
              "same issue, different chapters")
    check(crop["candidate_child_groups"] != livestock["candidate_child_groups"], "crops and livestock distinct")

    timber = cases["FORESTRY_2025_ROUNDWOOD_COMPONENT"]
    issue, component = (sources[key]["observed"] for key in timber["source_ids"])
    check(issue["chapter2_catalog_id"] == "147292" and component["edition"] == "2025" and
          issue["issued"] == component["issued"] == timber["issued"] == "2025-09-25" and
          timber["scope_paths"] == ROOT_PAIR, "timber chapter edition and output")
    aqua = cases["SCOTLAND_AQUACULTURE_2024"]
    water = sources[aqua["source_ids"][0]]["observed"]
    check(water["isbn"] == "9781806432561" and water["issued"] == aqua["issued"] == "2025-10-28" and
          water["reference_year"] == aqua["report_year"] == 2024 and aqua["scope_paths"] == ROOT_PAIR,
          "aquaculture report verified")
    capture = cases["UK_COMMERCIAL_FISH_LANDINGS_2024"]
    landings = sources[capture["source_ids"][0]]["observed"]
    check(capture["scope_paths"] == ROOT_PAIR and capture["issued"] == landings["issued"] == "2025-12-02"
          and capture["main_evidence"] != aqua["main_evidence"] and capture["report_year"] == landings["reference_year"] == 2024,
          "wild catch landed and farm production distinct")
    check(landings["page_updated"] == "2026-10-06" and
          landings["label_on_listing"] == "Section_2_Landings_2024_V2.ods" and
          landings["payload_version_verified"] is False, "version listing qualified")

    birds = cases["WILD_BIRD_FARMLAND_WOODLAND_TRENDS"]
    indicator = sources[birds["source_ids"][0]]["observed"]
    check(birds["issued"] == indicator["issued"] == "2026-10-13" and
          birds["observation_window"] == indicator["reference_window"] == [1970,2025], "period and release are distinct")
    check(indicator["habitat_contexts"] == ["farmland", "woodland"] and
          indicator["evidence_origin"] == "indices_derived_from_population_surveys" and
          birds["scope_paths"] == ECO, "habitat is context for ecological output")
    check(all(case["asset_payload_verified"] is False for case in cases.values()), "no fabricated dataset verification")
    return len(sources)


def prior_cases(review):
    records = review["prior_cases"]
    check(len(records) == 2 and len({record["path"] for record in records}) == 1, "one fixed prior review")
    source = at_commit(review["baseline"], records[0]["path"])
    old = {item["id"]:item for item in source["cases"]}
    for prior in records:
        check([item.split(".")[0] for item in old[prior["id"]]["primary_paths"]] == prior["scope_paths"],
              "older forest evidence at the top level")
    return len(records)


def classify(fixture):
    if not fixture["fixed"]:
        return "hold_release_identity"
    decisions = {
        "production":"A08_E04_production", "commercial_landings":"A08_E04_fishery_use",
        "natural_ecology":"A06_E02_natural_process", "food_science":"A14_E04_inherited_food_boundary",
        "coequal":"hold_component_primary",
    }
    return decisions[fixture["primary"]]


def run(response_dir):
    review = read("review.json")
    proposal = read("proposed_edits.json")
    source = read("source_receipts.json")
    check(review["baseline"] == proposal["baseline"] == source["baseline"], "fixed commit")
    check(review["g2"] == "open" and not review["formal_acceptance"] and not review["automatic_conversion"]
          and proposal["status"] == "proposed_not_applied", "candidate guard")
    check(review["asset_payloads_fetched"] == source["asset_payloads_fetched"] == 0, "no payloads")
    node_fields, remaining = verify_tree(review, proposal)
    response_count = verify_evidence(review, source, response_dir)
    older = prior_cases(review)
    outcomes = {}
    for fixture in review["synthetic_fixtures"]:
        result = classify(fixture)
        check(result == fixture["expected"] and fixture["id"] not in outcomes, fixture["id"])
        outcomes[fixture["id"]] = result
    return {
        "result":"passed_production_and_natural_ecology_top_level_replay","baseline":review["baseline"],
        "candidate_first_level_nodes":ROOT_PAIR,"candidate_fields_replayed":node_fields,
        "remaining_roots_without_review_in_combined_projection":remaining,
        "publication_components_reviewed":len(review["current_cases"]),"historical_cases_replayed":older,
        "source_receipts":response_count,"wrong_release_rejected":len(source["wrong_release"]),
        "synthetic_fixtures":outcomes,"asset_payloads_fetched":0,
        "patch_on_repository":"not_applied","formal_acceptance":False,"g2":"open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="optional cache of publisher responses")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
