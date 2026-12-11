"""Replay the R01 sibling and parent candidates against the fixed baseline."""

from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]
PARENTS = {"A00", "A00.01", "E00", "E00.01"}
RELATED_ROWS = {224, 225, 226}
CONCRETE_LEAF_ROLES = {"fact_graph", "text_corpus", "evidence_synthesis"}


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{path}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def replay_patch(review, patch, nodes, group):
    staged = {"m1_candidate_nodes": deepcopy(nodes), "sibling_groups": {"R01": deepcopy(group)}}
    roles = review["role_suffixes"]
    check(set(roles) == CONCRETE_LEAF_ROLES, "sibling role identities")
    check(set(roles.values()) == {"01", "02", "03"}, "sibling role destinations")
    permitted_nodes = {
        f"{scheme}00.01{suffix}"
        for scheme in ("A", "E")
        for suffix in ("", *[f".{suffix}" for suffix in roles.values()])
    }
    touched = {}
    for change in patch["changes"]:
        registry, key = change["registry"], change["id"]
        field, = change["field"]
        check(key in permitted_nodes or (registry, key, field) == ("sibling_groups", "R01", "proposal"), "patch scope")
        identity = (registry, key, field)
        original = staged[registry][key]
        check(identity not in touched and original[field] == change["before"] != change["after"], identity)
        touched[identity] = change
        original[field] = change["after"]
    check(group == review["prior_group"], "preserved original group")
    before_counts = {parent: len(nodes[parent]["child_ids"]) for parent in PARENTS}
    check(before_counts == group["parents"], "baseline branch counts")
    final = staged["m1_candidate_nodes"]
    for scheme in ("A", "E"):
        parent = f"{scheme}00.01"
        check(len(final[parent]["child_ids"]) == 3 and final[parent]["parent_id"] == f"{scheme}00", parent)
        check("至少两个科学一级领域" in final[parent]["family_boundary"], "parent entry gate")
        check("单一一级" in final[parent]["candidate_exclusion"], "single-topic condition")
        for role, suffix in roles.items():
            child = f"{parent}.{suffix}"
            check(child in final[parent]["child_ids"] and final[child]["parent_id"] == parent, child)
            check(nodes[child]["child_ids"] == final[child]["child_ids"] == [], child)
            check(final[child]["classification_basis"] == review["sibling_basis"], child)
            check("父级共同条件" in final[child]["candidate_inclusion"], child)
            check(final[child]["candidate_exclusion"].startswith(final[parent]["candidate_exclusion"]), child)
    return touched


def verify_history(review, patch, touched):
    baseline = review["baseline"]
    overlap, = patch["same_field_history"]
    exclude_field, = overlap["field"]
    previous = json.loads(at_commit(baseline, f"science_review/g2_batch{overlap['batch']}/proposed_edits.json"))
    for key in overlap["ids"]:
        prior = next(change for change in previous["changes"]
                     if change["id"] == key and change["field"] == [exclude_field])
        staged = touched[("m1_candidate_nodes", key, exclude_field)]
        check(prior["before"] == staged["before"], "same prior baseline field")
        prior_guard = prior["after"].removeprefix(prior["before"]).strip()
        check(bool(prior_guard) and prior_guard in staged["after"], "retained S13 guard")
    rowtext = at_commit(baseline, "science_review/mapping_proposals.jsonl")
    mappings = {row["row"]: row for row in map(json.loads, rowtext.splitlines()) if row["row"] in RELATED_ROWS}
    check({int(row): data for row, data in review["prior_mappings"].items()} == mappings, "preserve old mappings")
    for neighbor in patch["mapping_neighbor_history"]:
        number = neighbor["row"]
        prior = json.loads(at_commit(baseline, f"science_review/g2_batch{neighbor['batch']}/proposed_edits.json"))
        scope, = prior["changes"]
        check((scope["row"], scope["field"]) == (number, "scope_condition"), "neighbor field")
        check(scope["before"] == mappings[number]["scope_condition"] and neighbor["same_field"] is False, "separate candidate")
        check(mappings[number]["proposed_relation"] == "overlap_candidate", "old mapping candidate")
        check(mappings[number]["usable_for_automatic_conversion"] is False, "no automatic conversion")


