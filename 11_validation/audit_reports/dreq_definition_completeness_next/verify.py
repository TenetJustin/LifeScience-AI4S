#!/usr/bin/env python3
"""Check DREQ structure and source pointers without emitting full corpus content."""

import argparse
from collections import Counter
import csv
from functools import cache
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PHASE = "01_research/phase_05"
LOCATED = "source_locator_with_bounded_scope"
FOCUSED = "focused_source_interpretation"
SUPPLEMENTED = "focused_scope_candidate"
PENDING = "limited_evidence_pending"
SHA256 = re.compile(r"[0-9a-f]{64}")


def nonempty(text):
    return isinstance(text, str) and bool(text.strip())


def typed_text(text):
    return " ".join(unicodedata.normalize("NFKC", text).split()).casefold()


class BodyText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip.append(tag)

    def handle_endtag(self, tag):
        if self.skip and self.skip[-1] == tag:
            self.skip.pop()

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def replay_saved_document(path, receipt, original_anchors):
    binary = path.read_bytes()
    if len(binary) != receipt["bytes"] or hashlib.sha256(binary).hexdigest() != receipt["sha256"]:
        raise ValueError("Sample response does not equal the independently saved document")

    @cache
    def normalized_text(transform):
        if transform == "HTML visible text":
            parser = BodyText()
            parser.feed(binary.decode("utf-8", errors="replace"))
            return typed_text(" ".join(parser.parts))
        if transform == "PDF text":
            result = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True)
            return typed_text(result.stdout)
        match = re.fullmatch(r"OCR of PDF page ([29])", transform)
        if not match:
            raise ValueError("Unexpected sample document text transform")
        page = match[1]
        with TemporaryDirectory(prefix="dreq-document-ocr-") as directory:
            image = Path(directory) / "sample-page"
            subprocess.run(["pdftoppm", "-f", page, "-l", page, "-singlefile", "-r", "230", "-gray", str(path), str(image)],
                           capture_output=True, check=True)
            result = subprocess.run(["tesseract", str(image.with_suffix(".pgm")), "stdout"], capture_output=True, text=True, check=True)
        return typed_text(result.stdout)

    for anchor in receipt["anchors"]:
        phrase = typed_text(original_anchors[anchor["anchor_id"]]["nearby_text"])
        if phrase not in normalized_text(anchor["text_check"]):
            raise ValueError("The fixed primary document did not reproduce a selected sample anchor")


def field_audit(rows, access, placeholders):
    values = [access(row) for row in rows]
    tokens = [typed_text(text) for text in values if nonempty(text)]
    digests = Counter(hashlib.sha256(value.encode()).digest() for value in tokens)
    collisions = [count for count in digests.values() if count > 1]
    return {"present": len(tokens), "missing": len(values) - len(tokens),
            "whole_field_literal_placeholders": sum(value in placeholders for value in tokens),
            "exact_repeated_text_groups": len(collisions), "rows_in_exact_repeated_text_groups": sum(collisions)}


def has_successful_receipt(entry):
    status = entry.get("status_code")
    digest = entry.get("sha256")
    return type(status) is int and 200 <= status <= 299 and isinstance(digest, str) and bool(SHA256.fullmatch(digest))


