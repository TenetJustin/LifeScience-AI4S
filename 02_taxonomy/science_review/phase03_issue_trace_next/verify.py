"""Reconcile original Phase 03 conflict IDs and mapping decisions with pinned review receipts."""

import argparse
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = "02_taxonomy/phase_03/review"
M1 = "02_taxonomy/m1"
SCIENCE = "02_taxonomy/science_review"
ISSUE = f"{ORIGINAL}/conflict_register.json"
ORIGINAL_MAP = f"{ORIGINAL}/crosswalk.json"
M1_MAP = f"{M1}/crosswalk.json"
M1_ISSUE = f"{M1}/conflict_review.json"
M1_DECISION = f"{M1}/mapping_decisions.tsv"
M1_MIGRATION = f"{M1}/node_history.json"
M1_TREE = f"{M1}/candidate_nodes.json"
PROPOSALS = f"{SCIENCE}/mapping_proposals.jsonl"
EARLY_CASES = f"{SCIENCE}/g2_batch1/adjudications.json"
TRACKER = "TASK_TRACKER.json"
MAPPING_STATES = {"hold", "revise", "shared_scope_evidence_needed"}


@lru_cache(maxsize=None)
def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def pinned_json(commit, path):
    return json.loads(pinned(commit, path))


def unique(rows, key):
    result = {}
    for row in rows:
        ident = key(row)
        if ident in result:
            raise ValueError(f"Duplicate stable identity: {ident}")
        result[ident] = row
    return result


def pair(row):
    return row["a_node_id"], row["e_node_id"]


def reference(commit, path, pointer):
    return {"path": path, "selector": pointer, "sha256": sha256(pinned(commit, path)).hexdigest()}


def receipt(commit, ref, expected):
    path = f"{SCIENCE}/g2_batch{ref['batch']}/verification.json"
    document = pinned_json(commit, path)
    actual = document[ref["selector"]]
    if expected not in (actual if isinstance(actual, list) else [actual]):
        raise ValueError(f"Receipt does not explicitly identify {expected}: {path}")
    assert document["g2"] == "open"
    assert document.get("formal_acceptance") in (False, None)
    assert document.get("formal_classification_accepted", 0) == 0
    return reference(commit, path, f"/{ref['selector']}")


def current_scope_receipt(commit, entry):
    folder = f"{SCIENCE}/g2_batch{entry['batch']}"
    review_path = f"{folder}/review.json"
    check_path = f"{folder}/verification.json"
    review_raw, check_raw = [(ROOT / path).read_bytes() for path in (review_path, check_path)]
    review = json.loads(review_raw)
    check = json.loads(check_raw)
    assert review["issue_id"] == entry["issue_id"]
    assert review["baseline"] == check["baseline"] == commit
    assert review["g2"] == check["g2"] == "open"
    assert not review["formal_acceptance"] and not check["formal_acceptance"]
    assert check["asset_payloads_fetched"] == check["verified_runtime_logs"] == 0
    return {"path": check_path, "selector": "/result", "sha256": sha256(check_raw).hexdigest(),
            "linked_issue_source": {"path": review_path, "selector": "/issue_id", "sha256": sha256(review_raw).hexdigest()}}


def lineage(nodes, migration, original):
    if original not in migration:
        raise ValueError(f"No inherited lineage for {original}")
    history = migration[original]
    current = [entry["node_id"] for entry in history["targets"]]
    if not current or len(current) != len(set(current)) or any(key not in nodes for key in current):
        raise ValueError(f"Unusable successor lineage for {original}")
    assert all(candidate["path"] == nodes[candidate["node_id"]]["path"] for candidate in history["targets"])
    return {"phase03_id": original, "candidate_ids": current, "migration_type": history["action"]}


