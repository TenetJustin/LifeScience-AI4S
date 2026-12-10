"""Build and verify the evidence-linked Phase 05 specialist overlay."""

import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "01_research/phase_05/specialist"
EVIDENCE = ROOT / "07_evidence/phase_05_specialist"
SOURCE = ROOT / "01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02"
M1 = ROOT / "01_research/phase_05/m1/demand_registry_m1.jsonl"
BASE = "f0cefa60a968b017950a774f941921c3d1b95649"
VERSION = "phase05-specialist.1"
KIND = {
    "D": "independent_data_type_candidate",
    "L": "linked_composite_if_independently_delivered",
    "S": "split_by_observation_unit_or_evidence",
    "C": "shared_content_keep_distinct_assets",
    "M": "metadata_or_reference_entity",
    "R": "semantic_or_evidence_relation",
    "H": "hold_type_boundary",
}
RESEARCH_FIELDS = ("definition", "unit", "context", "include", "exclude")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_table(path, delimiter):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def by_key(rows, field):
    result = {r[field]: r for r in rows}
    require(len(result) == len(rows), f"Duplicate {field}")
    return result


def ids(value):
    return [f"DREQ-{part}" for part in value.split(",")]


def source_catalog():
    current = by_key(read_json(EVIDENCE / "receipts.json")["sources"], "id")
    locators = by_key(read_table(EVIDENCE / "locators.tsv", "\t"), "id")
    require(current.keys() == locators.keys(), "Receipt coverage differs from locator inputs")
    result = {}
    for key, record in current.items():
        require(all(record[field] == locators[key][field] for field in locators[key]),
                f"Receipt locator differs from request: {key}")
        if record["status"] == "located":
            require(record["locator"].casefold() in record["nearby_text"].casefold()
                    and bool(re.fullmatch(r"[a-f0-9]{64}", record["sha256"]))
                    and 200 <= record["status_code"] <= 299, f"Invalid successful receipt: {key}")
        result[key] = {
            "state": record["status"],
            "locator": record["locator"],
            "scope": record["claim"] if record["status"] == "located" else None,
            "url": record["url"],
        }
    for record in read_table(SOURCE / "evidence_anchors_v0.2.csv", ","):
        result[f"V02-{record['source_id']}"] = {
            "state": "inherited_v02_scope", "scope": record["verified_scope"], "url": record["url"]
        }
    registry = ROOT / "07_evidence"
    for original in (registry / "evidence_registry.json", registry / "phase_03/registry.json"):
        for record in read_json(original)["evidence"]:
            if record["id"] in {"EDAM-OLS", "P03-SRC-25", "P03-SRC-26"}:
                result[record["id"]] = {
                    "state": "inherited_repository_evidence", "scope": record["role"],
                    "url": record["source_url"], "original_registry": original.relative_to(ROOT).as_posix()
                }
    return result


def references(values, catalog):
    refs = list(dict.fromkeys(values))
    for key in refs:
        require(key in catalog, f"Unknown evidence ID: {key}")
    return [dict(id=key, **catalog[key]) for key in refs]


def read_curated(catalog, baseline):
    notes = {}
    for file in sorted(STUDY.glob("*.psv")):
        if file.name == "semantic_adjudications.psv":
            continue
        for line, record in enumerate(read_table(file, "|"), start=2):
            key = ids(record["id"])[0]
            require(key not in notes and key in baseline, f"Invalid DREQ entry: {key}")
            require(None not in record and record["kind"] in KIND and
                    all(record[field].strip() for field in RESEARCH_FIELDS), f"Incomplete study row {key}")
            references(record["evidence"].split(","), catalog)
            notes[key] = {**record, "file": file.name, "line": line}
    require(notes.keys() == baseline.keys(), f"Missing original IDs: {baseline.keys() - notes.keys()}")
    return notes


def read_interpretations(catalog, baseline):
    by_demand = defaultdict(list)
    for line, row in enumerate(read_table(EVIDENCE / "interpreted_fields.psv", "|"), start=2):
        [source] = references([row["source"]], catalog)
        require(source["state"] == "located", f"Focused interpretation lacks current source: {row['source']}")
        for key in ids(row["ids"]):
            require(key in baseline, f"Invalid focused evidence demand {key}")
            by_demand[key].append({k: row[k] for k in ("source", "level", "supported", "boundary")} | {"evidence_line": line})
    return by_demand


def read_decisions(catalog, baseline):
    by_demand = defaultdict(list)
    seen = set()
    for choice in read_table(STUDY / "semantic_adjudications.psv", "|"):
        start, end = ids(choice["source"] + "," + choice["target"])
        pair = (start, end)
        require(start in baseline and end in baseline and start != end and pair not in seen,
                f"Invalid semantic proposal {pair}")
        seen.add(pair)
        ref = references(choice["evidence"].split(","), catalog)
        require(any(r["scope"] for r in ref), f"No scoped evidence for decision {pair}")
        for key in pair:
            by_demand[key].append(dict(source=start, target=end, proposal=choice["decision"],
                                       reason=choice["reason"], evidence=[r["id"] for r in ref]))
    return by_demand, len(seen)


