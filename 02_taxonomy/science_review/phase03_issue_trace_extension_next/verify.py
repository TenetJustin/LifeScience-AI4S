"""Validate explicit supplemental mapping receipts without changing historical issue dispositions."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "db01baf63706ad4f15d064243b1edd306586d7ed"
SCI = "02_taxonomy/science_review"
LEDGER = f"{SCI}/phase03_issue_trace_next/ledger.json"
PROPOSALS = f"{SCI}/mapping_proposals.jsonl"
NEW = {162: f"{SCI}/horticulture_physiology_boundary_next", 178: f"{SCI}/g2_batch46"}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def check_receipt(index, row, earlier, result, edit):
    if earlier["science_proposal"]["selector"] != f"row:{index}" or result["mapping_row"] != index:
        raise ValueError("Supplemental evidence describes a different mapping")
    if earlier["explicit_scoped_replays"] or earlier["formal_acceptance"]:
        raise ValueError("Supplement applies only to a previously unlinked candidate mapping")
    if edit["before"] != row["scope_condition"] or not edit["after"].strip():
        raise ValueError("Supplement requires the fixed original wording and scoped candidate")
    assert earlier["candidate_pair"] == [row["a"], row["e"]]
    assert not row["exact_match_authorized"] and not row["usable_for_automatic_conversion"]


def main():
    ledger_raw = pinned(LEDGER)
    ledger = json.loads(ledger_raw)
    original = {int(row["science_proposal"]["selector"].split(":")[1]): row for row in ledger["mappings"]}
    assert len(original) == len(ledger["mappings"]) == 23 and len(ledger["conflicts"]) == 18
    assert ledger["limits"] == {"formal_issue_closures": 0, "automatic_crosswalk_conversions": 0, "g2": "open"}
    old_count = sum(bool(row["explicit_scoped_replays"]) for row in original.values())
    assert old_count == 6
    proposals = {row["row"]: row for row in map(json.loads, pinned(PROPOSALS).splitlines())}
    new = []
    for index, folder in NEW.items():
        receipt_path = f"{folder}/verification.json"
        data = (ROOT / receipt_path).read_bytes()
        receipt = json.loads(data)
        assert receipt["baseline"] == BASELINE
        earlier = original[index]
        latest = proposals[index]
        if index == 162:
            edit = receipt["proposed_scope_change"]
            limits = receipt["limits"]
            relation = receipt["current_proposal"]
            assert limits["g2"] == "open" and not limits["formal_acceptance"]
            assert receipt["observed_roles"]["ORCHARD_FRUIT_MEASUREMENT"] == "candidate_common_horticultural_scope"
        else:
            edits = json.loads((ROOT / folder / "proposed_edits.json").read_text())
            assert edits["baseline"] == BASELINE and edits["status"] == "proposed_not_applied"
            edit, = edits["changes"]
            assert (edit["row"], edit["field"]) == (index, "scope_condition")
            assert receipt["g2"] == "open" and not receipt["formal_acceptance"]
            relation = receipt["relation"]
        assert relation == latest["proposed_relation"]
        check_receipt(index, latest, earlier, receipt, edit)
        new.append({"mapping_row": index, "candidate_pair": earlier["candidate_pair"],
                    "candidate_relation_retained": relation, "review": receipt_path, "sha256": sha256(data).hexdigest(),
                    "formal_acceptance": False})

    example = original[162]
    test_result = json.loads((ROOT / NEW[162] / "verification.json").read_text())
    mutation = {
        "different_row": ({**test_result, "mapping_row": 178}, example, test_result["proposed_scope_change"]),
        "duplicate_scoped_evidence": (test_result, {**example, "explicit_scoped_replays": ["already_linked"]},
                                      test_result["proposed_scope_change"]),
        "stale_wording": (test_result, example, {**test_result["proposed_scope_change"], "before": ""}),
    }
    for name, (result, prior, edit) in mutation.items():
        try:
            check_receipt(162, proposals[162], prior, result, edit)
        except ValueError:
            continue
        raise AssertionError(f"Invalid overlay was accepted: {name}")

    print(json.dumps({"baseline": BASELINE, "historical_ledger": LEDGER, "historical_sha256": sha256(ledger_raw).hexdigest(),
                      "historical_direct_mapping_replays": old_count, "new_reviews": new,
                      "cumulative_direct_mapping_replays": old_count + len(new),
                      "mapping_rows_without_direct_replay_in_trace": len(original) - old_count - len(new),
                      "formal_closures": 0, "g2": "open", "rejected_fixtures": list(mutation)},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
