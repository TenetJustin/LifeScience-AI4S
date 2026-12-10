#!/usr/bin/env python3
"""Replay documentary case review checks with local files and synthetic examples."""

import argparse
import hashlib
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
SHA256 = re.compile(r"[0-9a-f]{64}")
ASSESSMENT_KINDS = {"independent_assessment_record", "independent_assessment_report"}
TECHNICAL_KINDS = {"technical_standard", "technical_guidance", "governing_instrument"}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.segments = []
        self.unrendered = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.unrendered.append(tag)

    def handle_endtag(self, tag):
        if self.unrendered and self.unrendered[-1] == tag:
            self.unrendered.pop()

    def handle_data(self, data):
        if not self.unrendered:
            self.segments.append(data)


def clean(text):
    return " ".join(text.split())


def check_actual_snapshots(directory, sources):
    checked = 0
    for source_id, source in sources.items():
        path = directory / source["snapshot_filename"]
        raw = path.read_bytes()
        if len(raw) != source["bytes"] or hashlib.sha256(raw).hexdigest() != source["sha256"]:
            raise ValueError(f"{source_id}: raw response does not match the fixed evidence")
        if source["evidence_format"] == "pdf_text":
            process = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True)
            content = process.stdout
        else:
            content = raw.decode("utf-8", errors="replace")
            if source["evidence_format"] == "html_visible":
                parser = VisibleText()
                parser.feed(content)
                content = " ".join(parser.segments)
        content = clean(content)
        for anchor_id, anchor in source["anchors"].items():
            if clean(anchor["excerpt"]) not in content:
                raise ValueError(f"{source_id}#{anchor_id}: evidence anchor not found")
            checked += 1
    return checked


def anchor_entry(ref, sources):
    source, separator, key = ref.partition("#")
    record = sources.get(source, {})
    return record if separator and key in record.get("anchors", {}) else None


def issues(bundle, evidence):
    found = set()
    sources = evidence["sources"]
    if (bundle.get("no_runtime_claim") is not True or bundle.get("no_repository_selection") is not True
            or bundle.get("gates") != {"G2": "open", "G3": "open"}):
        found.add("scope_promotion")
    regions = [row["region"] for row in bundle["cases"].values()]
    if len(regions) != 4 or regions.count("China") != 2 or regions.count("outside China") != 2:
        found.add("region_coverage")
    if set(evidence["other_attempts"]).intersection(sources):
        found.add("uncited_attempt_treated_as_verified")
    for source_id, item in {**sources, **evidence["other_attempts"]}.items():
        if any(urlsplit(item[key]).scheme != "https" or "x-amz-" in item[key].lower() for key in ("url", "effective_url")):
            found.add("unsafe_or_unstable_source_locator")
        if source_id in sources and (item["status"] != 200 or not SHA256.fullmatch(item["sha256"]) or not item["bytes"]
                                     or not item["retrieved_at"] or not item["anchors"]):
            found.add("incomplete_source_receipt")
    for case_id, case in bundle["cases"].items():
        if set(case["dimensions"]) != set(bundle["dimensions"]):
            found.add("dimension_coverage")
        for dim, row in case["dimensions"].items():
            if row.get("operation_tested") is not False:
                found.add("documentary_observation_used_as_runtime")
            state, refs = row["evidence_state"], row["evidence_refs"]
            if not row.get("unverified_zh"):
                found.add("missing_unverified_boundary")
            if state == "unverified":
                if refs or row.get("observation_zh"):
                    found.add("unsupported_observation")
                continue
            if state not in {"documented", "partially_documented"} or not refs or not row.get("observation_zh"):
                found.add("missing_documented_observation")
            for ref in refs:
                item = anchor_entry(ref, sources)
                if not item:
                    found.add("missing_anchor")
                elif item["case_id"] != case_id or (item["document_kind"] in ASSESSMENT_KINDS and dim != "operating_boundary"):
                    found.add("out_of_scope_case_evidence")
        for ref in case["independent_assessments"]:
            item = anchor_entry(ref, sources)
            if not item or item["case_id"] != case_id or item["document_kind"] not in ASSESSMENT_KINDS:
                found.add("independence_mislabelled")
    for design in bundle["architecture_inputs"].values():
        support = {case_id for case_id in design["cases"] if case_id in bundle["cases"]}
        if len(support) < 2 or len(support) != len(set(design["cases"])) or not design.get("open_zh"):
            found.add("insufficient_design_context")
        for ref in design["evidence_refs"]:
            item = anchor_entry(ref, sources)
            if not item:
                found.add("missing_anchor")
            elif item["document_kind"] not in TECHNICAL_KINDS and item["case_id"] not in support:
                found.add("out_of_scope_design_evidence")
    return sorted(found)


