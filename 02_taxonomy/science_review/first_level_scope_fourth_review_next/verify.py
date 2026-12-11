"""Extend the first-level scope preview without assigning primary classifications."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
COMMIT = "a7c91780fdef17815ab50d9ad371e945faea3957"
REVIEW = "02_taxonomy/science_review"
INITIAL = f"{REVIEW}/first_level_scope_projection_next/verification.json"
SECOND = f"{REVIEW}/first_level_scope_extension_next/verification.json"
EARLIER = f"{REVIEW}/first_level_scope_third_review_next/verification.json"
OLD_SCOPES = f"{REVIEW}/proposal_scope.json"
TREE = "02_taxonomy/m1/candidate_nodes.json"
OBSERVATIONS = f"{REVIEW}/immunity_and_microecology_boundaries_next"
ENGINEERING_BOUNDARY = f"{REVIEW}/g2_batch43"
HEREDITY = "11_validation/audit_reports/heredity_top_level_boundaries_next"
GROUPS = {
    "immunity_and_microecology": (OBSERVATIONS, "preview.json", {"A11", "A12"}),
    "engineering_boundary_only": (ENGINEERING_BOUNDARY, "proposed_edits.json", {"A09", "E05"}),
    "heredity": (HEREDITY, "scope_candidates.json", {"A01"}),
}
FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}


def fixed(path):
    return subprocess.check_output(["git", "show", f"{COMMIT}:{path}"], cwd=ROOT)


def fingerprint(data):
    return sha256(data).hexdigest()


def apply_candidate(updates, top, previous, inherited):
    records = {}
    for group, identifier, field, expected, replacement in updates:
        address = (identifier, field)
        if identifier not in GROUPS[group][2] or field not in FIELDS or identifier in inherited:
            raise ValueError("First-level update is out of scope or overlaps the inherited projection")
        if address in records:
            raise ValueError("A candidate field appears twice")
        if expected != top[identifier][field] or not replacement.strip():
            raise ValueError("Stale baseline value or missing proposed text")
        records[address] = {"review_group": group, "canonical_before": expected,
                            "earlier_unadopted": previous[identifier]["proposed"][field],
                            "candidate_value": replacement,
                            "apply_policy": "additive_scope_fragment_no_full_field_replacement"}

    for identifier in {key[0] for key in records}:
        scoped = {field: records.get((identifier, field), {}).get("candidate_value", top[identifier][field])
                  for field in FIELDS}
        assert scoped["candidate_definition"] != scoped["candidate_exclusion"]
        assert scoped["candidate_inclusion"] != scoped["candidate_exclusion"]
    return records


def main():
    tree = json.loads(fixed(TREE))
    old = json.loads(fixed(OLD_SCOPES))
    inherited_raw = fixed(EARLIER)
    inherited = json.loads(inherited_raw)
    assert tree["g2"] == inherited["limits"]["g2"] == "open"
    assert tree["version"] == "m1-draft.1"
    top = {node["node_id"]: node for node in tree["nodes"] if node["parent_id"] in ("A-ROOT", "E-ROOT")}
    previous = {node["node_id"]: node for node in old["nodes"]}
    assert Counter(row["scheme"] for row in top.values()) == {"A": 15, "E": 7}
    assert all(node["candidate_definition"] == node["candidate_exclusion"] for node in top.values())
    initial_raw, second_raw = fixed(INITIAL), fixed(SECOND)
    initial, second = json.loads(initial_raw), json.loads(second_raw)
    assert second["previous_projection"] == INITIAL and second["previous_projection_sha256"] == fingerprint(initial_raw)
    assert inherited["previous_projection"] == SECOND and inherited["previous_projection_sha256"] == fingerprint(second_raw)
    inherited_records = {node["node_id"]: node["review_fields"] for node in initial["field_review"]}
    for layer in (second, inherited):
        assert set(layer["inherited_candidates"]) == set(inherited_records)
        assert not set(inherited_records) & set(layer["new_candidate_fields"])
        inherited_records.update(layer["new_candidate_fields"])
        assert sum(map(len, inherited_records.values())) == layer["cumulative_candidate_field_count"]
    original_reviewed = set(inherited_records)
    assert len(original_reviewed) == 17 and inherited["cumulative_candidate_field_count"] == 42
    for key, fields in inherited_records.items():
        for field, values in fields.items():
            assert top[key][field] == values["canonical_before"]
            assert previous[key]["proposed"][field] == values["earlier_unadopted"]

    manifests = {}
    additions = []
    for group, (folder, filename, allowed) in GROUPS.items():
        path = f"{folder}/{filename}"
        replay = f"{folder}/verification.json"
        proposal_body = (ROOT / path).read_bytes()
        receipt_body = (ROOT / replay).read_bytes()
        data = json.loads(proposal_body)
        receipt = json.loads(receipt_body)
        assert data["baseline"] == receipt["baseline"] == COMMIT
        manifests[group] = {"source": path, "source_sha256": fingerprint(proposal_body),
                            "receipt": replay, "receipt_sha256": fingerprint(receipt_body)}
        if group == "immunity_and_microecology":
            assert data["limits"]["formal_changes"] == 0 and data["limits"]["g2"] == "open"
            fields = []
            for key, entries in data["candidate_fields"].items():
                for field, row in entries.items():
                    assert row["earlier_unadopted"] == previous[key]["proposed"][field]
                    fields.append((key, field, row["before"], row["candidate"]))
        elif group == "engineering_boundary_only":
            assert data["status"] == "limited_negative_scope_proposal_not_applied"
            fields = [(row["node_id"], row["field"], row["before"], row["after"]) for row in data["changes"]]
        else:
            assert data["apply_to_active_tree"] is False and data["g2"] == "open"
            fields = []
            for row in data["proposals"]:
                key = row["node_id"]
                assert row["apply_policy"] == "additive_scope_fragment_no_full_field_replacement"
                current_ref = row["current_node"]
                past_ref = row["earlier_unadopted_proposal"]
                assert current_ref["path"] == TREE and past_ref["path"] == OLD_SCOPES
                assert tree["nodes"][int(current_ref["pointer"].split("/")[-1])] == top[key]
                assert old["nodes"][int(past_ref["pointer"].split("/")[-1])] == previous[key]
                for field, replacement in row["eligible_for_field_review"].items():
                    fields.append((key, field, top[key][field], replacement))
        assert {row[0] for row in fields} == allowed
        additions.extend((group, *row) for row in fields)

    candidate = apply_candidate(additions, top, previous, original_reviewed)
    new_ids = sorted({key[0] for key in candidate})
    waiting = sorted(set(top) - original_reviewed - set(new_ids))
    assert set(new_ids) == {"A01", "A09", "A11", "A12", "E05"} and not waiting
    assert {field for identifier, field in candidate if identifier in {"A09", "E05"}} == {"candidate_exclusion"}
    control = additions[0]
    invalid = {
        "reject_overlapping_update": additions + [control],
        "reject_authority_scope_spill": [(control[0], "A09", control[2], control[3], control[4])],
        "reject_stale_candidate": [(control[0], control[1], control[2], "", control[4])],
    }
    for name, modified in invalid.items():
        try:
            apply_candidate(modified, top, previous, original_reviewed)
        except ValueError:
            continue
        raise AssertionError(f"Scope conflict was accepted: {name}")

    result = {"baseline": COMMIT, "previous_projection": EARLIER, "previous_projection_sha256": fingerprint(inherited_raw),
              "canonical_top_level_nodes": len(top), "inherited_candidates": sorted(original_reviewed),
              "new_candidates": new_ids, "reviewed_candidate_node_count": len(top) - len(waiting),
              "new_candidate_field_count": len(candidate), "cumulative_candidate_field_count":
              len(candidate) + inherited["cumulative_candidate_field_count"], "other_top_level_nodes_waiting": waiting,
              "full_scope_acceptance": {"completed_by_this_projection": 0, "nodes_pending_full_acceptance_in_projection": sorted(top)},
              "source_manifests": manifests,
              "new_candidate_fields": {identifier: {field: candidate[identifier, field] for field in sorted(FIELDS)
                                                     if (identifier, field) in candidate}
                                       for identifier in new_ids},
              "rejected_synthetic_controls": list(invalid),
              "limits": {"g2": "open", "official_changes": 0, "automatic_conversion": False,
                         "exact_cross_track_equivalences": 0}}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
