"""Rebuild the M1 taxonomy and audit overlays without modifying the Phase 03 inputs."""

import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "02_taxonomy/phase_03/review"
OUT = ROOT / "02_taxonomy/m1"
VERSION = "m1-draft.1"
OLD_VERSION = "phase03-v1.0"


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def write_records(path, field, rows, **metadata):
    # Put each record on a single line so a Git diff identifies changed records.
    header = json.dumps(metadata, ensure_ascii=False, indent=2).removesuffix("\n}")
    chunks = [header, f',\n  "{field}": [\n']
    chunks.append(",\n".join("    " + json.dumps(row, ensure_ascii=False) for row in rows))
    chunks.append("\n  ]\n}\n")
    path.write_text("".join(chunks))


def tsv(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def by_key(rows, key):
    indexed = {row[key]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"Duplicate {key}")
    return indexed


def revised_nodes(baseline, edits, issues):
    nodes = {key: dict(record) for key, record in baseline.items()}
    for edit in edits.values():
        old_id, key = edit["old_id"], edit["node_id"]
        node = nodes.pop(old_id) if old_id else {}
        node.update(
            node_id=key, scheme=key[0], parent_id=edit["parent_id"],
            name_zh=edit["name_zh"], name_en=edit["name_en"],
            candidate_definition=edit["definition"], candidate_inclusion=edit["inclusion"],
            candidate_exclusion=edit["exclusion"], classification_basis=edit["basis"],
            evidence_ids=edit["evidence"].split("|"),
        )
        node["m1_scope"] = "targeted_revision" if old_id else "new_candidate"
        if key in nodes:
            raise ValueError(f"Duplicate revised node {key}")
        nodes[key] = node

    children = defaultdict(list)
    for key, node in nodes.items():
        parent = node["parent_id"]
        if parent:
            if parent not in nodes or parent[0] != key[0]:
                raise ValueError(f"Invalid parent {key}: {parent}")
            if parent != f"{key[0]}-ROOT" and key.rsplit(".", 1)[0] != parent:
                raise ValueError(f"Incorrect candidate path segment on {key}")
            children[parent].append(key)
        elif key not in {"A-ROOT", "E-ROOT"}:
            raise ValueError(f"Unexpected root {key}")

    separators = {key: node["path"].replace(baseline[node["parent_id"]]["path"], "", 1)
                  .removesuffix(node["name_zh"]) for key, node in baseline.items() if node["parent_id"]}
    if set(separators.values()) != {" > "}:
        raise ValueError(f"Unexpected path separator: {set(separators.values())}")
    for key, node in nodes.items():
        path = [node["name_zh"]]
        parent = node["parent_id"]
        visited = {key}
        while parent:
            if parent in visited:
                raise ValueError(f"Parent cycle: {key}")
            visited.add(parent)
            path.append(nodes[parent]["name_zh"])
            parent = nodes[parent]["parent_id"]
        node["path"] = " > ".join(reversed(path))
        node["child_ids"] = sorted(children[key])
        node["peer_ids"] = sorted(set(children[node["parent_id"]]) - {key}) if node["parent_id"] else []
        if node.get("issues"):
            node["m1_issue_refs"] = sorted(set(node["issues"]) & issues)
    return nodes


def audit_authorities(nodes, old_to_new):
    program = read(BASE / "authority_mapping.json")
    baseline = program["mappings"]
    new = [
        (key, endpoint)
        for key in ("A03.05", "E01.11")
        for endpoint in ("GB-T-13745:18034", "GB-T-13745:1803420")
    ]
    new.extend((key, "NSFC:C07") for key in ("A03.02.04", "E01.05.03"))
    endpoints = {m["endpoint"] for m in baseline} | {endpoint for _, endpoint in new}
    normalized = ROOT / "01_research/classification_standards/normalized/nodes.jsonl.gz"
    with gzip.open(normalized, "rt") as archive:
        official = {n["id"]: n for line in archive if (n := json.loads(line))["id"] in endpoints}
    rows = []
    for mapping in baseline:
        key = old_to_new.get(mapping["node_id"], mapping["node_id"])
        if key not in nodes:
            raise ValueError(f"Unknown authority mapping node {key}")
        entry = official.get(mapping["endpoint"])
        if entry is None:
            receipt = "official_endpoint_unresolved"
        elif all(mapping.get(field) == entry.get(source) for field, source in (
            ("source_label", "label"), ("source_version", "version"), ("source_locator", "locator"),
            ("authority_evidence_id", "evidence_id")
        )):
            receipt = "source_fields_reproduced"
        else:
            receipt = "source_field_discrepancy"
        rows.append({**mapping, "node_id": key, "phase03_node_id": mapping["node_id"],
                     "m1_source_check": receipt, "m1_scope_check": "candidate_related_pending_semantic_review"})
    for key, endpoint in new:
        entry = official[endpoint]
        rows.append(dict(node_id=key, endpoint=endpoint, source_label=entry["label"],
                         source_version=entry["version"], source_locator=entry["locator"],
                         source_definition=entry.get("definition"), relation="related",
                         authority_evidence_id=entry["evidence_id"], m1_source_check="source_fields_reproduced",
                         m1_scope_check="professional_anchor_scope_not_equivalence",
                         scope_reason=("国标可定位放射生物学及其细胞分支。M1 入口另按观测层级限制，外延需独立审定。"
                                       if entry["system"] == "GB-T-13745"
                                       else "基金委申请代码可定位细胞生物学上位研究范围，无法确定自然动态边界。")))
    return rows


def audit_nodes(nodes, authorities):
    by_node = defaultdict(list)
    for row in authorities:
        by_node[row["node_id"]].append(row)
    rows = []
    for key, n in sorted(nodes.items()):
        fields = [n.get(f"candidate_{field}", "") for field in ("definition", "inclusion", "exclusion")]
        parent = nodes.get(n["parent_id"], {})
        matching = [field for field, value in zip(("definition", "inclusion", "exclusion"), fields)
                    if value and value == parent.get(f"candidate_{field}")]
        links = Counter(row["m1_source_check"] for row in by_node[key])
        flags = []
        if fields[0].startswith(("聚焦", "按「")) and "m1_scope" not in n:
            flags.append("inherited_generic_definition")
        if matching:
            flags.append("verbatim_parent_fields")
        if not all(fields) or not n.get("classification_basis"):
            flags.append("missing_definition_or_scope_field")
        if not links["source_fields_reproduced"]:
            flags.append("no_reproduced_authority_anchor")
        if n.get("sibling_basis_issues"):
            flags.append("inherited_sibling_scope_question")
        rows.append(dict(
            node_id=key, parent_id=n["parent_id"], path=n["path"],
            field_checks=dict(zip(("definition", "inclusion", "exclusion"), map(bool, fields))),
            classification_basis_present=bool(n.get("classification_basis")), identical_parent_fields=matching,
            authority_source_checks=dict(links), flags=flags, peer_ids=n["peer_ids"],
            prior_semantic_status=n.get("semantic_definition_status"),
            prior_containment_status=n.get("scientific_containment_status"),
            targeted_revision=n.get("m1_scope"),
            scientific_review="m1_proposal_pending_independent_signoff" if "m1_scope" in n
            else "inherited_scope_pending_independent_signoff"
        ))
    return rows


def revise_crosswalk(nodes, old_to_new):
    baseline = read(BASE / "crosswalk.json")
    inverse = baseline["relation_reverse"]
    decisions = {(r["a_node_id"], r["e_node_id"]): r for r in tsv(OUT / "mapping_decisions.tsv")}
    required = {(r["a_node_id"], r["e_node_id"]) for r in baseline["mappings"]
                if r["status"] in {"revise", "shared_scope_evidence_needed", "hold"}}
    if decisions.keys() != required:
        raise ValueError(f"M1 mapping decisions do not match the 23 source rows: {decisions.keys() ^ required}")
    rows = []
    for old in baseline["mappings"]:
        a, e = old["a_node_id"], old["e_node_id"]
        target = old_to_new.get(e, e)
        review = decisions.get((a, e))
        relation = old["proposed_a_to_e"]
        disposition = "phase03_conditional_carried"
        reason = old["rationale"]
        if review:
            relation = review["relation"] or None
            disposition = review["disposition"]
            reason = review["reason"]
        elif target != e:
            relation, disposition = "equivalent", "conditional_after_reparent"
            reason = "共同范围限独立交付的工程细胞系统及其直接评价。组织或代谢和生产目的另主归。"
        rows.append(dict(a_node_id=a, e_node_id=target, a_to_e=relation,
                         e_to_a=inverse.get(relation), m1_disposition=disposition, rationale=reason,
                         phase03_pair=[a, e], previous_status=old["status"],
                         phase03_a_scope=old["a_applicable_scope"], phase03_e_scope=old["e_applicable_scope"],
                         a_scope=nodes[a]["candidate_inclusion"], e_scope=nodes[target]["candidate_inclusion"],
                         a_exclusion=nodes[a]["candidate_exclusion"], e_exclusion=nodes[target]["candidate_exclusion"],
                         evidence_ids=old["evidence_ids"].split("|"),
                         unreviewed_endpoint_scope_changed=review is None and target == e and
                         ("m1_scope" in nodes[a] or "m1_scope" in nodes[target])))
    rows.append(dict(a_node_id="A03.02.04", e_node_id="E01.05.03", a_to_e="equivalent", e_to_a="equivalent",
                     m1_disposition="new_conditional_proposal", phase03_pair=None, previous_status=None,
                     rationale="限自然状态轨迹与细胞层级，须排除干预、特别周期或以发育阶段和组织为主的研究。",
                     evidence_ids=["P03-SRC-25", "P03-A-NODES-JSON", "P03-E-NODES-JSON"]))
    pairs = {(r["a_node_id"], r["e_node_id"]) for r in rows}
    if len(pairs) != len(rows):
        raise ValueError("Duplicate crosswalk pairs")
    return rows


def build():
    baseline = by_key(read(BASE / "definitions.json")["nodes"], "node_id")
    edits = by_key(tsv(OUT / "node_edits.tsv"), "node_id")
    inherited = by_key(read(BASE / "conflict_register.json")["items"], "issue_id")
    decisions = by_key(tsv(OUT / "conflict_decisions.tsv"), "issue_id")
    if inherited.keys() != decisions.keys():
        raise ValueError("M1 conflict review does not cover the Phase 03 register")
    nodes = revised_nodes(baseline, edits, set(decisions))
    moves = {e["old_id"]: e["node_id"] for e in edits.values() if e["old_id"] and e["node_id"] != e["old_id"]}
    paths = []
    manual = {
        "E01.05.02.05": ["E01.05.02.05", "E01.05.03"],
        "A03.02.03": ["A03.02.03", "A03.02.04", "A03.05"],
        "E05.02.02.02": ["E05.02.02.02", "E05.02.03"],
        "E05.02.01.02": ["E05.02.01.02", "E05.02.03"],
        "A09.01.03": ["A09.01.03", "A09.04.01"],
        "E01.07.03.02": ["E01.07.03.02", "E01.06"],
        "A07.05.01": ["A07.05.01", "A07.05.03"],
        "E03.02.02.01": ["E03.02.02.01", "E03.02.02.03"],
    }
    for old_id, n in baseline.items():
        keys = manual.get(old_id, [moves.get(old_id, old_id)])
        updated = nodes[keys[0]]
        status = "manual_asset_reassessment" if old_id in manual else (
            "reparented" if old_id in moves else
            "revision_same_id" if updated.get("m1_scope") else
            "ancestor_path_changed" if n["path"] != updated["path"] else "unchanged")
        paths.append(dict(old_node_id=old_id, old_path=n["path"], action=status,
                          targets=[dict(node_id=key, path=nodes[key]["path"]) for key in keys]))
    authorities = audit_authorities(nodes, moves)
    audits = audit_nodes(nodes, authorities)
    crosswalk = revise_crosswalk(nodes, moves)
    conflicts = [{**inherited[key], "m1_rule": v, "state": "proposed_pending_science_review"}
                 for key, v in decisions.items()]
    write_records(OUT / "candidate_nodes.json", "nodes", [nodes[key] for key in sorted(nodes)],
                  version=VERSION, g2="open", baseline=OLD_VERSION)
    write_records(OUT / "node_history.json", "historical_paths", paths, from_version=OLD_VERSION,
                  to_version=VERSION, key_type="research_node_id", formal_migration=False,
                  added=[e["node_id"] for e in edits.values() if not e["old_id"]])
    write_records(OUT / "authority_audit.json", "mappings", authorities, version=VERSION)
    write_records(OUT / "node_audit.json", "nodes", audits, version=VERSION)
    write_records(OUT / "crosswalk.json", "mappings", crosswalk, version=VERSION, status="conditional_proposals")
    write(OUT / "conflict_review.json", dict(version=VERSION, items=conflicts))
    for direction in ("a_to_e", "e_to_a"):
        sides = ("a_node_id", "e_node_id") if direction == "a_to_e" else ("e_node_id", "a_node_id")
        with (OUT / f"{direction}.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("from_node_id", "to_node_id", "relation", "status", "rationale"))
            writer.writerows((row[sides[0]], row[sides[1]], row[direction], row["m1_disposition"], row["rationale"])
                             for row in crosswalk)
    return dict(baseline_nodes=len(baseline), nodes=dict(Counter(n["scheme"] for n in nodes.values())),
                conflict_dispositions=len(conflicts), targeted_mapping_decisions=23,
                crosswalk_rows=len(crosswalk), authority_rows=len(authorities),
                authority_checks=dict(Counter(r["m1_source_check"] for r in authorities)),
                audit_flags=dict(Counter(flag for row in audits for flag in row["flags"])),
                path_actions=dict(Counter(p["action"] for p in paths)))


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