# These checks illustrate proposal boundaries using invented input states.
# A positive result is a design-test outcome, with no authorization or real registry lookup.
def candidate_inputs(fixture):
    edition = fixture.get("edition_id")
    edition_id_confirmed = bool(edition and fixture.get("identifier_subject") == edition)
    redistributable_candidate = (fixture.get("license_checked_for") == edition and edition_id_confirmed
                                 and fixture.get("permission") == "checked_allow_for_fixture_only")
    paths = fixture.get("paths", {})
    valid_views = all(track in {"A", "E"} and record.get("version") and record.get("asset") == fixture["asset"]
                      for track, record in paths.items())
    preservation_covered = fixture.get("query_component") in fixture.get("declared_replica_components", [])
    runtime_supported = fixture.get("operation_result") == "directly_observed_in_fixture"
    return {
        "identity_requires_exact_edition": "identified_fixture_edition" if edition_id_confirmed else "pending_exact_edition",
        "discovery_never_implies_redistribution": "candidate_fixture_redistribution" if redistributable_candidate else "pending_scope_rights",
        "independent_ae_paths": sorted(paths) if valid_views else "pending_path_instance",
        "component_preservation_scope": "declared_component_coverage" if preservation_covered else "unknown_component_coverage",
        "documentary_evidence_never_implies_runtime": "fixture_operation_observed" if runtime_supported else "production_not_tested",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="optional directory of fixed public document responses for byte and anchor verification")
    options = parser.parse_args()
    bundle, evidence = read("case_comparison.json"), read("source_receipts.json")
    cases = []

    def structural(name, expected=None, change=None):
        b, e = deepcopy(bundle), deepcopy(evidence)
        if change:
            change(b, e)
        result = issues(b, e)
        cases.append({"name": name, "review_issues": result, "passed": expected in result if expected else not result})

    structural("case_and_source_review_matrix")
    structural("unobserved_operation_cannot_be_promoted", "documentary_observation_used_as_runtime",
               lambda b, e: b["cases"]["INT-PANGAEA"]["dimensions"]["interoperability"].update(operation_tested=True))
    structural("cross_provider_policy_does_not_support_service_claim", "out_of_scope_case_evidence",
               lambda b, e: b["cases"]["CN-GEODATA"]["dimensions"]["access"].update(evidence_refs=["SCIDB-TERMS#registration"]))
    structural("national_rule_cannot_prove_repo_access", "out_of_scope_case_evidence",
               lambda b, e: b["cases"]["CN-GEODATA"]["dimensions"]["access"].update(evidence_refs=["CN-STATE-RULE#access"]))
    structural("own_terms_do_not_prove_independent_assessment", "independence_mislabelled",
               lambda b, e: b["cases"]["INT-PANGAEA"]["independent_assessments"].append("PANGAEA-TERMS#rights"))
    structural("unknown_redistribution_needs_no_invented_license", "unsupported_observation",
               lambda b, e: b["cases"]["CN-GEODATA"]["dimensions"]["redistribution_rights"].update(observation_zh="invented"))
    structural("source_receipt_missing_digest", "incomplete_source_receipt", lambda b, e: e["sources"]["GEODATA-HELP"].update(sha256="invalid"))
    structural("retained_case_design_cannot_approve_a_gate", "scope_promotion", lambda b, e: b["gates"].update(G2="approved"))
    structural("missing_traceable_anchor", "missing_anchor",
               lambda b, e: b["cases"]["CN-SCIDB"]["dimensions"]["identity"]["evidence_refs"].append("SCIDB-WIDGETS#unseen"))

    def synthetic(name, rule, desired, **changes):
        fixture = {"asset": "fixture-asset", "edition_id": "fixture-v2", "identifier_subject": "fixture-v2",
                   "metadata_visibility": "public_in_fixture", "license_checked_for": "fixture-v2",
                   "permission": "checked_allow_for_fixture_only", "query_component": "table",
                   "declared_replica_components": ["metadata", "table"], "claimed_service": "public_policy",
                   "paths": {"A": {"asset": "fixture-asset", "version": "A-draft"}}}
        fixture.update(changes)
        result = candidate_inputs(fixture)[rule]
        cases.append({"name": name, "synthetic_value": result, "passed": result == desired})

    synthetic("edition_identifier_at_exact_scope", "identity_requires_exact_edition", "identified_fixture_edition")
    synthetic("resource_family_pid_not_fixed_edition", "identity_requires_exact_edition", "pending_exact_edition",
              identifier_subject="fixture-family")
    synthetic("public_catalogue_without_license", "discovery_never_implies_redistribution", "pending_scope_rights", permission=None)
    synthetic("past_version_license_not_reused", "discovery_never_implies_redistribution", "pending_scope_rights",
              license_checked_for="fixture-v1")
    synthetic("same_edition_license_can_enter_audit", "discovery_never_implies_redistribution", "candidate_fixture_redistribution")
    synthetic("a_path_does_not_generate_e_path", "independent_ae_paths", ["A"])
    synthetic("e_path_is_its_own_versioned_assertion", "independent_ae_paths", ["E"],
              paths={"E": {"asset": "fixture-asset", "version": "E-draft"}})
    synthetic("wrong_asset_path_does_not_join", "independent_ae_paths", "pending_path_instance",
              paths={"A": {"asset": "fixture-other-asset", "version": "A-draft"}})
    synthetic("metadata_and_tables_declared_preservation", "component_preservation_scope", "declared_component_coverage")
    synthetic("binary_asset_remains_unknown", "component_preservation_scope", "unknown_component_coverage", query_component="binary")
    synthetic("independent_repository_certification_is_not_runtime_uptime", "documentary_evidence_never_implies_runtime",
              "production_not_tested", claimed_service="independent_assessment")
    synthetic("direct_observation_confined_to_synthetic_environment", "documentary_evidence_never_implies_runtime",
              "fixture_operation_observed", operation_result="directly_observed_in_fixture")
    if options.source_dir:
        count = check_actual_snapshots(options.source_dir, evidence["sources"])
        print(f"Fixed document raw bytes and {count} text anchors verified; network calls 0", file=sys.stderr)
    success = sum(case["passed"] for case in cases)
    dimensions = [row for case in bundle["cases"].values() for row in case["dimensions"].values()]
    result = {"baseline": bundle["baseline"], "scope": "offline structural and synthetic design checks", "passed": success, "total": len(cases),
              "public_documents": len(evidence["sources"]), "other_attempts": len(evidence["other_attempts"]),
              "case_dimension_rows": len(dimensions), "documented": sum(row["evidence_state"] == "documented" for row in dimensions),
              "partially_documented": sum(row["evidence_state"] == "partially_documented" for row in dimensions),
              "unverified": sum(row["evidence_state"] == "unverified" for row in dimensions),
              "actual_asset_list_searches": 0, "actual_assets_accessed": 0, "runtime_services_tested": 0,
              "gates": bundle["gates"], "cases": cases}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if success == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
