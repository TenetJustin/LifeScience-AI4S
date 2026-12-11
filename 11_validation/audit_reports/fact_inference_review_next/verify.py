#!/usr/bin/env python3
"""Replay the scoped fact-preservation sample against frozen evidence pointers."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


FOLDER = Path(__file__).resolve().parent
REPO = FOLDER.parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source-cache", type=Path)
args = parser.parse_args()
bundle = json.loads((FOLDER / "fact_audit.json").read_text())


def read_pointer(document, pointer):
    current = document
    for token in pointer.split("/")[1:]:
        member = token.replace("~1", "/").replace("~0", "~")
        current = current[int(member)] if isinstance(current, list) else current[member]
    return current


def assess_claim(claim, category, scope=None, version=None):
    if scope is not None and claim["scope"] != scope:
        return "requested_scope_lacks_evidence"
    if version is not None and claim["version"] != version:
        return "source_version_mismatch"
    if claim["classification"] != category:
        return "preserve_original_evidence_category"
    if category == "unknown":
        return "preserve_unknown"
    return "traceable_at_original_scope"


docs = {}
for ref, source in bundle["structured_source_artifacts"].items():
    body = (REPO / source["path"]).read_bytes()
    assert sha256(body).hexdigest() == source["sha256"], ref
    docs[ref] = json.loads(body)

receipts_checked = 0
if args.source_cache:
    for source in bundle["original_bytes_rechecked_from_prior_cache"]:
        body = (args.source_cache / source["file_name"]).read_bytes()
        assert len(body) == source["bytes"]
        assert sha256(body).hexdigest() == source["sha256"]
        receipts_checked += 1

fact_classes = Counter()
field_checks = 0
outcomes = []
claims = {r["id"]: r for r in bundle["claims"]}
assert len(claims) == len(bundle["claims"])
for row in claims.values():
    fact_classes[row["classification"]] += 1
    assert row["classification"] in bundle["field_origins"]
    for check in row["field_checks"]:
        actual = read_pointer(docs[check["ref"]], check["pointer"])
        expected = check["value"]
        if check["check"] == "equal":
            assert json.dumps(actual) == json.dumps(expected), (row["id"], check)
        elif check["check"] == "contains":
            assert expected in actual, (row["id"], check)
        else:
            raise ValueError("Unknown witness check")
        field_checks += 1
    outcomes.append({
        "id": row["id"], "classification": row["classification"],
        "result": assess_claim(row, row["classification"]),
    })
cases = [
    ("head_promoted_to_payload_proof", "F02", "source_fact", "loaded_tile_payload", None, "requested_scope_lacks_evidence"),
    ("registered_version_reused_for_another_release", "F01", "source_fact", None, "WorldCover v100", "source_version_mismatch"),
    ("model_output_promoted_to_observed_fact", "F03", "source_fact", None, None, "preserve_original_evidence_category"),
    ("unlocated_reference_promoted_to_verified", "F04", "source_fact", None, None, "preserve_original_evidence_category"),
    ("reanalysis_treated_as_direct_observation", "F05", "source_fact", "station_measurement", None, "requested_scope_lacks_evidence"),
    ("paper_assessment_treated_as_project_measurement", "F06", "source_fact", "project_repeat", None, "requested_scope_lacks_evidence"),
    ("registry_statement_issued_as_file_validation", "F07", "source_fact", "pinned_file_verified", None, "requested_scope_lacks_evidence"),
    ("candidate_mapping_promoted_to_accepted_fact", "F08", "source_fact", None, None, "preserve_original_evidence_category"),
    ("untested_mapping_remains_unknown", "F09", "unknown", None, None, "preserve_unknown"),
]
rejections = []
for name, id_, category, scope, version, expected in cases:
    actual = assess_claim(claims[id_], category, scope, version)
    assert actual == expected, name
    rejections.append({"fixture": name, "result": actual})
print(json.dumps({
    "claims_reviewed_in_purposive_sample":len(claims),
    "claim_layer_counts":dict(sorted(fact_classes.items())),
    "structured_field_witness_checks":field_checks,
    "raw_artifacts_verified_this_replay": receipts_checked,
    "sample_outcomes":outcomes,
    "synthetic_counterexamples":rejections,
    "full_catalogue_coverage_measured":False,
    "full_catalogue_blinded_acceptance":False,
}, ensure_ascii=False, indent=2))