def build():
    upstream = SOURCE / "data_demand_registry_v0.2.csv"
    original = by_key(read_table(upstream, ","), "demand_id")
    baseline = by_key([json.loads(line) for line in M1.read_text().splitlines()], "demand_id")
    require(list(original) == list(baseline) == [f"DREQ-{n:04d}" for n in range(1, 699)],
            "Original demand IDs or order changed")
    tracked = ["01_research/phase_05/m1", "02_taxonomy/m1", "01_research/phase_07a", "04_standards/m1"]
    diff = subprocess.check_output(["git", "-C", ROOT, "diff", "--name-only", BASE, "--", *tracked], text=True)
    require(not diff.strip(), f"Reviewed M1 research inputs changed: {diff}")
    catalog = source_catalog()
    notes = read_curated(catalog, baseline)
    interpretations = read_interpretations(catalog, baseline)
    decisions, comparison_count = read_decisions(catalog, baseline)
    domains = defaultdict(Counter)
    source_use = Counter()
    tracker = read_json(ROOT / "TASK_TRACKER.json")
    require(tracker["gates"]["G2"] == "open" and tracker["active_research_tracks"] == ["A", "E"],
            "Specialist research expects the open G2 gate and both tracks")
    output = []
    for key, previous in baseline.items():
        record = notes[key]
        require(previous["name_zh"] == original[key]["name_zh"], f"Original label changed: {key}")
        require(previous["state"] == "candidate", f"Unexpected M1 promotion: {key}")
        interpretation = interpretations[key]
        evidence = references(record["evidence"].split(",") + [i["source"] for i in interpretation], catalog)
        located = sum(r["state"] == "located" for r in evidence)
        inherited = sum(r["state"].startswith("inherited_") for r in evidence)
        if interpretation:
            status = "focused_source_interpretation"
        elif located:
            status = "source_locator_with_bounded_scope"
        elif inherited:
            status = "inherited_evidence_only"
        else:
            status = "source_scope_unresolved"
        domain = previous["source_a_node"][:3]
        if record["kind"] == "C":
            require(any(d["source"] == key and d["proposal"] == "共享科学内容" for d in decisions[key]),
                    f"Shared content missing a referenced target: {key}")
        domains[domain].update(["study_rows", status, KIND[record["kind"]]])
        if previous["field_provenance"]["definition"] == "m1_profile_draft":
            domains[domain].update(["prior_rule_definitions_reviewed"])
        source_use.update(r["state"] for r in evidence)
        output.append({
            "demand_id": key, "label": previous["name_zh"], "domain": domain, "study_version": VERSION,
            "prior_definition_provenance": previous["field_provenance"]["definition"],
            "research_state": "item_level_curatorial_research",
            "definition": record["definition"], "observation_unit": record["unit"],
            "required_scientific_context": record["context"],
            "inclusion_scope": record["include"], "exclusion_scope": record["exclude"],
            "type_disposition": KIND[record["kind"]], "semantic_proposals": decisions[key],
            "research_source": dict(file=record["file"], line=record["line"]),
            "evidence_state": status, "evidence": evidence, "focused_source_interpretations": interpretation,
            "independent_scientific_acceptance": "pending", "admission": "candidate_only",
        })
    rules = sum(v["prior_rule_definitions_reviewed"] for v in domains.values())
    require(rules == 490, f"Expected the 490 previously rule-generated definitions, found {rules}")
    require(len({r["definition"] for r in output}) == len(output), "Repeated definition across DREQ IDs")
    with (STUDY / "registry.jsonl").open("w", encoding="utf-8") as stream:
        for row in output:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    report = {
        "base_commit": BASE, "study_version": VERSION,
        "upstream_sha256": hashlib.sha256(upstream.read_bytes()).hexdigest(),
        "m1_registry_sha256": hashlib.sha256(M1.read_bytes()).hexdigest(),
        "original_demand_ids_preserved": len(output), "item_level_study_rows": len(output),
        "prior_rule_definitions_reviewed": rules, "semantic_pair_proposals": comparison_count,
        "formal_admissions": 0, "independent_science_state": "pending", "g2": "open",
        "by_type_proposal": dict(Counter(row["type_disposition"] for row in output)),
        "by_evidence_state": dict(Counter(row["evidence_state"] for row in output)),
        "references_by_receipt_state": dict(source_use),
        "without_fresh_source_locator": [
            row["demand_id"] for row in output if row["evidence_state"] in
            {"inherited_evidence_only", "source_scope_unresolved"}
        ],
        "needs_item_level_source_semantics_after_locator": sum(not row["focused_source_interpretations"] for row in output),
        "by_domain": {code: counts for code, counts in sorted(domains.items())},
    }
    task = tracker["phase05_specialist"]
    require(task["item_level_research"] == report["item_level_study_rows"]
            and task["focused_source_interpretation"] == report["by_evidence_state"]["focused_source_interpretation"]
            and task["bounded_source_locator"] == report["by_evidence_state"]["source_locator_with_bounded_scope"]
            and task["formal_admissions"] == 0 and task["g2"] == "open", "Phase 05 task tracker mismatch")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
