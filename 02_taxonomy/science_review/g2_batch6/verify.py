"""Replay the scoped One Health review without accessing source payloads."""
from collections import Counter
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parent
TAXONOMY = BATCH.parents[1]
HUMAN_PATHS = ["A07.09.03", "E03.05.02.01"]
ECOLOGY_PATHS = ["A06.03.03", "E02.02.01.03"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def adjudicate(case):
    joint = case["joint_domain_question"]
    tag = "not_supported_in_reviewed_scope"
    if joint:
        tag = "eligible_candidate" if case["traceable_link"] else "hold_traceable_link"
    output = case["primary_output"]
    if output == "human_exposure_health":
        return tag, HUMAN_PATHS, "public_health_candidate"
    if output == "species_spatial_occurrence":
        return tag, ECOLOGY_PATHS, "ecology_occurrence_candidate"
    check(output is None, "unsupported primary output")
    disposition = "hold_primary_assignment" if joint else "review_independent_components"
    return tag, [], disposition


def check_manifestations(review, sources):
    for asset in review["verified_manifestations"]:
        zenodo, datacite = (sources[key]["observed"] for key in asset["sources"])
        check(asset["kind"] == "accepted_manuscript", asset["registration_id"])
        check(zenodo["doi"] == datacite["doi"] == asset["record_doi"], asset["registration_id"])
        check(zenodo["concept_doi"] == asset["concept_doi"], asset["registration_id"])
        check(datacite["is_version_of"] == [asset["concept_doi"]], asset["registration_id"])
        check(zenodo["resource_type"] == "publication" and zenodo["resource_subtype"] == "peerreview", asset["registration_id"])
        check(datacite["resource_type_general"] == asset["resource_type_general"] == "PeerReview", asset["registration_id"])
        check(zenodo["version"] == datacite["version"] == asset["record_version_field"] is None, asset["registration_id"])
        check(zenodo["file_extensions"] == [asset["file_extension"]], asset["registration_id"])


def run():
    review = read(BATCH / "review.json")
    evidence = read(BATCH / "source_receipts.json")["sources"]
    sources = {row["id"]: row for row in evidence if row["used_for_adjudication"]}
    check(len({row["id"] for row in evidence}) == len(evidence), "unique source receipts")
    for row in sources.values():
        check(row["http_status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]), row["id"])
        check(row["locator"] and row["scope"] and row["version_or_snapshot"], row["id"])
    check_manifestations(review, sources)
    nyc = sources["NYC_TREE_META"]["observed"]
    check(nyc["id"] == "uvpi-gqnh" and nyc["publication_stage"] == "published", "NYC asset identity")
    check(nyc["tracked_field_names"] == ["health", "latitude", "longitude", "spc_latin", "tree_id"], "NYC fields")
    check(nyc["license_id"] is None, "NYC license remains unverified")

    nodes = read(TAXONOMY / "m1" / "candidate_nodes.json")
    check(nodes["version"] == review["candidate_version"] and nodes["g2"] == review["g2"] == "open", "candidate state")
    official_rules = read(TAXONOMY / "m1" / "cross_domain_rules.json")
    rule = next(row for row in official_rules["rules"] if row["id"] == review["rule_id"])
    check(rule["label"].startswith("One Health"), "One Health rule")
    coverage = read(TAXONOMY / "phase_03" / "review" / "coverage.json")
    check(any(x.get("topic") == review["coverage_topic"] for x in coverage["items"]), "coverage issue")
    original = (TAXONOMY / "science_review" / "mapping_proposals.jsonl").read_text(encoding="utf-8")
    mapping = review["human_health_crosswalk"]
    native = next(row for row in map(json.loads, original.splitlines()) if row["row"] == mapping["row"])
    check([native["a"], native["e"]] == mapping["pair"] == HUMAN_PATHS, "mapping pair")
    check(native["proposed_relation"] == mapping["status"] == "conditional_same_scope", "mapping scope")
    check(native["usable_for_automatic_conversion"] is False and review["automatic_conversion"] is False, "conversion status")
    check(review["asset_payloads_fetched"] == 0 and review["formal_acceptance"] is False, "delivery state")

    by_id = {x["node_id"] for x in nodes["nodes"]}
    cases = review["cases"]
    check(len({case["id"] for case in cases}) == len(cases), "unique cases")
    cases_summary = {}
    for case in cases:
        check(bool(case["source_ids"]) != (case["kind"] == "synthetic_boundary_fixture"), case["id"])
        check(set(case["source_ids"]) <= sources.keys() and set(case["primary_paths"]) <= by_id, case["id"])
        tag, paths, disposition = adjudicate(case)
        check((tag, paths, disposition) == (case["one_health_tag"], case["primary_paths"], case["disposition"]), case["id"])
        cases_summary[case["id"]] = {"tag": tag, "primary_paths": paths, "disposition": disposition}
    return {
        "result": "passed_candidate_state_receipts_and_case_replay",
        "baseline": review["baseline"],
        "rule": review["rule_id"],
        "mapping_row": mapping["row"],
        "cases_by_kind": dict(Counter(case["kind"] for case in cases)),
        "source_receipts": len(evidence),
        "used_source_receipts": len(sources),
        "manuscript_manifestations_excluded_from_dataset_identity": len(review["verified_manifestations"]),
        "case_outcomes": cases_summary,
        "asset_payloads_fetched": review["asset_payloads_fetched"],
        "formal_acceptance": review["formal_acceptance"],
        "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
