"""Replay audited candidate fields without modifying or converting either taxonomy."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = "02_taxonomy/science_review"
BASE = "96996f798fe87b2084173d50d47d2631647c6aa2"
BATCHES = [17, 18, 19, *range(21, 36)]
ROW_IDS = {62, 82, 83, 84, 85, 89, 90, 91, 95, 96, 97, 98, 99, 100, 101, 136, 224, 225, 226}
REGISTRIES = {"mapping_proposals", "m1_candidate_nodes"}
NODE_FIELDS = {"candidate_definition", "candidate_inclusion", "candidate_exclusion"}
REVERSE = {
    "conditional_same_scope": "conditional_same_scope",
    "broader_than_candidate": "narrower_than_candidate",
    "narrower_than_candidate": "broader_than_candidate",
    "overlap_candidate": "overlap_candidate",
}
CAVEAT = "11_validation/audit_reports/g2_asset_identity_batch31/review.json"
BACKLINKS = {
    62: [CAVEAT],
    98: [f"{REVIEW}/g2_batch21/review.json"],
    136: [f"{REVIEW}/g2_batch35/review.json"],
}


class FixedInputs:
    def __init__(self):
        self.digests = {}

    def read(self, path):
        raw = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
        self.digests[path] = sha256(raw).hexdigest()
        return raw


def read_changes(inputs):
    for number in BATCHES:
        folder = f"{REVIEW}/g2_batch{number}"
        path = f"{folder}/proposed_edits.json"
        raw = json.loads(inputs.read(path))
        if raw["status"] != "proposed_not_applied":
            raise ValueError(f"Only review-stage proposals are eligible: {path}")
        verification = f"{folder}/verification.json"
        receipt = json.loads(inputs.read(verification))
        if (receipt["baseline"] != raw["baseline"] or receipt["g2"] != "open"
                or receipt["formal_acceptance"] is not False
                or receipt["patch_on_repository"] != "not_applied"
                or receipt["candidate_fields_replayed"] != len(raw["changes"])):
            raise ValueError(f"Inconsistent provisional review receipt: {verification}")
        for change in raw["changes"]:
            yield path, verification, raw["baseline"], change


def replay(registries, changes):
    effective = deepcopy(registries)
    prior = {}
    for source, verification, baseline, change in changes:
        registry = change["registry"]
        if registry not in REGISTRIES:
            raise ValueError(f"Unsupported registry: {registry}")
        identity = change.get("row", change.get("id"))
        field = change["field"]
        if isinstance(field, list) and len(field) == 1:
            field = field[0]
        allowed = {"scope_condition"} if registry == "mapping_proposals" else NODE_FIELDS
        if not isinstance(field, str) or field not in allowed:
            raise ValueError(f"Unsupported field: {field}")
        key = (registry, identity, field)
        if key in prior:
            raise ValueError(f"Overlapping proposal: {key}")
        target = effective[registry].get(identity)
        if not target or target.get(field) != change["before"]:
            raise ValueError(f"Stale or missing original field: {key}")
        after = change["after"]
        if not isinstance(after, str) or not after.strip() or after == change["before"]:
            raise ValueError(f"Empty or unchanged proposal: {key}")
        target[field] = after
        prior[key] = {
            "source": source,
            "source_verification": verification,
            "source_baseline": baseline,
            "original": change["before"],
        }
    return effective, prior


def parents(nodes, node_id, scheme):
    chain = []
    cursor = node_id
    while (parent := nodes[cursor]["parent_id"]) is not None:
        if parent in chain or parent == node_id or cursor not in nodes[parent]["child_ids"]:
            raise ValueError(f"Invalid containment path for {node_id}")
        if nodes[parent]["scheme"] != scheme:
            raise ValueError(f"Parent crosses track for {node_id}")
        chain.append(parent)
        cursor = parent
    if cursor != f"{scheme}-ROOT":
        raise ValueError(f"Unrecognized root for {node_id}")
    return chain


def check_negative_examples(registries, changes):
    source, verification, baseline, example = changes[0]
    negatives = [
        ("overlapping_proposal", [changes[0], changes[0]], "Overlapping proposal"),
        ("stale_original", [(source, verification, baseline, {**example, "before": ""})],
         "Stale or missing original field"),
        ("automatic_conversion_edit", [(source, verification, baseline,
                                        {**example, "field": "usable_for_automatic_conversion"})], "Unsupported field"),
        ("blank_after", [(source, verification, baseline, {**example, "after": " "})],
         "Empty or unchanged proposal"),
    ]
    for name, items, expected in negatives:
        try:
            replay(registries, items)
        except ValueError as error:
            if not str(error).startswith(expected):
                raise
        else:
            raise AssertionError(f"Invalid candidate was accepted: {name}")
    return [name for name, _, _ in negatives]


def build():
    inputs = FixedInputs()
    tree_path = "02_taxonomy/m1/candidate_nodes.json"
    rows_path = f"{REVIEW}/mapping_proposals.jsonl"
    tree = json.loads(inputs.read(tree_path))
    rows = [json.loads(line) for line in inputs.read(rows_path).splitlines()]
    registered = {"m1_candidate_nodes": {node["node_id"]: node for node in tree["nodes"]},
                  "mapping_proposals": {row["row"]: row for row in rows}}
    assert len(registered["mapping_proposals"]) == len(rows) == 228
    assert tree["g2"] == "open" and tree["version"] == "m1-draft.1"
    changes = list(read_changes(inputs))
    for baseline in dict.fromkeys(change[2] for change in changes):
        assert subprocess.run(["git", "merge-base", "--is-ancestor", baseline, BASE], cwd=ROOT,
                              stdout=subprocess.DEVNULL, check=False).returncode == 0
    effective, prior = replay(registered, changes)

    case = json.loads(inputs.read(CAVEAT))
    calls = case["calls_supplement"]
    assert calls["outer_manifest_object_count"] == 1
    assert calls["only_outer_manifest_attachment"]["name"].endswith(".docx")
    assert not calls["sound_recording_is_a_separately_listed_file"]
    assert not calls["whether_docx_contains_embedded_audio_verified"]
    assert not calls["calls_and_flight_exact_shared_individual_event_or_file_evidence"]
    assert not case["flight_events"]["concept_terms_override_exact_release"]
    extra_evidence = {
        62: "灰雁叫声补充发行 v2 的外层清单只有一份 DOCX。独立音频、内嵌内容及同个体配对均待证。",
        98: "第 21 批的双轨叶节点范围和第 98 条条件一起在候选预览回放。",
        136: "住院或护理事件、费用障碍家庭和登记死亡各有不同计数单位，未核医疗服务与结果配对。",
    }
    landscape = json.loads(inputs.read(f"{REVIEW}/g2_batch21/verification.json"))
    care = json.loads(inputs.read(f"{REVIEW}/g2_batch35/verification.json"))
    assert landscape["mapping_row"] == 98 and landscape["candidate_fields_replayed"] == 7
    assert care["mapping_row"] == 136 and care["service_effects_independently_verified"] == 0
    for number in (98, 136):
        json.loads(inputs.read(BACKLINKS[number][0]))

    preview_nodes = []
    for node_id, changed in effective["m1_candidate_nodes"].items():
        initial = registered["m1_candidate_nodes"][node_id]
        if changed != initial:
            preview_nodes.append({
                "node_id": node_id,
                "path": initial["path"],
                "ancestors": parents(effective["m1_candidate_nodes"], node_id, initial["scheme"]),
                "candidate_changes": {field: {**prior["m1_candidate_nodes", node_id, field],
                                              "preview": changed[field]}
                                      for field in sorted(NODE_FIELDS)},
            })

    preview_rows = []
    for number, changed in sorted(effective["mapping_proposals"].items()):
        original = registered["mapping_proposals"][number]
        assert original["status"] == changed["status"] == "under_scientific_review"
        assert not (original["usable_for_automatic_conversion"] or changed["usable_for_automatic_conversion"])
        assert not (original["exact_match_authorized"] or changed["exact_match_authorized"])
        if changed == original:
            continue
        row_provenance = prior["mapping_proposals", number, "scope_condition"]
        relation = changed["proposed_relation"]
        links = {}
        for track in ("a", "e"):
            node_id = changed[track]
            chain = parents(effective["m1_candidate_nodes"], node_id, track.upper())
            assert chain == changed[f"{track}_scope"]["ancestors"]
            links[track] = {"node_id": node_id, "ancestors": chain}
        preview_rows.append({
            "row": number,
            "a": links["a"],
            "e": links["e"],
            "a_to_e_relation": relation,
            "e_to_a_relation": REVERSE[relation],
            "original_scope": row_provenance["original"],
            "preview_scope": changed["scope_condition"],
            "proposal": {key: value for key, value in row_provenance.items() if key != "original"},
            "additional_evidence": BACKLINKS.get(number, []),
            "evidence_limit": extra_evidence.get(number),
            "automatic_conversion": False,
        })

    assert {row["row"] for row in preview_rows} == ROW_IDS
    assert all(REVERSE[REVERSE[relation]] == relation for relation in REVERSE)
    row84 = next(item for item in preview_rows if item["row"] == 84)
    assert row84["a_to_e_relation"] == "narrower_than_candidate"
    assert row84["e_to_a_relation"] == "broader_than_candidate"
    assert {node["node_id"] for node in preview_nodes} == {"A06.04.04", "E02.03.01.04"}
    report = {
        "baseline": BASE,
        "taxonomy_version": tree["version"],
        "preview_status": "research_review_only",
        "g2": "open",
        "historical_rows": len(rows),
        "changed_mapping_conditions": len(preview_rows),
        "unchanged_mapping_rows": len(rows) - len(preview_rows),
        "changed_candidate_node_fields": sum(len(node["candidate_changes"]) for node in preview_nodes),
        "candidate_node_count": len(preview_nodes),
        "formal_registries_changed": False,
        "automatic_conversion_authorized": False,
        "negative_checks": check_negative_examples(registered, changes),
        "input_sha256": inputs.digests,
    }
    return report, {"baseline": BASE, "g2": "open", "status": "research_preview",
                    "mappings": preview_rows, "nodes": preview_nodes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Output the review-stage projection")
    options = parser.parse_args()
    summary, preview = build()
    print(json.dumps(preview if options.preview else summary, ensure_ascii=False, indent=2))