def audit_batches(numbers, table, read_json, eligible):
    focused = set()
    pending = set()
    ever_pending = set()
    reviewed = Counter()
    row_counts = Counter()
    per_batch = {}
    near_neighbor_rows = Counter()
    evidence_linked_rows = 0
    eligible_rows = 0
    invalid_duplicate_rows = 0
    invalid_state_rows = 0
    formal_admissions = 0
    for number in numbers:
        base = f"{PHASE}/specialist_batch{number}"
        rows = table(f"{base}/adjudications.psv", "|")
        receipt = read_json(f"{base}/evidence_receipts.json")
        latest = read_json(f"{base}/verification.json")
        formal_admissions += latest["formal_admissions"]
        sources = {row["source_id"]: row for row in receipt["sources"]}
        anchors = {row["id"]: row for row in receipt["anchors"]}
        documented_anchors = {
            key for key, entry in anchors.items()
            if nonempty(entry.get("locator")) and has_successful_receipt(sources.get(entry["source_id"], {}))
        }
        seen = set()
        states = Counter()
        for row in rows:
            key, state = row["demand_id"], row["evidence_state"]
            if key in seen or key in focused:
                invalid_duplicate_rows += 1
            if state not in {SUPPLEMENTED, PENDING}:
                invalid_state_rows += 1
            if key in eligible:
                eligible_rows += 1
            seen.add(key)
            reviewed[key] += 1
            states[state] += 1
            row_counts[state] += 1
            anchor_ids = row["source_anchor_ids"].split(",")
            if len(anchor_ids) == len(set(anchor_ids)) and set(anchor_ids) <= documented_anchors:
                evidence_linked_rows += 1
            if nonempty(row.get("near_neighbor_boundary")):
                near_neighbor_rows[state] += 1
            if state == SUPPLEMENTED:
                focused.add(key)
                pending.discard(key)
            elif state == PENDING:
                pending.add(key)
                ever_pending.add(key)
        per_batch[f"specialist_batch{number}"] = dict(sorted(states.items()))
    remaining = eligible - focused
    seen_rows = sum(row_counts.values())
    return {"adjudication_rows": seen_rows, "unique_reviewed_ids": len(reviewed),
            "ids_with_multiple_historical_rows": sum(count > 1 for count in reviewed.values()),
            "focused_scope_candidate_rows": row_counts[SUPPLEMENTED], "historical_pending_rows": row_counts[PENDING],
            "unique_scopes_supplemented": len(focused), "still_requiring_supplement": len(remaining),
            "unique_ids_ever_explicitly_pending": len(ever_pending), "latest_explicitly_reviewed_and_pending": len(pending),
            "pending_to_focused_ids": len(ever_pending & focused),
            "scope_pending_without_a_current_explicit_pending_batch_record": len(remaining - pending),
            "eligible_input_rows": eligible_rows, "receipt_anchor_linked_rows": evidence_linked_rows,
            "invalid_duplicate_rows": invalid_duplicate_rows, "invalid_state_rows": invalid_state_rows,
            "entries_with_named_near_neighbor_boundary_by_state": dict(sorted(near_neighbor_rows.items())),
            "per_batch": per_batch, "formal_admissions_recorded_by_batch": formal_admissions}, pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path, help="Optional local directory containing the three SOURCE-ID.bytes documents")
    args = parser.parse_args()
    plan = json.loads((HERE / "audit_plan.json").read_text(encoding="utf-8"))
    sample_receipts = json.loads((HERE / "sample_source_receipts.json").read_text(encoding="utf-8"))["samples"]
    baseline = plan["baseline"]
    source = plan["source_layers"]
    expected = plan["expected_candidate_rows"]
    placeholders = set(plan["literal_placeholder_values"])
    source_hashes = {}

    @cache
    def at_baseline(path):
        body = subprocess.run(["git", "show", f"{baseline}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
        source_hashes[path] = hashlib.sha256(body).hexdigest()
        return body.decode("utf-8-sig")

    @cache
    def table(path, delimiter):
        return list(csv.DictReader(io.StringIO(at_baseline(path)), delimiter=delimiter))

    @cache
    def read_json(path):
        return json.loads(at_baseline(path))

    original = table(source["original"], ",")
    m1 = [json.loads(text) for text in at_baseline(source["migration"]).splitlines()]
    edited = [json.loads(text) for text in at_baseline(source["item_level_study"]).splitlines()]
    raw_ids, m1_ids, edited_ids = ([row["demand_id"] for row in rows] for rows in (original, m1, edited))
    coherent_ids = raw_ids == m1_ids == edited_ids == [f"DREQ-{index:04d}" for index in range(1, expected + 1)]
    original_fields = ("definition", "observation_unit", "exclusion_scope", "scientific_context", "definition_reference_ids")
    original_audit = {key: field_audit(original, lambda row: row.get(key), placeholders) for key in original_fields}
    migration_audit = {key: field_audit(m1, lambda row: row["draft_fields"].get(key), placeholders) for key in plan["required_migration_fields"]}
    item_audit = {key: field_audit(edited, lambda row: row.get(key), placeholders) for key in plan["required_item_level_fields"]}
    migration_origins = Counter(row["field_provenance"]["definition"] for row in m1)
    m1_tally = Counter(row["scientific_review"] for row in m1)
    definition_origin_matches = sum(left["field_provenance"]["definition"] == right["prior_definition_provenance"] for left, right in zip(m1, edited))

    research_sources = set()
    valid_source_line = 0
    identical_to_source_fields = 0
    for row in edited:
        locator = row["research_source"]
        filename, line = locator.get("file"), locator.get("line")
        if not isinstance(filename, str) or not re.fullmatch(r"[a-z][a-z_]+\.psv", filename) or type(line) is not int:
            continue
        entries = table(f"{PHASE}/specialist/{filename}", "|")
        research_sources.add(filename)
        if 2 <= line <= len(entries) + 1 and f"DREQ-{entries[line - 2]['id']}" == row["demand_id"]:
            valid_source_line += 1
            pairs = (("definition", "definition"), ("observation_unit", "unit"), ("required_scientific_context", "context"),
                     ("inclusion_scope", "include"), ("exclusion_scope", "exclude"))
            identical_to_source_fields += all(row[dest] == entries[line - 2][origin] for dest, origin in pairs)

    registered_base = read_json("07_evidence/phase_05_specialist/receipts.json")["sources"]
    registered = {item["id"]: item for item in registered_base}
    upstream_sources = table("01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02/evidence_anchors_v0.2.csv", ",")
    all_evidence = set(registered) | {f"V02-{item['source_id']}" for item in upstream_sources}
    for location in ("07_evidence/evidence_registry.json", "07_evidence/phase_03/registry.json"):
        all_evidence.update(item["id"] for item in read_json(location)["evidence"])
    evidence_links = [ref for row in edited for ref in row["evidence"]]
    unregistered_links = sum(ref["id"] not in all_evidence for ref in evidence_links)

    def has_located_reference(row):
        return any(ref["state"] == "located" and ref["id"] in registered and nonempty(ref.get("locator"))
                   and registered[ref["id"]].get("status") == "located" and has_successful_receipt(registered[ref["id"]])
                   and registered[ref["id"]].get("locator") == ref["locator"] for ref in row["evidence"])
    rows_with_located_reference = sum(has_located_reference(row) for row in edited)
    base_scope = Counter(row["evidence_state"] for row in edited)
    eligible = {row["demand_id"] for row in edited if row["evidence_state"] == LOCATED}
    batch, pending = audit_batches(range(2, plan["through_batch"] + 1), table, read_json, eligible)
    scope_checkpoint = read_json(source["scope_checkpoint"])
    scope_comparison = {
        "baseline_eligible": len(eligible) == scope_checkpoint["baseline_scopes_requiring_supplement"],
        "baseline_focused": base_scope[FOCUSED] == scope_checkpoint["baseline_focused_scopes"],
        "supplemented": batch["unique_scopes_supplemented"] == scope_checkpoint["supplemental_scopes_verified_by_adjudications"],
        "remaining": batch["still_requiring_supplement"] == scope_checkpoint["scopes_requiring_supplement"],
        "pending_identities": pending == set(scope_checkpoint["reviewed_but_pending_demands"]),
        "batch_status_counts": batch["per_batch"] == scope_checkpoint["adjudication_scope_counts"],
    }
    legacy_script = "09_scripts/phase05/verify_scope_batches.py"
    upstream_replay = subprocess.run([sys.executable, "-B", legacy_script, "--through", str(plan["through_batch"])],
                                     cwd=ROOT, capture_output=True, check=True)
    scope_comparison["existing_verifier_replayed"] = json.loads(upstream_replay.stdout) == scope_checkpoint

    m1_relation_rows = table(f"{PHASE}/m1/semantic_decisions.tsv", "\t")
    curated_pairs = table(f"{PHASE}/specialist/semantic_adjudications.psv", "|")
    valid_ids = set(edited_ids)
    links = [claim for row in edited for claim in row["semantic_proposals"]]
    proposed_pair_set = {(claim["source"], claim["target"]) for claim in links}
    pair_tables_bound = all(left in valid_ids and right in valid_ids and left != right for left, right in proposed_pair_set)
    pair_checks = {"migration_research_proposals": len(m1_relation_rows), "specialist_directional_proposals": len(curated_pairs),
                   "specialist_distinct_directed_pairs": len(proposed_pair_set), "specialist_link_attachments": len(links),
                   "specialist_candidate_ids_with_a_proposal": sum(bool(row["semantic_proposals"]) for row in edited),
                   "all_specialist_pair_ids_resolve": pair_tables_bound, "relation_acceptance": "candidate_proposals_only"}

    samples = []
    for expected_sample in plan["safe_manual_samples"]:
        key, before, after = (expected_sample[k] for k in ("demand_id", "prior_batch", "latest_batch"))

        def row_for(number):
            selected = [row for row in table(f"{PHASE}/specialist_batch{number}/adjudications.psv", "|") if row["demand_id"] == key]
            if len(selected) != 1:
                raise ValueError("Safe manual sample lacks a unique recorded row")
            return selected[0]

        prior, latest = row_for(before), row_for(after)
        receipt = sample_receipts[expected_sample["source_id"]]
        archived = read_json(receipt["prior_receipt_path"])
        [stored] = [item for item in archived["sources"] if item["source_id"] == expected_sample["source_id"]]
        archive_anchors = {item["id"]: item for item in archived["anchors"] if item["source_id"] == expected_sample["source_id"]}
        keys = {item["anchor_id"] for item in receipt["anchors"] if item["matched"] is True}
        fields_complete = all(nonempty(latest.get(name)) for name in (
            "observation_unit", "required_scientific_context", "inclusion_scope", "exclusion_scope", "source_anchor_ids"))
        hashes_match = receipt["sha256"] == receipt["prior_sha256"] == stored["sha256"] and receipt["matched_prior_bytes"] is True
        valid_sample = (latest["evidence_state"] == expected_sample["expected_scope_state"] and fields_complete and hashes_match
                        and keys == set(expected_sample["source_anchors"]) and keys <= set(latest["source_anchor_ids"].split(","))
                        and all(anchor["anchor_id"] in archive_anchors and anchor["locator"] == archive_anchors[anchor["anchor_id"]]["locator"]
                                for anchor in receipt["anchors"])
                        and receipt["status"] == 200)
        if args.source_cache:
            replay_saved_document(args.source_cache / f"{expected_sample['source_id']}.bytes", receipt, archive_anchors)
        samples.append({"demand_id": key, "prior_batch": before, "latest_batch": after, "prior_scope": prior["evidence_state"],
                        "latest_scope": latest["evidence_state"], "scientific_scope_supported": expected_sample["specific_scope_supported"],
                        "source_id": expected_sample["source_id"], "fresh_document_sha256": receipt["sha256"],
                        "exact_prior_document_bytes": hashes_match, "selected_locators_checked": len(keys),
                        "formal_admission": False, "passed": valid_sample})

    tracker = read_json("TASK_TRACKER.json")
    baseline_science = Counter(row["independent_scientific_acceptance"] for row in edited)
    baseline_admission = Counter(row["admission"] for row in edited)
    checks = {
        "one_unchanged_ordered_dreq_id_per_layer": coherent_ids and len(set(raw_ids)) == expected,
        "migration_archive_row_ordinals_match": [row["upstream_record"] for row in m1] == list(range(1, expected + 1)),
        "all_required_migration_fields_present": all(item["present"] == expected for item in migration_audit.values()),
        "all_required_specialist_fields_present": all(item["present"] == expected for item in item_audit.values()),
        "retained_definition_origin_matches": definition_origin_matches == expected,
        "all_study_rows_point_to_exact_source_fields": valid_source_line == identical_to_source_fields == expected,
        "all_evidence_ids_link_and_located_pointer_exists": unregistered_links == 0 and rows_with_located_reference == expected,
        "batch_eligibility_uniqueness_and_anchor_linkage": (batch["adjudication_rows"] == batch["eligible_input_rows"]
            == batch["receipt_anchor_linked_rows"] and batch["invalid_duplicate_rows"] == batch["invalid_state_rows"] == 0),
        "batch_counts_match_archived_and_live_scope_replay": all(scope_comparison.values()),
        "specialist_pair_proposals_reconcile": pair_tables_bound and len(proposed_pair_set) == len(curated_pairs),
        "all_safe_samples_revalidated": all(row["passed"] for row in samples),
        "formal_admission_held_separately": (batch["formal_admissions_recorded_by_batch"] == 0 and baseline_admission == {"candidate_only": expected}
            and baseline_science == {"pending": expected} and tracker["gates"]["G2"] == "open"),
    }
    result = {"baseline": baseline, "scope": plan["scope"], "checks": checks, "passed": sum(checks.values()), "total": len(checks),
              "definitions_by_layer": {"upstream_original_fields": original_audit, "m1": migration_audit, "specialist": item_audit,
                  "original_complete_definition_unit_exclusion_rows": sum(all(nonempty(row.get(key)) for key in ("definition", "observation_unit", "exclusion_scope")) for row in original),
                  "upstream_has_dedicated_inclusion_column": "inclusion_scope" in original[0],
                  "m1_definition_provenance": dict(sorted(migration_origins.items())), "m1_scientific_review": dict(sorted(m1_tally.items()))},
              "specialist_structure": {"rows": len(edited), "study_files_pointed_to": len(research_sources), "by_evidence_state": dict(sorted(base_scope.items())),
                  "rows_with_valid_study_row_pointer": valid_source_line, "rows_with_field_values_identical_to_study_row": identical_to_source_fields,
                  "evidence_links_by_state": dict(sorted(Counter(ref["state"] for ref in evidence_links).items())),
                  "rows_with_at_least_one_saved_located_document": rows_with_located_reference},
              "scope_batch_replay": batch, "scope_checkpoint_checks": scope_comparison, "near_neighbor_proposals": pair_checks,
              "samples": samples, "fresh_document_requests": len(sample_receipts), "fresh_document_locator_checks": sum(row["selected_locators_checked"] for row in samples),
              "copied_full_registry_field_values": 0, "actual_data_payloads_read": 0,
              "formal_disposition": plan["formal_disposition"], "frozen_inputs_checked": len(source_hashes),
              "source_layer_sha256": {key: source_hashes[path] for key, path in source.items()}}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