def verify_refs(evidence, review):
    check(evidence["retrieval_mode"] == "baseline_evidence_reuse_offline", "historical evidence")
    check(evidence["new_network_requests"] == evidence["asset_payloads_fetched"] == 0, "offline batch")
    index = {(item["batch"], item["source_id"]): item for item in evidence["references"]}
    used = set()
    check(len(index) == len(evidence["references"]), "unique receipt identifiers")
    for case in review["cases"]:
        batch = case["batch"]
        prior = json.loads(at_commit(review["baseline"], f"science_review/g2_batch{batch}/review.json"))
        previous = next(item for item in prior["cases"] if item["id"] == case["id"])
        receipt_file = json.loads(at_commit(review["baseline"], f"science_review/g2_batch{batch}/source_receipts.json"))
        receipts = {item["id"]: item for item in receipt_file["sources"]}
        check(set(case["source_ids"]) <= set(previous.get("sources", previous.get("source_ids"))), case["id"])
        check(case["under_00"] == {"A": False, "E": False}, "real eligibility not demonstrated")
        for sid in case["source_ids"]:
            original = receipts[sid]
            evidence_ref = index[(batch, sid)]
            check(original["http_status"] == evidence_ref["earlier_http_status"] == 200, sid)
            check(original["sha256"] == evidence_ref["earlier_sha256"], sid)
            check(re.fullmatch("[a-f0-9]{64}", original["sha256"]), sid)
            check(evidence_ref["url"] == original.get("effective_url", original.get("requested_url")), sid)
            used.add((batch, sid))
    check(used == index.keys(), "all prior receipts used")
    return len(index)


def candidate(row, scheme, roles):
    scientific_roots = set(row["roots"][scheme])
    output_roles = set(row["roles"])
    if not row["identity_fixed"]:
        return "hold_identity_unverified"
    if output_roles - (roles.keys() | {"observation_atlas"}):
        return "other_deliverable"
    if not scientific_roots:
        return "hold_scope_unverified"
    if len(scientific_roots) == 1:
        return "domain_candidate"
    recovery = row["recovery_after_split"]
    if recovery == "restored":
        return "consider_independent_components"
    if recovery == "unknown":
        return "hold_recovery_unverified"
    check(recovery == "lost", row["id"])
    parent = f"{scheme}00.01"
    if len(output_roles) == 1:
        suffix = roles.get(next(iter(output_roles)))
        if suffix:
            return f"{parent}.{suffix}"
    return parent


def replay_fixtures(review, nodes):
    output = {}
    for row in review["synthetic_fixtures"]:
        for scheme, roots in row["roots"].items():
            check(all(nodes[root]["parent_id"] == f"{scheme}-ROOT" and root != f"{scheme}00"
                      for root in roots), row["id"])
        result = {scheme: candidate(row, scheme, review["role_suffixes"]) for scheme in ("A", "E")}
        check(result == row["expected"], row["id"])
        output[row["id"]] = result
    check(len(output) == len(review["synthetic_fixtures"]), "unique fixtures")
    return output


def run():
    review = read("review.json")
    proposed = read(review["patch"])
    evidence = read("evidence_index.json")
    baseline = review["baseline"]
    check(baseline == proposed["baseline"] == evidence["baseline"], "fixed baseline")
    check(review["rule"] == "R01" and proposed["status"] == "proposed_not_applied", "R01 candidate")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate flags")
    check(review["asset_payloads_fetched"] == 0, "no payloads")
    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == review["g2"] == "open", "gate still open")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    groups = json.loads(at_commit(baseline, "science_review/group_reviews.json"))
    group = next(row for row in groups["sibling_groups"] if row["rule"] == "R01")
    touched = replay_patch(review, proposed, nodes, group)
    verify_history(review, proposed, touched)
    sources = verify_refs(evidence, review)
    return {
        "result": "passed_R01_scope_source_reuse_and_sibling_replay",
        "baseline": baseline, "rule": review["rule"],
        "candidate_fields_replayed": len(touched), "patch_on_repository": "not_applied",
        "sibling_categories_per_track": len(review["role_suffixes"]),
        "published_boundary_cases": len(review["cases"]),
        "empirically_qualified_mapping_cases": 0,
        "synthetic_fixtures": replay_fixtures(review, nodes),
        "prior_source_refs": sources, "new_network_requests": 0, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
