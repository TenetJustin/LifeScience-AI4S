"""Reconcile overlapping A/E draft scopes in review-only projections."""

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVISION = "694aa11a86a319f550584f50fcf20ff43b0c8589"
REVIEW = "02_taxonomy/science_review"
NODE = "m1_candidate_nodes"
MAP = "mapping_proposals"
REPLAY = f"{REVIEW}/mapping_scope_preview_next/verify.py"
MOVEMENT_FIELDS = {
    "A04.03": {"candidate_inclusion"},
    "E01.08.02": {"candidate_definition", "candidate_inclusion"},
    "A04.03.01": {"candidate_definition", "candidate_inclusion", "candidate_exclusion"},
    "E01.08.02.01": {"candidate_definition", "candidate_inclusion", "candidate_exclusion"},
}
CLINICAL_FIELDS = {node: {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
                   for node in ("A07.06", "E03.02.03")}


class Pinned:
    def __init__(self):
        self.digests = {}

    def read(self, path):
        body = subprocess.check_output(["git", "show", f"{REVISION}:{path}"], cwd=ROOT)
        self.digests[path] = sha256(body).hexdigest()
        return body

    def document(self, path):
        return json.loads(self.read(path))


def load_replay(fixed):
    path = ROOT / REPLAY
    if fixed.read(REPLAY) != path.read_bytes():
        raise ValueError("Historical replay script differs from the pinned version")
    spec = spec_from_file_location("historical_candidate_replay", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the established candidate replay")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def field_name(change):
    fields = change["field"]
    return fields[0] if isinstance(fields, list) and len(fields) == 1 else fields


def address(change):
    return change["registry"], change.get("id", change.get("row")), field_name(change)


def check_group(changes, number, node_fields):
    required = {(MAP, number, "scope_condition")}
    required.update((NODE, node_id, field) for node_id, fields in node_fields.items() for field in fields)
    found = [address(change) for change in changes]
    if len(found) != len(required) or set(found) != required:
        raise ValueError(f"Missing or duplicate linked edit for row {number}")


def check_prior_scope(registry, old_change, old_projection, movement):
    old = movement["predecessor_preview"]
    prior = next(row for row in old_projection["mappings"] if row["row"] == 62)
    key = "scope_condition"
    valid = (old["replace_if_preview_is_base"] is True
             and old_change[0]["before"] == registry[62][key] == prior["original_scope"]
             and old_change[0]["after"] == prior["preview_scope"] == old["exact_scope"])
    if not valid:
        raise ValueError("Predecessor row 62 scope does not match its published preview")
    return prior


def require_review(fixed, number, expected_fields):
    folder = f"{REVIEW}/g2_batch{number}"
    path = f"{folder}/proposed_edits.json"
    verification = f"{folder}/verification.json"
    proposed = fixed.document(path)
    check = fixed.document(verification)
    if (proposed["status"] != "proposed_not_applied" or check["g2"] != "open"
            or check["formal_acceptance"] is not False or check["baseline"] != proposed["baseline"]
            or len(proposed["changes"]) != expected_fields):
        raise ValueError(f"Inconsistent review state in batch {number}")
    return path, verification, proposed


def historical_clinical_scope(fixed, original, active_preview):
    dependency = original["requires_existing_proposal"]
    recorded = fixed.document(dependency["path"])["changes"]
    fields = dependency["parent_fields"]
    existing = [change for change in recorded if change["registry"] == NODE and change["id"] in CLINICAL_FIELDS]
    assert fields == existing
    # The saved through-16 receipt predates this projection. Re-run its public preview mode.
    legacy_program = f"{REVIEW}/combined_scoped_preview/verify.py"
    assert fixed.read(legacy_program) == (ROOT / legacy_program).read_bytes()
    legacy_output = subprocess.check_output([sys.executable, "-B", legacy_program, "--through", "16", "--preview"], cwd=ROOT)
    historical = json.loads(legacy_output)
    for field in fields:
        node_id, name = field["id"], field_name(field)
        assert historical["nodes_and_ancestors"][node_id][name] == field["after"]
        assert active_preview[NODE][node_id][name] == field["before"]
    return dependency["path"], fields


def check_who(fixed):
    path = HERE / "who_receipts.json"
    captures = json.loads(path.read_text())
    canonical, synthesized = captures
    receipt = fixed.document(f"{REVIEW}/g2_batch37/source_receipts.json")
    prior = next(entry for entry in receipt["sources"] if entry["id"] == "WHO_PREVALENCE_1990_2021")
    displayed = re.sub(r"\D", "", canonical["isbn_displayed"])
    assert displayed == "9789240068315"
    assert canonical["requested_url"] == prior["requested_url"] == canonical["canonical"][0]
    assert canonical["status"] == 200 and canonical["isbn_visible"] and canonical["response_bytes"] > 0
    assert synthesized["requested_url"].endswith(displayed) and synthesized["status"] == 404
    assert re.fullmatch(r"[0-9a-f]{64}", canonical["response_sha256"])
    for entry in captures:
        assert datetime.fromisoformat(entry["retrieved_at_utc"]).utcoffset() is not None
    return {"official_url": canonical["requested_url"], "printed_isbn": displayed,
            "constructed_url_http_status": synthesized["status"], "fresh_receipt_sha256": sha256(path.read_bytes()).hexdigest()}


def build():
    fixed = Pinned()
    tool = load_replay(fixed)
    canonical = fixed.document("02_taxonomy/m1/candidate_nodes.json")
    rows = [json.loads(line) for line in fixed.read(f"{REVIEW}/mapping_proposals.jsonl").splitlines()]
    base = {NODE: {node["node_id"]: node for node in canonical["nodes"]}, MAP: {row["row"]: row for row in rows}}
    assert canonical["g2"] == "open" and canonical["version"] == "m1-draft.1"
    assert len(base[MAP]) == len(rows) == 228
    movement_path, movement_receipt, movement = require_review(fixed, 38, 10)
    clinical_path, clinical_receipt, clinical = require_review(fixed, 37, 1)
    if not movement["apply_as_group"]:
        raise ValueError("Movement edit is required to be atomic")
    predecessor = movement["predecessor_preview"]
    old_projection = fixed.document(predecessor["integrated_preview"])
    earlier = fixed.document(predecessor["earlier_batch"])
    row62 = check_prior_scope(base[MAP], earlier["changes"], old_projection, movement)

    # Keep the previous projection as the source of earlier mapping and node field values.
    active = deepcopy(base)
    for observed in old_projection["mappings"]:
        target = active[MAP][observed["row"]]
        assert target["scope_condition"] == observed["original_scope"]
        target["scope_condition"] = observed["preview_scope"]
    for node in old_projection["nodes"]:
        for field, record in node["candidate_changes"].items():
            target = active[NODE][node["node_id"]]
            assert target[field] == record["original"]
            target[field] = record["preview"]

    older = movement["earlier_e_parent_proposal"]
    old_parent, = [node for node in fixed.document(older["source"])["nodes"] if node["node_id"] == older["id"]]
    assert old_parent["proposed"] == older["exact_fields"]
    assert set(older["overlap"]) == MOVEMENT_FIELDS[older["id"]]
    older_exclusion = old_parent["proposed"]["candidate_exclusion"]
    current_exclusion = active[NODE][older["id"]]["candidate_exclusion"]
    assert older_exclusion != current_exclusion

    parent_source, parents = historical_clinical_scope(fixed, clinical, active)
    clinical_changes = parents + clinical["changes"]
    check_group(movement["changes"], 62, MOVEMENT_FIELDS)
    check_group(clinical_changes, 121, CLINICAL_FIELDS)
    accepted = []
    for item in movement["changes"]:
        change = deepcopy(item)
        if address(change) == (MAP, 62, "scope_condition"):
            assert change["before"] == base[MAP][62]["scope_condition"]
            change["before"] = row62["preview_scope"]
        accepted.append((movement_path, movement_receipt, movement["baseline"], change))
    accepted.extend((parent_source, clinical_receipt, clinical["baseline"], change) for change in parents)
    accepted.extend((clinical_path, clinical_receipt, clinical["baseline"], change) for change in clinical["changes"])
    candidate, previous = tool.replay(active, accepted)

    preview_nodes = {}
    audit_paths = {}
    for registry, identifier, field in previous:
        if registry == NODE:
            preview_nodes.setdefault(identifier, {})[field] = {
                **previous[registry, identifier, field],
                "canonical": base[NODE][identifier][field],
                "candidate": candidate[NODE][identifier][field],
            }
    for number in (62, 121):
        item = candidate[MAP][number]
        audit_paths[number] = {scheme: [item[scheme.lower()], *tool.parents(
            candidate[NODE], item[scheme.lower()], scheme)] for scheme in ("A", "E")}
        assert item["proposed_relation"] == base[MAP][number]["proposed_relation"] == "conditional_same_scope"
        assert item["usable_for_automatic_conversion"] is False and item["exact_match_authorized"] is False

    endpoints = set(path[0] for index in audit_paths.values() for path in index.values())
    ancestor_flags = []
    for node_id in sorted({node for index in audit_paths.values() for chain in index.values() for node in chain} - endpoints):
        node = candidate[NODE][node_id]
        if node["candidate_definition"] == node["candidate_exclusion"]:
            ancestor_flags.append({"node": node_id, "finding": "definition_and_exclusion_repeat",
                                   "needs_semantic_check": True})
    assert {flag["node"] for flag in ancestor_flags} == {"A04", "A07", "E01", "E03"}
    top_level = {}
    for scheme in ("A", "E"):
        top = [node for node in base[NODE].values() if node["parent_id"] == f"{scheme}-ROOT"]
        duplicated = [node["node_id"] for node in top
                      if node["candidate_definition"] == node["candidate_exclusion"]]
        top_level[scheme] = {"node_count": len(top), "definition_equals_exclusion": duplicated}
    assert {scheme: (report["node_count"], len(report["definition_equals_exclusion"]))
            for scheme, report in top_level.items()} == {"A": (15, 15), "E": (7, 7)}
    for neighbor in sorted(set(movement["untouched_neighbors"]) | set(clinical["fixed_neighbor_rows"])):
        assert active[MAP][neighbor] == candidate[MAP][neighbor]
    assert candidate[NODE][older["id"]]["candidate_exclusion"] == current_exclusion
    assert sum(a != candidate[MAP][row] for row, a in active[MAP].items()) == 2

    tests = {
        "reject_partial_movement_change": lambda: check_group(movement["changes"][:-1], 62, MOVEMENT_FIELDS),
        "reject_missing_clinical_parent_edit": lambda: check_group(clinical_changes[1:], 121, CLINICAL_FIELDS),
        "reject_conflicting_duplicate": lambda: tool.replay(active, accepted + [accepted[0]]),
        "reject_stale_predecessor_scope": lambda: check_prior_scope(
            base[MAP], earlier["changes"], old_projection,
            {**movement, "predecessor_preview": {**predecessor, "exact_scope": ""}}),
    }
    for test, run in tests.items():
        try:
            run()
        except ValueError:
            continue
        raise AssertionError(f"Rejected linked scope validation did not fail: {test}")

    catalog = check_who(fixed)
    preview_rows = {
        str(number): {
            "canonical_scope": base[MAP][number]["scope_condition"],
            "prior_preview_scope": active[MAP][number]["scope_condition"],
            "candidate_scope": candidate[MAP][number]["scope_condition"],
            "relation": "conditional_same_scope",
            "paths_leaf_to_root": audit_paths[number],
        } for number in (62, 121)
    }
    limits = {"g2": "open", "formal_changes": 0, "automatic_conversion": False,
              "new_real_asset_admissions": 0}
    postponed = {"node_id": older["id"], "field": "candidate_exclusion",
                 "current": current_exclusion, "historical_proposal": older_exclusion,
                 "decision": "separate_scientific_review_required"}
    preview = {"baseline": REVISION, "mappings": preview_rows, "node_candidate_fields": preview_nodes,
               "older_exclusion_preserved_for_review": postponed, "ancestor_boundary_flags": ancestor_flags,
               "top_level_field_comparison": top_level,
               "who_publication_link": catalog, "limits": limits}
    tallies = Counter(key[0] for key in previous)
    report = {"baseline": REVISION, "atomic_groups": [62, 121],
              "modified_mapping_conditions_in_projection": tallies[MAP],
              "modified_node_fields_in_projection": tallies[NODE], "nodes_in_projection": len(preview_nodes),
              "historical_mapping_rows": len(rows), "ancestor_boundary_flags": ancestor_flags,
              "top_level_field_comparison": top_level,
              "who_publication_link": catalog, "negative_controls": list(tests),
              "input_sha256": fixed.digests, "limits": limits}
    return report, preview


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview", action="store_true")
    args = cli.parse_args()
    result, preview = build()
    print(json.dumps(preview if args.preview else result, ensure_ascii=False, indent=2))
