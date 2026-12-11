"""Replay the scoped forest land-use and ecosystem process classification review."""
from collections import Counter
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
FORESTRY = ["A08.08.02", "E04.03.03.01"]
FLUX = ["A06.04.01", "E02.03.01.01"]
OUTCOMES = {
    "forest_production": (FORESTRY, "forest_production_candidate"),
    "ecosystem_flux": (FLUX, "ecosystem_flux_candidate"),
    "downstream_trade": ([], "excluded_from_two_reviewed_leaves"),
    "mixed_scope": ([], "hold_composite_scope"),
    "biomass_stock_density": ([], "hold_stock_and_spatial_scope"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def check_receipts(rows):
    check(len({row["id"] for row in rows}) == len(rows), "unique evidence")
    sources = {row["id"]: row for row in rows if row["used_for_adjudication"]}
    for row in sources.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["version_or_snapshot"] and row["scope"], row["id"])
    site_ids = ["AMERIFLUX_HA1_DATACITE", "AMERIFLUX_HA1_FLUXNET", "AMERIFLUX_HA1_OTHER"]
    site_products = [sources[key]["observed"] for key in site_ids]
    check(len({row["doi"] for row in site_products}) == 3, "different site datasets")
    check(all(row["type"] == "Dataset" and row["version_field"] is None and row["rights_count"] == 0
              for row in site_products), "version and rights remain unknown")
    osti = sources["AMERIFLUX_HA1_OSTI"]["observed"]
    check(osti["doi"] == site_products[0]["doi"] and osti["title"] == site_products[0]["title"], "OSTI mirror identity")
    gedi = sources["GEDI_L4B_DATACITE"]["observed"]
    check(gedi["doi"] == "10.3334/ornldaac/2017" and gedi["version_field"] == "2", "GEDI product version")
    return sources


def run():
    review = read(BATCH / "review.json")
    nodes = read(TAXONOMY / "m1" / "candidate_nodes.json")
    check(nodes["version"] == review["candidate_version"] and nodes["g2"] == review["g2"] == "open", "candidate state")
    conflicts = read(TAXONOMY / "m1" / "conflict_review.json")["items"]
    conflict = next(row for row in conflicts if row["issue_id"] == review["reviewed_conflict"])
    check(conflict["state"] == "proposed_pending_science_review", "S17 state")
    proposals = TAXONOMY / "science_review" / "mapping_proposals.jsonl"
    by_row = {row["row"]: row for row in map(json.loads, proposals.read_text(encoding="utf-8").splitlines())}
    registry = {node["node_id"] for node in nodes["nodes"]}
    evidence = read(BATCH / "source_receipts.json")["sources"]
    sources = check_receipts(evidence)
    for row in review["candidate_mappings"]:
        original = by_row[row["row"]]
        check(row["pair"] == [original["a"], original["e"]] and set(row["pair"]) <= registry, row["row"])
        check(row["status"] == original["proposed_relation"] == "conditional_same_scope", row["row"])
        check(original["usable_for_automatic_conversion"] is False and set(row["sources"]) <= sources.keys(), row["row"])
    check(review["automatic_conversion"] is False and review["formal_acceptance"] is False, "acceptance")
    check(review["asset_payloads_fetched"] == 0, "review metadata only")
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    outcomes = {}
    for case in cases:
        case_id = case["id"]
        fixture = case["kind"] == "synthetic_boundary_fixture"
        check(bool(case["source_ids"]) != fixture and set(case["source_ids"]) <= sources.keys(), case_id)
        check((case["primary_paths"], case["disposition"]) == OUTCOMES[case["primary_output"]], case_id)
        check(set(case["primary_paths"]) <= registry, case_id)
        for ref in case["cross_references"]:
            check(set(ref["pair"]) <= registry and set(ref["pair"]).isdisjoint(case["primary_paths"]), case_id)
            check(ref["basis"] and ref["relation"] in {"related_candidate_theme", "management_context_only"}, case_id)
        outcomes[case_id] = case["disposition"]
    return {
        "result": "passed_retained_candidates_and_scoped_case_replay",
        "baseline": review["baseline"],
        "conflict": review["reviewed_conflict"],
        "mapping_rows": [row["row"] for row in review["candidate_mappings"]],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "case_outcomes": outcomes,
        "recorded_source_attempts": len(evidence),
        "used_source_receipts": len(sources),
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
