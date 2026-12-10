"""Draft and trace Phase 05 demand records against the M1 taxonomy and sources."""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from taxonomy import OUT as TAXONOMY, ROOT, VERSION, by_key, read, tsv, write

SOURCE = ROOT / "01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02"
OUT = ROOT / "01_research/phase_05/m1"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def unique_ids(*sources):
    return list(dict.fromkeys(ref for source in sources for ref in (source or "").split(";") if ref))


def proposed_paths(node_ids, old_paths, nodes, record):
    revised = []
    intervention_demands = {"DREQ-0119", "DREQ-0120", "DREQ-0121", "DREQ-0122", "DREQ-0123"}
    intervention_paths = {"A03.02.03", "E01.05.02.05"}
    for key in node_ids:
        change = old_paths.get(key)
        if change is None:
            revised.append(dict(source_node_id=key, node_id=None, state="source_path_unresolved"))
            continue
        targets = change["targets"]
        state = "migrated_research_only"
        if change["action"] == "manual_asset_reassessment":
            if record["demand_id"] in intervention_demands and key in intervention_paths:
                targets = [targets[0]]
                state = "editorial_scope_check"
            else:
                state = "pending_asset_scope"
        revised.extend(dict(source_node_id=key, node_id=target["node_id"], path=nodes[target["node_id"]]["path"],
                            state=state) for target in targets)
    return revised


def draft(record, profile, form, topic):
    return dict(
        definition=(f"在{topic['name_zh']}的科学问题范围内，记录或组织「{record['name_zh']}」。"
                    f"该候选所需的数据单位为{form['unit']}。"),
        observation_unit=record["observation_unit"] or f"{profile['primary_unit']}中的{form['unit']}",
        inclusion=f"{profile['required_context']}。{form['record_condition']}。",
        exclusion=record["exclusion_scope"] or f"排除{profile['out_of_scope']}，以及{form['exclusion']}。",
        ai_use=record["ai_tasks_candidate"] or f"{profile['ai_use']}。使用前核查来源、权限及表示偏差。",
    )


