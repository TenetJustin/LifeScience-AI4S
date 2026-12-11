"""Trace current evidence additions for rows 29 and 203 against the pinned historical hashes."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "522949b5f52a1d10c98dbf1425697962caf42350"
SCI = "02_taxonomy/science_review"
LEDGER = f"{SCI}/phase03_issue_trace_next/ledger.json"
PREVIOUS = f"{SCI}/phase03_issue_trace_extension_next/verification.json"
PROPOSALS = f"{SCI}/mapping_proposals.jsonl"
DYNAMICS = f"{SCI}/biopolymer_dynamics_boundary_next"
RECOVERY = f"{SCI}/g2_batch47"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def exact_scope(row, previous, receipt):
    if receipt["mapping_row"] != row["row"] or previous["candidate_pair"] != [row["a"], row["e"]]:
        raise ValueError("Review and historical endpoint identity do not agree")
    if previous["explicit_scoped_replays"]:
        raise ValueError("Supplement overlaps a previously linked direct case")
    if row["usable_for_automatic_conversion"] or row["exact_match_authorized"]:
        raise ValueError("Scientific candidate is outside the permitted automation scope")


def attach(index, folder, prior, proposals):
    receipt_path = f"{folder}/verification.json"
    raw = (ROOT / receipt_path).read_bytes()
    receipt = json.loads(raw)
    assert receipt["baseline"] == BASELINE
    exact_scope(proposals[index], prior[index], receipt)
    if index == 29:
        assert receipt["current_proposal"] == proposals[index]["proposed_relation"] == "conditional_same_scope"
        assert receipt["proposed_scope_change"]["before"] == proposals[index]["scope_condition"]
        assert receipt["observed_roles"]["PREPRINT_SIMULATED_STRUCTURE_CHANGE"] == "conditional_common_scope_for_simulation"
        assert not receipt["limits"]["formal_acceptance"] and not receipt["limits"]["biological_time_directly_verified"]
        assert receipt["limits"]["g2"] == "open"
        role = "bounded_shared_scope_without_time_equivalence"
    else:
        review = json.loads((ROOT / folder / "review.json").read_text())
        edit = json.loads((ROOT / folder / "proposed_edits.json").read_text())
        assert review["mapping_row"] == index and review["baseline"] == edit["baseline"] == BASELINE
        assert edit["status"] == "historical_candidate_held_no_patch" and edit["changes"] == []
        assert not review["formal_acceptance"] and not review["automatic_conversion"] and review["g2"] == "open"
        assert len(review["negative_evidence_models"]) > 0 and review["unresolved"]
        assert proposals[index]["proposed_relation"] == "narrower_than_candidate"
        role = "negative_evidence_only_direction_remains_unverified"
    return {"mapping_row": index, "pair": prior[index]["candidate_pair"], "outcome": role,
            "source": receipt_path, "sha256": sha256(raw).hexdigest(), "formal_closure": False}


def main():
    ledger = json.loads(pinned(LEDGER))
    baseline_raw = pinned(PREVIOUS)
    baseline = json.loads(baseline_raw)
    assert baseline["historical_sha256"] == sha256(pinned(LEDGER)).hexdigest()
    prior = {int(row["science_proposal"]["selector"].split(":")[1]): row for row in ledger["mappings"]}
    assert len(prior) == 23 and len(ledger["conflicts"]) == 18
    proposals = {row["row"]: row for row in map(json.loads, pinned(PROPOSALS).splitlines())}
    earlier = {entry["mapping_row"] for entry in baseline["new_reviews"]}
    incoming = {29: DYNAMICS, 203: RECOVERY}
    assert not earlier & incoming.keys() and baseline["cumulative_direct_mapping_replays"] == 8
    updates = [attach(index, folder, prior, proposals) for index, folder in incoming.items()]
    try:
        exact_scope(proposals[29], prior[29], {"mapping_row": 203})
    except ValueError:
        pass
    else:
        raise AssertionError("A receipt for a neighboring row was accepted")
    total = baseline["cumulative_direct_mapping_replays"] + len(updates)
    print(json.dumps({"baseline": BASELINE, "prior_trace": PREVIOUS, "prior_trace_sha256": sha256(baseline_raw).hexdigest(),
                      "new_direct_scoped_replays": updates, "cumulative_direct_mapping_replays": total,
                      "mapping_rows_without_direct_replay_in_trace": len(prior) - total,
                      "formal_closures": 0, "g2": "open",
                      "rejected_trace_fixtures": ["mismatched_receipt_row"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
