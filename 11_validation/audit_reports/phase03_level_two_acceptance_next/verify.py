#!/usr/bin/env python3
"""Audit Level 2 coverage without treating structural validity as science acceptance."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "8c36807a0e40f68a2c81b5d6d4cbb816a151fbec"
PHASE03 = "02_taxonomy/phase_03/baseline/"
M1 = "02_taxonomy/m1/"
SCOPE = json.loads((HERE / "scope_case.json").read_bytes())
VALID_ID = re.compile(r"([AE])(?:-ROOT|[0-9]{2}(?:\.[0-9]{2})*)")


@lru_cache(maxsize=None)
def raw(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=None)
def document(path):
    return json.loads(raw(path))


def resolve(path):
    file, _, locator = path.partition("#")
    found = document(file)
    if locator:
        for token in locator[1:].split("/"):
            found = found[int(token)] if isinstance(found, list) else found[token]
    return found


def ancestors(node, nodes):
    path = [node]
    while nodes[node]["parent_id"]:
        node = nodes[node]["parent_id"]
        assert node not in path and node in nodes
        path.append(node)
    return list(reversed(path))


def check_tree(rows, track, baseline):
    nodes = {n["node_id"]: n for n in rows if n["scheme"] == track}
    assert len(nodes) == sum(n["scheme"] == track for n in rows)
    assert {node_id for node_id, node in nodes.items() if not node["parent_id"]} == {f"{track}-ROOT"}
    members = defaultdict(set)
    for node_id, row in nodes.items():
        match = VALID_ID.fullmatch(node_id)
        assert match and match.group(1) == track
        if row["parent_id"]:
            assert row["parent_id"] in nodes and row["parent_id"] != node_id
            members[row["parent_id"]].add(node_id)
    levels = Counter()
    level_two = {}
    paths = {}
    for node_id, row in nodes.items():
        path = ancestors(node_id, nodes)
        assert path[0] == f"{track}-ROOT"
        paths[node_id] = path
        depth = len(path) - 1
        levels[depth] += 1
        correct_path = " > ".join(nodes[ancestor]["name_zh"] for ancestor in path)
        if baseline:
            assert row["level"] == depth and row["path_ids"] == " > ".join(path)
            assert row["path_zh"] == correct_path
            assert row["child_count"] == len(members[node_id]) and row["is_leaf"] == (not members[node_id])
        else:
            assert [row["name_zh"], row["name_en"]] == [value.strip() for value in (row["name_zh"], row["name_en"])]
            assert row["path"] == correct_path
            peers = members[row["parent_id"]] - {node_id} if row["parent_id"] else set()
            assert len(row["child_ids"]) == len(set(row["child_ids"]))
            assert len(row["peer_ids"]) == len(set(row["peer_ids"]))
            assert set(row["child_ids"]) == members[node_id] and set(row["peer_ids"]) == peers
        if depth == 2:
            level_two[node_id] = {
                "parent": row["parent_id"], "ancestors": path[:-1], "direct_children": len(members[node_id]),
                "has_bilingual_labels": bool(row["name_zh"] and row["name_en"]),
                "has_axis": bool(row.get("classification_basis")),
            }
    return nodes, paths, level_two, levels, members


def coverage_stats(baseline, candidate, baseline_rows, m1_rows, audit_by_id, track):
    before, after = baseline[2], candidate[2]
    assert set(before) <= set(after)
    assert all(before[node_id]["parent"] == after[node_id]["parent"] for node_id in before)
    assert all(item["has_bilingual_labels"] and item["has_axis"] for item in list(before.values()) + list(after.values()))
    inherited = [m1_rows[node_id] for node_id in before]
    complete_fields = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
    assert all(m1_rows[node_id].get(field) for node_id in after for field in complete_fields)
    assert all("占位性定义" in baseline_rows[node_id]["definition_status"] for node_id in before)
    assert all("placeholder_definition" in row["issues"] for row in inherited)
    for node_id in after:
        audit = audit_by_id[node_id]
        assert all(audit["field_checks"].values()) and audit["classification_basis_present"]
        after[node_id]["scientific_review_state"] = audit["scientific_review"]
        after[node_id]["containment_state"] = m1_rows[node_id].get("scientific_containment_status")
        after[node_id]["embedded_source_refs"] = len(m1_rows[node_id].get("authority", []))
    open_boundary = [node_id for node_id in after if after[node_id]["containment_state"] == "open_boundary_conflict"]
    draft_only = sorted(set(after) - set(before))
    omit = [node_id for node_id in after if not m1_rows[node_id].get("family_boundary")]
    tests = {
        "groups_baseline": len(before), "groups_candidate": len(after), "retained_second_level_ids":len(before),
        "draft_second_level_additions": draft_only,
        "candidate_second_level_terminal_ids": sorted(node_id for node_id in after if after[node_id]["direct_children"] == 0),
        "legacy_placeholder_origins":len(inherited),
        "candidate_axis_label_count": len({m1_rows[node_id]["classification_basis"] for node_id in after}),
        "candidate_axis_label_distribution": dict(Counter(m1_rows[node_id]["classification_basis"] for node_id in after)),
        "open_boundary_ids": sorted(open_boundary),
        "missing_inline_family_boundary_ids": sorted(omit),
        "scientific_review_states": dict(Counter(audit_by_id[node_id]["scientific_review"] for node_id in after)),
        "level_two_inventory": after,
    }
    assert (tests["groups_baseline"],tests["groups_candidate"]) == ((72,73) if track == "A" else (33,34))
    assert len(open_boundary) == 10
    assert sum(tests["scientific_review_states"].values()) == len(after)
    assert all(state.endswith("pending_independent_signoff") for state in tests["scientific_review_states"])
    assert tests["candidate_second_level_terminal_ids"] == draft_only
    return tests


def mapping_depth(mappings, examined):
    axes = Counter()
    for item in mappings:
        a, e = item["a_node_id"], item["e_node_id"]
        assert a in examined["A"][0] and e in examined["E"][0]
        assert not examined["A"][4][a] and not examined["E"][4][e]
        depths = (len(examined["A"][1][a])-1, len(examined["E"][1][e])-1)
        axes[f"{depths[0]}-{depths[1]}"] += 1
    assert all(not axis.startswith("2") and not axis.endswith("2") for axis in axes)
    return dict(sorted(axes.items()))


def verify_case(current, scope_review, mappings):
    claim = SCOPE["scope_case"]
    a, e = claim["a_level_two"], claim["e_level_two"]
    current_a, current_e = current["A"][0], current["E"][0]
    path_a, path_e = current["A"][1], current["E"][1]
    e_same = claim["e_same_named_child"]
    assert len(path_a[a]) == len(path_e[e]) == 3
    assert current_a[a]["parent_id"] == claim["a_parent"]
    assert current_e[e_same]["parent_id"] == e and len(path_e[e_same]) == 4
    assert current_a[a]["name_zh"] == current_e[e_same]["name_zh"]
    assert current_e[claim["other_safe_e_child"]]["parent_id"] == e
    assert current_e[claim["other_safe_e_child"]]["name_zh"] == "食品加工与保藏"
    assert not any(m["a_node_id"] == a and m["e_node_id"] == e for m in mappings)

    refs = claim["artifacts"]
    observed = resolve(refs["composition_case"])
    leaf_a, leaf_e = claim["safe_observed_leaf_a"], claim["safe_observed_leaf_e"]
    assert (observed["candidate_a"], observed["candidate_e"]) == (leaf_a, leaf_e)
    assert observed["edition_month"] == "2018-04" and observed["actual_file_rows_verified"] is False
    doc = resolve(refs["composition_official_doc"])
    assert doc["status"] == 200 and doc["locators_found"]["food_unit"] and doc["locators_found"]["nutrient_unit"]
    assert a in path_a[leaf_a] and e_same in path_e[leaf_e]
    conditional = next(m for m in mappings if (m["a_node_id"],m["e_node_id"]) == (leaf_a,leaf_e))
    assert conditional["previous_status"] == "conditional_shared_scope"
    assert conditional["m1_disposition"] == "phase03_conditional_carried"
    standard = resolve(refs["authority_excerpt"])["selected_cells"]
    assert standard["Table 3!B68"] == 3006 and standard["Table 3!D74"] == "Food sustainability"
    loss = resolve(refs["indicator_scope"])
    assert loss["UNSD-1231A"]["scope_markers"]["before_retail"]["found"]
    assert loss["UNSD-1231B"]["scope_markers"]["sector_household"]["found"]
    discovery = resolve(refs["discovery_review"])
    assert discovery["candidate_discovery_entry"]["status"] == "candidate_only"
    assert discovery["existing_scope"]["E04.06"]["status"] == "partially_applicable"
    assert scope_review[a]["scientific_review"].endswith("pending_independent_signoff")
    assert scope_review[e]["scientific_review"].endswith("pending_independent_signoff")
    return {"id":claim["id"],"same_named_nodes_on_levels":[2,3],
            "conditional_food_composition_leaf_verified":True,"scientific_group_equivalence_established":False,
            "food_sustainability_group_coverage_status":"pending"}


def main():
    assert SCOPE["baseline"] == BASE and SCOPE["task"] == "03.02"
    assert SCOPE["original_requirement"].encode() in raw(SCOPE["master_plan"])
    assert b"gpt_draft_received" in raw(SCOPE["historical_record"])
    history = {track: check_tree(document(PHASE03 + f"taxonomy_{track.lower()}.json")["nodes"],track,True)
               for track in ("A","E")}
    current_doc = document(M1 + "candidate_nodes.json")
    current = {track: check_tree(current_doc["nodes"],track,False) for track in ("A","E")}
    assert current_doc["g2"] == "open"
    m1_rows = {row["node_id"]:row for row in current_doc["nodes"]}
    audits = {row["node_id"]:row for row in document(M1 + "node_audit.json")["nodes"]}
    old = {track:coverage_stats(history[track],current[track],history[track][0],m1_rows,audits,track)
           for track in ("A","E")}
    assert old["A"]["draft_second_level_additions"] == ["A03.05"]
    assert old["E"]["draft_second_level_additions"] == ["E01.11"]
    lineage = document(M1 + "node_history.json")
    assert all(node in lineage["added"] for node in ("A03.05","E01.11")) and not lineage["formal_migration"]
    auth = document(M1 + "authority_audit.json")["mappings"]
    new_with_external = {}
    for node in ("A03.05","E01.11"):
        assert not m1_rows[node].get("authority")
        references = [row for row in auth if row["node_id"] == node]
        assert len(references) == 2 and all(record["relation"] == "related" for record in references)
        new_with_external[node] = len(references)
    baseline_maps = document(PHASE03 + "crosswalk.json")["mappings"]
    current_maps = document(M1 + "crosswalk.json")["mappings"]
    assert len(baseline_maps) == 226 and len(current_maps) == 227
    levels = {"baseline":mapping_depth(baseline_maps,history),"current":mapping_depth(current_maps,current)}
    focus = verify_case(current,audits,current_maps)
    print(json.dumps({
        "task":"03.02","baseline":BASE,"status":"structural_completion_science_pending","g2":"open",
        "baseline_tree_nodes":{track:len(history[track][0]) for track in history},
        "current_tree_nodes":{track:len(current[track][0]) for track in current},
        "results":old,"boundary_focus":focus,"mapped_endpoint_depths":levels,
        "new_level_two_external_related_refs":new_with_external,
        "tracker_status_changed":False,"external_requests_or_payloads_opened":0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
