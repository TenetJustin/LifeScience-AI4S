"""Replay the repository witnesses for the two Phase 15 process reports."""

import csv
import gzip
import hashlib
import io
import json
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
EVENTS = json.loads((DIRECTORY / "events.json").read_text(encoding="utf-8"))
BASELINE = EVENTS["baseline"]


def require(condition, description):
    if not condition:
        raise ValueError(description)


@cache
def blob(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def source(path):
    return blob(path).decode("utf-8-sig")


def data(path):
    return json.loads(source(path))


def json_lines(path):
    return [json.loads(line) for line in source(path).splitlines()]


def check_events():
    ids = set()
    links = set()
    counts = Counter()
    for event in EVENTS["events"]:
        require(event["id"] not in ids, event["id"])
        ids.add(event["id"])
        counts[event["task"]] += 1
        require(all(event[key].strip() for key in (
            "before", "after", "responsibility", "boundary",
        )), event["id"])
        for path, anchor in event["sources"]:
            require(anchor in source(path), f"{event['id']}: {path} {anchor}")
            links.add((path, anchor))
    require(set(counts) == set(EVENTS["tasks"]), "event coverage")
    return {"events_by_task": counts, "source_anchors": len(links),
            "distinct_anchored_files": len({path for path, _ in links})}


def check_design():
    candidates = data("02_taxonomy/phase_02/candidates.json")
    require(candidates["status"] == "candidate_only" and set(candidates["schemes"]) == set("ABCDE"),
            "Phase 02 schemes")
    category_counts = {key: len(scheme["categories"])
                       for key, scheme in candidates["schemes"].items()}
    require(sum(category_counts.values()) == 43, "Phase 02 category total")
    trials = data("11_validation/audit_reports/phase_02_integrity.json")
    require(trials["baseline_trial_rows"] == 120 and trials["supplement_trial_rows"] == 30,
            "trial dimensions")
    assignments = data("02_taxonomy/phase_02/assignments.json")["assignments"]
    outcomes = {scheme: Counter(row["situation"] for row in assignments
                                if row["scheme"] == scheme and row["cohort"] == "baseline")
                for scheme in candidates["schemes"]}
    require(all(sum(types.values()) == 24 for types in outcomes.values()), "per-scheme trial scope")

    base = "02_taxonomy/m1/candidate_nodes.json"
    review = "02_taxonomy/science_review/"
    tree = {node["node_id"]: node for node in data(base)["nodes"]}
    overlay = data(review + "candidate_scope_batch8/overlay.json")
    require(hashlib.sha256(blob(base)).hexdigest() == overlay["candidate_tree_sha256"],
            "forest scope overlay base")
    require(not overlay["automatic_cross_track_conversion"] and not overlay["formal_codes_assigned"],
            "scope overlay approval boundaries")
    field_count = 0
    for node in overlay["nodes"]:
        for field, left in node["previous"].items():
            require(left == tree[node["node_id"]][field] and left != node["proposed"][field],
                    f"{node['node_id']}/{field}: distinct candidate from fixed source")
            field_count += 1
    require(len(overlay["nodes"]) == 6 and field_count == 12, "scope overlay size")

    r01 = data(review + "g2_batch20/proposed_edits.json")
    combined = data(review + "combined_scoped_preview/verification_with_r01.json")
    require(r01["status"] == "proposed_not_applied" and len(r01["changes"]) == 29,
            "R01 published proposal size")
    require(combined["status"] == "replayed_in_memory" and not combined["registry_changed"] and
            combined["replayed_fields"] == 116 and combined["changed_nodes"] == 54,
            "R01 joined preview scope")

    ecological_edit = data(review + "g2_batch22/proposed_edits.json")
    require(ecological_edit["status"] == "proposed_not_applied" and
            len(ecological_edit["changes"]) == 1, "bounded newer mapping revision")
    edit = ecological_edit["changes"][0]
    require(edit["row"] == 99 and edit["field"] == "scope_condition" and
            edit["before"] != edit["after"], "mapping condition before and after")
    examples = data(review + "g2_batch22/verification.json")
    require(examples["published_boundary_cases"] == 5 and
            examples["independent_release_scope_positive_cases"] == 1 and
            not examples["formal_acceptance"] and not examples["asset_payloads_fetched"],
            "mapping examples and evidence type")

    tracker = data("TASK_TRACKER.json")
    require(tracker["gates"]["G1"] == "passed_dual_track" and tracker["gates"]["G2"] == "open",
            "G1 decision and G2 separation")
    return {
        "scheme_category_counts": category_counts,
        "trial_rows_main_and_supplement": [trials["baseline_trial_rows"], trials["supplement_trial_rows"]],
        "main_trial_outcomes_by_scheme": outcomes,
        "reviewed_scope_overlay_old_values": field_count,
        "r01_prior_local_proposed_fields": len(r01["changes"]),
        "r01_prior_joined_preview_fields": combined["replayed_fields"],
        "r01_prior_joined_preview_nodes": combined["changed_nodes"],
        "row_99_candidate_conditions": len(ecological_edit["changes"]),
        "row_99_published_examples": examples["published_boundary_cases"],
        "row_99_bounded_positive_examples": examples["independent_release_scope_positive_cases"],
        "automated_cross_track_conversion_approved": False,
        "g1_at_baseline": tracker["gates"]["G1"],
        "g2_at_baseline": tracker["gates"]["G2"],
    }


def check_authority_and_ocr():
    standards = "01_research/classification_standards/"
    compressed = blob(standards + "normalized/nodes.jsonl.gz")
    rows = (json.loads(text) for text in gzip.decompress(compressed).splitlines())
    ford = [row for row in rows if row["system"] == "OECD-FORD"]
    code_set = {row["source_code"] for row in ford}
    require(len(ford) == len(code_set) == 48 and
            all(row["evidence_id"] == "FORD-2015" and row["locator"] for row in ford),
            "FORD extraction identity")
    ford_audit = data("11_validation/audit_reports/authority_acceptance_next/verification.json")
    require(len(code_set) == ford_audit["oecd_ford_printed_table_code_set_match"],
            "FORD publication table count and earlier original comparison")

    ocr_path = standards + "image_review/"
    ocr = json_lines(ocr_path + "candidates.jsonl")
    audit = data(ocr_path + "audit.json")
    sections = {row["unit"]: row["section"] for row in audit["units"]}
    counts = Counter(sections[row["unit"]] for row in ocr)
    confirmed = Counter(sections[row["unit"]] for row in ocr if row["code_passes"] == 2)
    require((counts["base_table"], confirmed["base_table"]) == (4072, 1843), "GB OCR pass figures")
    require((counts["application_table"], confirmed["application_table"]) == (1426, 1279),
            "NSFC OCR pass figures")
    path = "11_validation/audit_reports/authority_coverage_next/"
    review = data(path + "verification.json")
    corrected = {row["code"]: row for row in review["ocr_label_disagreements_corrected_by_visual_review"]}
    transcriptions = list(csv.DictReader(io.StringIO(source(path + "gb_branch_transcriptions.tsv")),
                                         delimiter="\t"))
    by_code = {row["code"]: row for row in transcriptions}
    candidate = next(row for row in ocr if row["code"] == "2201040")
    require(candidate["review_status"] == "needs_visual_review" and
            candidate["label"] == corrected["2201040"]["candidate_label"] and
            by_code["2201040"]["label"] == corrected["2201040"]["visual_label"] and
            candidate["label"] != by_code["2201040"]["label"],
            "OCR candidate versus corrected transcription")
    require(all(by_code[code]["label"] == row["visual_label"] for code, row in corrected.items()),
            "all recorded visual correction outputs")
    nodes = json_lines(path + "gb_branch_nodes.jsonl")
    edges = json_lines(path + "gb_branch_edges.jsonl")
    require({row["source_code"] for row in nodes} == set(by_code) and
            len(nodes) == len(by_code) == 69 and len(edges) == 67, "branch representation size")
    members = {row["id"] for row in nodes}
    require(len(members) == 69 and all(row["parent_id"] in members and
                                     row["child_id"] in members for row in edges), "branch endpoints")
    return {
        "ford_rows_present_with_original_evidence": len(ford),
        "ocr_candidate_and_double_pass_gb": [counts["base_table"], confirmed["base_table"]],
        "ocr_candidate_and_double_pass_nsfc": [counts["application_table"], confirmed["application_table"]],
        "gb_visual_transcriptions": len(by_code),
        "gb_branch_edges": len(edges),
        "gb_recorded_visual_label_corrections": len(corrected),
    }


def check_ids_and_metadata():
    upstream = ("01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02/"
                "data_demand_registry_v0.2.csv")
    rows = list(csv.DictReader(io.StringIO(source(upstream))))
    ids = [row["demand_id"] for row in rows]
    migrated = json_lines("01_research/phase_05/m1/demand_registry_m1.jsonl")
    specialist = json_lines("01_research/phase_05/specialist/registry.jsonl")
    require(len(ids) == len(set(ids)) == 698, "unique source DREQs")
    require(ids == [row["demand_id"] for row in migrated] and
            [row["upstream_record"] for row in migrated] == list(range(1, 699)),
            "stable DREQ and source position")
    require(len(specialist) == 698 and set(ids) == {row["demand_id"] for row in specialist},
            "ID identity in research layer")
    require(all(set(row["field_provenance"]) == {
        "definition", "observation_unit", "inclusion", "exclusion", "ai_use",
    } for row in migrated), "individual field provenance")
    require(all(row["admission"] == "candidate_only" for row in specialist), "specialist admissions")

    schema = data("01_research/phase_07a/m1/dataset.schema.json")["properties"]
    require(set(schema["classification"]["properties"]) == {"A", "E"} and
            all(schema[key]["type"] == "array" for key in (
                "classification_candidates", "classification_history", "classification_references",
            )), "metadata role separation")
    report = data("11_validation/audit_reports/machine_dictionary_release_next/verification.json")
    paths = {edition: info["paths"] for edition, info in report["dictionary_contracts"].items()}
    require(paths == {"0.1.0": 392, "0.2.0-m1": 419} and
            report["standards_mapping_rows_resolved"] == 87, "dictionary verification receipts")
    require(not data("04_standards/m1/formal_classification_registry.json")["publications"],
            "empty formal registry")
    return {"dreq_ids_compared": len(ids), "tracked_dreq_fields": 5,
            "recorded_metadata_field_paths": paths,
            "recorded_metadata_cross_reference_rows": report["standards_mapping_rows_resolved"],
            "formal_classification_publications": 0}


def main():
    result = {
        "baseline": BASELINE, "event_index": check_events(), "task_15_05": check_design(),
        "task_15_06": {"authorities": check_authority_and_ocr(), "records": check_ids_and_metadata()},
        "scope": "fixed evidence only; no live retrieval, OCR execution, data payload, or approval",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