def reconcile_issues(commit, plan, current_nodes, migration):
    source = pinned_json(commit, ISSUE)["items"]
    m1 = pinned_json(commit, M1_ISSUE)["items"]
    historical = unique(source, lambda item: item["issue_id"])
    candidate = unique(m1, lambda item: item["issue_id"])
    assert historical.keys() == candidate.keys() == plan["conflict_followup"].keys()
    assert plan["direct_conflict_receipts"].keys() <= historical.keys()
    assert plan["case_receipts"].keys() <= historical.keys()
    m1_index = {row["issue_id"]: i for i, row in enumerate(m1)}
    cases = pinned_json(commit, EARLY_CASES)["cases"]
    cases_index = {row["id"]: index for index, row in enumerate(cases)}
    assert len(cases_index) == len(cases)
    result = []
    for index, row in enumerate(source):
        key = row["issue_id"]
        latest = candidate[key]
        assert all(latest[field] == value for field, value in row.items())
        assert latest["state"] == "proposed_pending_science_review"
        assert latest["m1_rule"]["issue_id"] == key
        addresses = [lineage(current_nodes, migration, ident) for ident in row["nodes"].split("|")]
        reviews = [receipt(commit, item, key) for item in plan["direct_conflict_receipts"].get(key, [])]
        original_nodes = set(row["nodes"].split("|"))
        for case_id in plan["case_receipts"].get(key, []):
            case_index = cases_index[case_id]
            checked_case = cases[case_index]
            assert original_nodes & set(checked_case["nodes"])
            assert checked_case["remaining"] and checked_case["evidence"]
            reviews.append(reference(commit, EARLY_CASES, f"/cases/{case_index}"))
        new_receipt = plan["new_scoped_issue_receipt"]
        if key == new_receipt["issue_id"]:
            reviews.append(current_scope_receipt(commit, new_receipt))
        result.append({
            "issue_id": key,
            "source": reference(commit, ISSUE, f"/items/{index}"),
            "candidate_entry": reference(commit, M1_ISSUE, f"/items/{m1_index[key]}"),
            "candidate_decision": latest["m1_rule"]["disposition"],
            "nodes": addresses,
            "explicit_scoped_replays": reviews,
            "evidence_trace_state": "explicit_scoped_replay_located" if reviews else "m1_only_in_this_trace",
            "next_scientific_check": plan["conflict_followup"][key],
            "formal_acceptance": False,
        })
    return result


def reconcile_mappings(commit, plan, current_nodes, migration):
    baseline = pinned_json(commit, ORIGINAL_MAP)
    crosswalk = pinned_json(commit, M1_MAP)
    assert crosswalk["status"] == "conditional_proposals"
    decisions = list(csv.DictReader(StringIO(pinned(commit, M1_DECISION).decode()), delimiter="\t"))
    history = unique((row for row in crosswalk["mappings"] if row["phase03_pair"]), lambda row: tuple(row["phase03_pair"]))
    candidate_rows = list(map(json.loads, pinned(commit, PROPOSALS).splitlines()))
    proposals = unique(candidate_rows, lambda row: (row["a"], row["e"]))
    unique(candidate_rows, lambda row: row["row"])
    original_rank = [(index, row) for index, row in enumerate(baseline["mappings"]) if row["status"] in MAPPING_STATES]
    source_pairs = unique((row for _, row in original_rank), pair)
    decision_by_pair = unique(decisions, pair)
    assert set(source_pairs) <= set(history) and set(source_pairs) == set(decision_by_pair)
    decision_index = {pair(row): i + 2 for i, row in enumerate(decisions)}
    candidate_index = {pair(row): i for i, row in enumerate(crosswalk["mappings"])}
    reverse = baseline["relation_reverse"]
    result = []
    for index, row in original_rank:
        old_pair = pair(row)
        m1 = history[old_pair]
        target = pair(m1)
        decision = decision_by_pair[old_pair]
        proposal = proposals[target]
        assert m1["previous_status"] == row["status"]
        assert m1["m1_disposition"] == decision["disposition"] and m1["a_to_e"] == (decision["relation"] or None)
        assert m1["e_to_a"] == reverse.get(m1["a_to_e"])
        assert not proposal["exact_match_authorized"] and not proposal["usable_for_automatic_conversion"]
        assert proposal["base_relation"] == m1["a_to_e"]
        assert target[0] in lineage(current_nodes, migration, old_pair[0])["candidate_ids"]
        assert target[1] in lineage(current_nodes, migration, old_pair[1])["candidate_ids"]
        row_num = proposal["row"]
        reviews = [receipt(commit, item, row_num) for item in plan["mapping_receipts"].get(str(row_num), [])]
        result.append({
            "phase03_pair": list(old_pair),
            "phase03_state": row["status"],
            "phase03_source": reference(commit, ORIGINAL_MAP, f"/mappings/{index}"),
            "m1_decision": reference(commit, M1_DECISION, f"line:{decision_index[old_pair]}"),
            "m1_candidate": reference(commit, M1_MAP, f"/mappings/{candidate_index[target]}"),
            "candidate_pair": list(target),
            "current_direction": {"a_to_e": m1["a_to_e"], "e_to_a": m1["e_to_a"]},
            "science_proposal": reference(commit, PROPOSALS, f"row:{row_num}"),
            "proposal_status": proposal["proposed_relation"],
            "explicit_scoped_replays": reviews,
            "evidence_trace_state": "explicit_scoped_replay_located" if reviews else "m1_only_in_this_trace",
            "next_scientific_check": "固定两侧实际交付及主要对象，对照共同范围、单边反例和祖先范围。",
            "formal_acceptance": False,
        })
    assert set(plan["mapping_receipts"]) <= {item["science_proposal"]["selector"].removeprefix("row:") for item in result}
    return result


