"""Import scoped proposals from the pinned PR #2 research record."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "02_taxonomy/m1"
OUT = ROOT / "02_taxonomy/science_review"
EVIDENCE = ROOT / "07_evidence/governance"
BASE_COMMIT = "f0cefa60a968b017950a774f941921c3d1b95649"
IDS = (7587684076, 7587872668, 7587949368, 7588028139,
       7588313421, 7588314363, 7588315569, 7588419648)
RELATIONS = {"CE": "conditional_same_scope", "AB": "broader_than_candidate",
             "AN": "narrower_than_candidate", "PO": "overlap_candidate", "H": None}
SCOPE_FIELDS = ("candidate_definition", "candidate_inclusion", "candidate_exclusion")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def require(condition, why):
    if not condition:
        raise ValueError(why)


def table(body):
    for line in body.splitlines():
        if line.startswith("|") and line.endswith("|"):
            yield tuple(part.strip() for part in line[1:-1].split("|"))


def keyed(rows, key):
    items = {key(row): row for row in rows}
    require(len(items) == len(rows), "Repeated proposal ID or endpoint")
    return items


def payload_scope(row):
    return {field: row[field] for field in SCOPE_FIELDS}


def assess_roots(node):
    scope = payload_scope(node)
    return bool(all(scope.values()) and scope["candidate_exclusion"] not in
                (scope["candidate_definition"], scope["candidate_inclusion"]))


def node_proposals(comments, nodes, audit):
    roots = {key for key, value in nodes.items() if value["parent_id"] in {"A-ROOT", "E-ROOT"}}
    template_nodes = {row["node_id"] for row in audit if "inherited_generic_definition" in row["flags"]}
    overlays = []
    for row in table(comments[IDS[0]]["body"]):
        if len(row) == 3 and row[0] in roots:
            key, inclusion, exclusion = row
            previous = payload_scope(nodes[key])
            require(not assess_roots(nodes[key]), f"Expected original exclusion contradiction: {key}")
            proposed = {**previous, "candidate_inclusion": inclusion, "candidate_exclusion": exclusion}
            require(assess_roots(proposed), f"Candidate root still has a contradictory field: {key}")
            overlays.append(dict(node_id=key, previous=previous, proposed=proposed,
                                 source_comment=IDS[0], reason="correct_identical_definition_and_exclusion"))
    require(len(overlays) == len(roots) == 22, "Incomplete first-level coverage")
    for row in table(comments[IDS[2]]["body"]):
        if len(row) != 4 or row[0].split()[0] not in template_nodes:
            continue
        key = row[0].split()[0]
        proposed = dict(zip(SCOPE_FIELDS, row[1:]))
        require(assess_roots(proposed), f"Invalid field separation in {key}")
        overlays.append(dict(node_id=key, previous=payload_scope(nodes[key]), proposed=proposed,
                             source_comment=IDS[2], reason="specialized_candidate_definition"))
    keyed(overlays, lambda row: row["node_id"])
    require({r["node_id"] for r in overlays} == roots | template_nodes, "Missing template definition reviews")
    return overlays


def grouped_proposals(comments, audit):
    groups = []
    parent_counts = Counter()
    for row in table(comments[IDS[1]]["body"]):
        if len(row) == 3 and re.fullmatch(r"R\d+", row[0]):
            group, parents, proposal = row
            counts = {key: int(num) for key, num in re.findall(r"([AE]\d+(?:\.\d+)*)\((\d+)\)", parents)}
            require(not (counts.keys() & parent_counts.keys()), "Repeated sibling group")
            parent_counts.update(counts)
            groups.append(dict(rule=group, parents=counts, proposal=proposal))
    actual = Counter(r["parent_id"] for r in audit if "inherited_sibling_scope_question" in r["flags"])
    require(actual == parent_counts, "Sibling group proposals differ from the baseline flags")
    inherited = []
    for row in table(comments[IDS[3]]["body"]):
        if len(row) == 6 and row[0].isdigit():
            number, parents, count, decision, old, proposal = row
            key = int(number)
            require(key == len(inherited) + 1 and decision in {"R", "C"}, "Malformed inheritance record")
            inherited.append(dict(group=key, parents=parents.split("、"), marked_children=int(count),
                                  group_proposal=decision, original_exclusion=old, proposal=proposal))
    expected_count = sum("candidate_exclusion" in row["identical_parent_fields"] or
                         "exclusion" in row["identical_parent_fields"] for row in audit)
    require(sum(row["marked_children"] for row in inherited) == expected_count == 472
            and len(inherited) == 103, "Incomplete inherited exclusions")
    return groups, inherited


def proposed_mappings(comments, nodes, crosswalk, overlays):
    baseline = keyed(crosswalk, lambda r: (r["a_node_id"], r["e_node_id"]))
    matched = {}
    for source in IDS[4:7]:
        for row in table(comments[source]["body"]):
            if len(row) != 6 or not re.fullmatch(r"\d+\*?", row[0]):
                continue
            index, a, e, _, relation, reason = row
            pair = (a, e)
            require(pair in baseline and pair not in matched and relation in RELATIONS, f"Bad mapping proposal {pair}")
            original = baseline[pair]
            matched[pair] = dict(row=int(index.rstrip("*")), a=a, e=e, base_relation=original["a_to_e"],
                                 candidate_kind=relation, scope_condition=reason, source_comment=source)
    require(set(matched) == set(baseline), f"Baseline mapping pairs missing: {set(baseline) - set(matched)}")
    overrides = {}
    for row in table(comments[IDS[7]]["body"]):
        if len(row) == 5 and row[0].isdigit() and (row[1], row[2]) in matched and row[3] in RELATIONS:
            pair = (row[1], row[2])
            require(matched[pair]["row"] == int(row[0]), "Supplemental proposal row id drift")
            overrides[pair] = (row[3], row[4])
    require(len(overrides) == 23, f"Expected 23 contentious rows, got {len(overrides)}")
    for pair, (kind, reason) in overrides.items():
        matched[pair].update(candidate_kind=kind, scope_condition=reason, supplemental_comment=IDS[7])
    for pair in (("A00.01.01", "E00.01.01"), ("A00.01.02", "E00.01.02"), ("A00.01.03", "E00.01.03")):
        matched[pair].update(candidate_kind="PO", supplemental_comment=IDS[7],
                             scope_condition="A/E 一级领域粒度不同，按两轨各自核对跨一级及不可拆分判据；候选部分重叠待实证。")
    require(set(row["row"] for row in matched.values()) == set(range(1, 228)), "Mapping rows are missing or repeated")
    counts = Counter(row["candidate_kind"] for row in matched.values())
    require(counts == {"CE": 202, "AB": 10, "AN": 9, "PO": 4, "H": 2}, f"Unexpected amended distribution {counts}")
    matched[("A03.05", "E01.11")] = dict(
        row=228, a="A03.05", e="E01.11", base_relation=None, candidate_kind="CE",
        scope_condition="细胞或组织层辐射作用的直接生物响应。分子独立测量与整体效应另归，双方规则等待科学裁决。",
        source_comment=IDS[7],
    )
    patches = {r["node_id"]: r["proposed"] for r in overlays}

    def context(key):
        parents = []
        parent = nodes[key]["parent_id"]
        while parent is not None:
            parents.append(parent)
            parent = nodes[parent]["parent_id"]
        return dict(baseline=payload_scope(nodes[key]), proposal=patches.get(key), ancestors=parents)

    for row in matched.values():
        row.update(proposed_relation=RELATIONS[row["candidate_kind"]], status="under_scientific_review",
                   usable_for_automatic_conversion=False, exact_match_authorized=False,
                   a_scope=context(row["a"]), e_scope=context(row["e"]))
    return sorted(matched.values(), key=lambda r: r["row"]), dict(counts)


def build(raw):
    comments = {row["id"]: row for row in raw if row["id"] in IDS}
    require(set(comments) == set(IDS), f"Missing upstream review comments {set(IDS) - set(comments)}")
    for row in comments.values():
        require(BASE_COMMIT in row["body"] and row["html_url"].startswith(
            "https://github.com/TenetJustin/LifeScience-AI4S/pull/2#issuecomment-"),
            f"Unexpected upstream reference: {row['id']}")
    sources = [dict(comment_id=key, url=comments[key]["html_url"], updated_at=comments[key]["updated_at"],
                    body_sha256=hashlib.sha256(comments[key]["body"].encode()).hexdigest())
               for key in IDS]
    nodes = keyed(read(BASE / "candidate_nodes.json")["nodes"], lambda row: row["node_id"])
    audit = read(BASE / "node_audit.json")["nodes"]
    crosswalk = read(BASE / "crosswalk.json")["mappings"]
    overlays = node_proposals(comments, nodes, audit)
    groups, inherited = grouped_proposals(comments, audit)
    mappings, counts = proposed_mappings(comments, nodes, crosswalk, overlays)
    write(EVIDENCE / "m1_science_intake.json", dict(review_base=BASE_COMMIT, sources=sources))
    write(OUT / "proposal_scope.json", dict(base=BASE_COMMIT, status="candidate_only", nodes=overlays))
    write(OUT / "group_reviews.json", dict(base=BASE_COMMIT, sibling_groups=groups, exclusion_groups=inherited))
    with (OUT / "mapping_proposals.jsonl").open("w", encoding="utf-8") as file:
        for row in mappings:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
    return dict(base_commit=BASE_COMMIT, node_scope_proposals=len(overlays),
                conflicting_first_level_exclusions_revised_in_overlay=22,
                template_definition_proposals=len(overlays) - 22,
                sibling_parent_groups=sum(len(g["parents"]) for g in groups),
                sibling_flags=sum(sum(g["parents"].values()) for g in groups),
                shared_exclusion_groups=len(inherited), inherited_flags=sum(g["marked_children"] for g in inherited),
                baseline_crosswalk_reviewed=len(crosswalk), baseline_proposal_counts=counts,
                overlay_mappings=len(mappings), automatic_conversion_authorizations=0,
                science_acceptance="open")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr_comments_json", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(read(args.pr_comments_json)), ensure_ascii=False, indent=2))
