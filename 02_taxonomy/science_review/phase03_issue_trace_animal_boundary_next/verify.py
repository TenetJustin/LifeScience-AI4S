"""Attach a bounded review of row 175 to the fixed Phase 03 evidence trace."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = "8c36807a0e40f68a2c81b5d6d4cbb816a151fbec"
SCI = "02_taxonomy/science_review"
LEDGER = f"{SCI}/phase03_issue_trace_next/ledger.json"
PREVIOUS = f"{SCI}/phase03_issue_trace_followup_next/verification.json"
PROPOSALS = f"{SCI}/mapping_proposals.jsonl"
REVIEW = f"{SCI}/g2_batch48"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def verify_proposal(row, receipt, edit):
    if edit["row"] != row["row"] or receipt["mapping_row"] != row["row"]:
        raise ValueError("Review refers to a different historical mapping")
    if edit["field"] != "scope_condition" or edit["before"] != row["scope_condition"] or not edit["after"].strip():
        raise ValueError("Candidate is out of scope or the old text is stale")
    if receipt["formal_acceptance"] or row["exact_match_authorized"] or row["usable_for_automatic_conversion"]:
        raise ValueError("Review claims unsupported classification authority")


def main():
    ledger = json.loads(pinned(LEDGER))
    previous_raw = pinned(PREVIOUS)
    previous = json.loads(previous_raw)
    assert previous["cumulative_direct_mapping_replays"] == 10
    assert previous["mapping_rows_without_direct_replay_in_trace"] == 13
    assert previous["g2"] == "open" and previous["formal_closures"] == 0
    assert len(ledger["mappings"]) == 23
    target, = [row for row in ledger["mappings"] if row["science_proposal"]["selector"] == "row:175"]
    assert target["candidate_pair"] == ["A08.06.03", "E04.04.02"]
    assert target["phase03_state"] == "shared_scope_evidence_needed" and not target["explicit_scoped_replays"]
    proposal, = [row for row in map(json.loads, pinned(PROPOSALS).splitlines()) if row["row"] == 175]
    receipt_path = f"{REVIEW}/verification.json"
    raw = (ROOT / receipt_path).read_bytes()
    receipt = json.loads(raw)
    candidate = json.loads((ROOT / REVIEW / "proposed_edits.json").read_text())
    edit, = candidate["changes"]
    assert candidate["baseline"] == receipt["baseline"] == BASELINE
    assert receipt["g2"] == "open" and receipt["asset_payloads_fetched"] == 0
    assert receipt["patch_on_repository"] == "not_applied"
    assert receipt["relation"] == proposal["proposed_relation"] == "conditional_same_scope"
    verify_proposal(proposal, receipt, edit)
    bad_examples = {
        "different_historical_row": (receipt, {**edit, "row": 174}),
        "outdated_scope": (receipt, {**edit, "before": "stale"}),
        "formal_acceptance": ({**receipt, "formal_acceptance": True}, edit),
    }
    for name, (modified_receipt, modified_edit) in bad_examples.items():
        try:
            verify_proposal(proposal, modified_receipt, modified_edit)
        except ValueError:
            continue
        raise AssertionError(f"Invalid altered receipt passed: {name}")
    result = {"baseline": BASELINE, "previous_trace": PREVIOUS, "previous_trace_sha256": sha256(previous_raw).hexdigest(),
              "new_direct_scoped_review": {"row": 175, "candidate_pair": target["candidate_pair"],
                                           "receipt": receipt_path, "sha256": sha256(raw).hexdigest(),
                                           "scope": "conditional_animal_clinical_result"},
              "cumulative_direct_mapping_replays": 11, "without_direct_replay_in_trace": 12,
              "formal_closures": 0, "g2": "open", "rejected_fixtures": list(bad_examples)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