def negative_controls(commit, plan, current_nodes, migration):
    cases = {
        "duplicate_stable_id": lambda: unique([{"id": "S01"}, {"id": "S01"}], lambda item: item["id"]),
        "citation_for_other_issue": lambda: receipt(commit, plan["direct_conflict_receipts"]["S03"][0], "S04"),
        "citation_for_other_mapping": lambda: receipt(commit, plan["mapping_receipts"]["33"][0], 99),
        "unknown_old_node_has_no_migration": lambda: lineage(current_nodes, migration, "X0"),
    }
    for key, operation in cases.items():
        try:
            operation()
        except ValueError:
            continue
        raise AssertionError(f"Invalid trace passed: {key}")
    return list(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", action="store_true", help="emit per-record provenance and remaining checks")
    arguments = parser.parse_args()
    plan = json.loads((HERE / "manifest.json").read_text())
    commit = plan["baseline"]
    tree = pinned_json(commit, M1_TREE)
    assert tree["g2"] == plan["limits"]["g2"] == pinned_json(commit, TRACKER)["gates"]["G2"] == "open"
    nodes = unique(tree["nodes"], lambda item: item["node_id"])
    previous = pinned_json(commit, M1_MIGRATION)
    assert not previous["formal_migration"] and previous["to_version"] == tree["version"]
    migration = unique(previous["historical_paths"], lambda item: item["old_node_id"])
    conflicts = reconcile_issues(commit, plan, nodes, migration)
    mappings = reconcile_mappings(commit, plan, nodes, migration)
    old_states = Counter(row["phase03_state"] for row in mappings)
    assert len(conflicts) == 18 and old_states == {"revise": 12, "shared_scope_evidence_needed": 10, "hold": 1}
    assert all(not row["formal_acceptance"] for row in conflicts + mappings)
    assert plan["limits"]["formal_issue_closures"] == plan["limits"]["automatic_crosswalk_conversions"] == 0
    negatives = negative_controls(commit, plan, nodes, migration)
    verification = {
        "baseline": commit,
        "original_conflicts": len(conflicts),
        "original_mapping_states": dict(sorted(old_states.items())),
        "open_conflict_evidence_trace": dict(sorted(Counter(row["evidence_trace_state"] for row in conflicts).items())),
        "open_mapping_evidence_trace": dict(sorted(Counter(row["evidence_trace_state"] for row in mappings).items())),
        "new_scoped_conflict_replay": plan["new_scoped_issue_receipt"]["issue_id"],
        "mapping_pairs_with_repointed_ids": sum(row["candidate_pair"] != row["phase03_pair"] for row in mappings),
        "conflict_lineage_requirements": {
            "reparented_original_ids": sorted({node["phase03_id"] for item in conflicts for node in item["nodes"]
                                             if node["migration_type"] == "reparented"}),
            "manual_reassessment_ids": sorted({node["phase03_id"] for item in conflicts for node in item["nodes"]
                                             if node["migration_type"] == "manual_asset_reassessment"}),
        },
        "rejected_fixtures": negatives,
        "limits": plan["limits"],
    }
    ledger = {"baseline": commit, "conflicts": conflicts, "mappings": mappings, "limits": plan["limits"]}
    print(json.dumps(ledger if arguments.ledger else verification, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