def build():
    original_path = SOURCE / "data_demand_registry_v0.2.csv"
    baseline = csv_rows(original_path)
    original_ids = [r["demand_id"] for r in baseline]
    if original_ids != [f"DREQ-{number:04d}" for number in range(1, 699)]:
        raise ValueError("Phase 05 migration expects exact upstream DREQ IDs and order")

    profiles = by_key(tsv(OUT / "domain_profiles.tsv"), "prefix")
    forms = [(re.compile(f["pattern"]), f) for f in tsv(OUT / "observation_forms.tsv")]
    manual = by_key(tsv(OUT / "candidate_review.tsv"), "demand_id")
    triangulated = tsv(OUT / "semantic_decisions.tsv")
    nodes = by_key(read(TAXONOMY / "candidate_nodes.json")["nodes"], "node_id")
    old_paths = by_key(read(TAXONOMY / "node_history.json")["historical_paths"], "old_node_id")
    upstream_refs = by_key(csv_rows(SOURCE / "evidence_anchors_v0.2.csv"), "source_id")
    m1_refs = by_key(read(ROOT / "07_evidence/m1/source_observations.json")["sources"], "id")
    if set(manual) - set(original_ids):
        raise ValueError("Unknown DREQ in targeted editorial review")
    semantic = {key: [] for key in original_ids}
    for review in triangulated:
        for field in ("source_id", "target_id"):
            if review[field] and review[field] not in semantic:
                raise ValueError(f"Unknown candidate in semantic review: {review[field]}")
        semantic[review["source_id"]].append(review)
        if review["target_id"]:
            semantic[review["target_id"]].append(review)

    output = []
    for index, record in enumerate(baseline, 1):
        key = record["demand_id"]
        a_id = record["a_topic_id"]
        e_ids = unique_ids(record["e_candidate_topic_ids"])
        group = a_id[:6] if a_id[:6] in profiles else a_id[:3]
        profile = profiles[group]
        form = next(rule for pattern, rule in forms if pattern.search(record["name_zh"]))
        topic = nodes.get(a_id) or {"name_zh": record["scientific_topic"]}
        fields = draft(record, profile, form, topic)
        provenance = {k: "m1_profile_draft" for k in fields}
        existing = {k: k for k in ("definition", "observation_unit", "exclusion_scope", "ai_tasks_candidate")}
        existing["exclusion_scope"] = "exclusion"
        existing["ai_tasks_candidate"] = "ai_use"
        for old_field, new_field in existing.items():
            if record[old_field]:
                fields[new_field] = record[old_field]
                provenance[new_field] = "phase05_v0.2_draft"
        specific = manual.get(key)
        if specific:
            fields = {field: specific[field] for field in fields}
            provenance = {k: "m1_targeted_editorial_proposal" for k in fields}
        references = []
        for ref in unique_ids(record["topic_reference_ids"], record["definition_reference_ids"],
                              profile["reference_ids"], specific["reference_ids"] if specific else ""):
            if ref in upstream_refs:
                source = upstream_refs[ref]
                receipt = "upstream_source_observation"
                scope = source["verified_scope"]
            else:
                source = m1_refs[ref]
                receipt = source["status"]
                scope = source["scope"]
            references.append(dict(id=ref, receipt=receipt, supported_scope=scope, url=source["url"],
                                   inherited_definition_ref=ref in unique_ids(record["definition_reference_ids"]),
                                   m1_row_reference=bool(specific and ref in unique_ids(specific["reference_ids"])),
                                   semantic_role="bounded_support_pending_row_acceptance"))
        paths = proposed_paths([a_id, *e_ids], old_paths, nodes, record)
        if not all(fields.values()):
            raise ValueError(f"Empty research field: {key}")
        output.append(dict(
            demand_id=key, upstream_record=index, name_zh=record["name_zh"], name_en=record["name_en"] or None,
            state="candidate", domain_profile=group, observation_form=form["form"],
            source_a_node=a_id, source_a_path=record["a_topic_path"], source_e_nodes=e_ids,
            candidate_paths=paths, research_version=VERSION, draft_fields=fields, field_provenance=provenance,
            upstream_decision=record["design_decision"], upstream_decision_note=record["decision_note"],
            source_status=record["status"], evidence=references,
            semantics=semantic[key], engineering_review="record_link_and_required_fields_checked",
            scientific_review="targeted_review_proposal_pending_specialist" if specific
            else "profile_draft_pending_row_review",
            targeted_review_basis=specific["editorial_basis"] if specific else None
        ))
    with (OUT / "demand_registry_m1.jsonl").open("w") as stream:
        for row in output:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    by_domain = {}
    for domain in sorted({row["source_a_node"][:3] for row in output}):
        relevant = [row for row in output if row["source_a_node"].startswith(domain)]
        by_domain[domain] = dict(candidates=len(relevant), targeted_review=sum(r["demand_id"] in manual for r in relevant),
                                 remaining_specialist_acceptance=len(relevant))
    summary = dict(
        source=original_path.relative_to(ROOT).as_posix(), source_sha256=hashlib.sha256(original_path.read_bytes()).hexdigest(),
        original_ids_preserved=len(output), promoted_to_formal=0, research_status="drafts_pending_science_review",
        upstream_complete_definition_observation_exclusion=sum(bool(r["definition"] and r["observation_unit"] and
                                                                   r["exclusion_scope"]) for r in baseline),
        targeted_editorial_rows=len(manual), profiles=len(profiles), observation_forms=len(forms),
        sources_with_verified_m1_locators=sum(s["status"] == "locator_verified" for s in m1_refs.values()),
        field_provenance={field: dict(Counter(r["field_provenance"][field] for r in output))
                          for field in output[0]["draft_fields"]},
        scope_states=dict(Counter(v["state"] for r in output for v in r["candidate_paths"])),
        unlocated_candidate_paths=[dict(demand_id=r["demand_id"], node_ids=[
            v["source_node_id"] for v in r["candidate_paths"] if v["state"] == "source_path_unresolved"])
            for r in output if any(v["state"] == "source_path_unresolved" for v in r["candidate_paths"])],
        editorial_relations=dict(Counter(item["disposition"] for item in triangulated)),
        normalized_zh_name_duplicates=sorted(k for k, v in Counter(
            re.sub(r"[\W_]+", "", r["name_zh"].casefold()) for r in baseline).items() if v > 1),
        domains=by_domain,
    )
    write(OUT / "validation.json", summary)
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
