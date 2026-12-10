"""Check non-operational typed relationship and epistemic-layer design fixtures."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCHEMAS = ROOT / "01_research/phase_07a/phase07a_v0.1.0"
MODEL = json.loads((HERE / "model.json").read_text())


def finding(claim, endpoints, releases):
    if claim["predicate"] not in MODEL["relationship_layers"]["science"]:
        return "nonscientific_edge_needs_separate_layer"
    rule = MODEL["claim_predicates"][claim["predicate"]]
    if tuple(endpoints.get(claim[side]) for side in ("subject", "object")) != (rule["subject"], rule["object"]):
        return "wrong_endpoint_kind_or_direction"
    if not all(claim["scope"].get(key) for key in MODEL["scope_keys"]):
        return "unknown_or_incomplete_scientific_scope"
    if claim["evidence_kind"] != rule["requires"]:
        return "evidence_does_not_resolve_claim_type"
    evidence = claim["evidence"]
    required = MODEL["records"]["evidence_link"]
    if not all(evidence.get(key) for key in required):
        return "missing_evidence_selector_or_scope"
    if (evidence["assertion_id"], evidence["assertion_revision"]) != (claim["assertion_id"], claim["revision"]):
        return "evidence_binds_other_claim_revision"
    if evidence["component"] not in releases.get(evidence["release_id"], ()):
        return "component_not_bound_to_declared_release"
    if evidence["bearing"] not in MODEL["evidence_bearings"]:
        return "unknown_evidence_bearing"
    if evidence["access_scope"] != "synthetic_replay":
        return "evidence_access_requires_separate_review"
    if claim["review_state"] != "independently_rechecked":
        return "candidate_pending_independent_recheck"
    return "scoped_candidate_ready_for_review"


def compare(left, right):
    anchors = ("subject", "predicate", "object", "scope", "method")
    if any(left[key] != right[key] for key in anchors):
        return "noncomparable_statement_scope"
    if left["polarity"] != right["polarity"]:
        return "same_scope_disagreement_preserve_both"
    return "same_scope_no_polarity_conflict"


def verify(cache=None):
    schema = json.loads((SCHEMAS / "relationship.schema.json").read_text())
    baseline_predicates = set(schema["properties"]["predicate"]["enum"])
    if not set(MODEL["claim_predicates"]) <= baseline_predicates:
        raise ValueError("scientific relations must use existing research predicates")
    sources = json.loads((HERE / "source_receipts.json").read_text())
    if len(sources) != 7 or len({row["id"] for row in sources}) != 7:
        raise ValueError("expected seven independently identified standards")
    for row in sources:
        if row["status"] != 200 or not row["locators"]:
            raise ValueError(f"unverified source: {row['id']}")
        if cache is not None:
            data = (cache / row["id"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != row["sha256"] or len(data) != row["bytes_received"]:
                raise ValueError(f"changed source bytes: {row['id']}")

    ends = {"property": "observable_property", "feature": "individual_feature", "event": "sampling_event",
            "second-property": "observable_property", "concept": "vocabulary_concept"}
    releases = {"fixture-v1": {"fixed-table"}, "fixture-v2": {"new-appendix"}}
    claim = {
        "assertion_id": "fixture-statement", "revision": "r1", "subject": "property", "object": "feature",
        "predicate": "measured_in", "scope": {key: "bounded-fixture" for key in MODEL["scope_keys"]},
        "method": "documented observational fixture", "polarity": "affirmative", "review_state": "independently_rechecked",
        "evidence_kind": "actual_measurement_evidence",
        "evidence": {"assertion_id": "fixture-statement", "assertion_revision": "r1", "release_id": "fixture-v1",
                     "component": "fixed-table", "selector": "fictional line 17", "bearing": "supports",
                     "access_scope": "synthetic_replay"},
    }
    evidence = claim["evidence"]
    cases = [
        ("typed_measurement", {}, "scoped_candidate_ready_for_review"),
        ("bibliographic_edge", {"predicate": "cites"}, "nonscientific_edge_needs_separate_layer"),
        ("terminology_edge", {"predicate": "exact_match_candidate"}, "nonscientific_edge_needs_separate_layer"),
        ("lineage_edge", {"predicate": "derived_from"}, "nonscientific_edge_needs_separate_layer"),
        ("concept_is_not_feature", {"object": "concept"}, "wrong_endpoint_kind_or_direction"),
        ("implicit_reverse", {"subject": "feature", "object": "property"}, "wrong_endpoint_kind_or_direction"),
        ("cross_population_unspecified", {"scope": {}}, "unknown_or_incomplete_scientific_scope"),
        ("model_output_promoted_to_measurement", {"evidence_kind": "model_prediction"},
         "evidence_does_not_resolve_claim_type"),
        ("cited_but_no_raw_line", {"evidence": {**evidence, "selector": None}}, "missing_evidence_selector_or_scope"),
        ("evidence_for_superseded_statement", {"revision": "r2"}, "evidence_binds_other_claim_revision"),
        ("same_labels_other_archive", {"evidence": {**evidence, "release_id": "fixture-v2"}},
         "component_not_bound_to_declared_release"),
        ("rights_infer_from_catalogue", {"evidence": {**evidence, "access_scope": "metadata_only"}},
         "evidence_access_requires_separate_review"),
        ("review_pending", {"review_state": "source_reported"}, "candidate_pending_independent_recheck"),
    ]
    results = {}
    for name, updates, expected in cases:
        result = finding({**claim, **updates}, ends, releases)
        if result != expected:
            raise ValueError(f"{name}: {result}")
        results[name] = result
    opposite = {**claim, "polarity": "negative", "assertion_id": "fixture-counterstatement"}
    results["opposite_same_scope"] = compare(claim, opposite)
    results["opposite_different_time"] = compare(claim, {**opposite, "scope": {**claim["scope"], "time_support": "other"}})
    if (results["opposite_same_scope"], results["opposite_different_time"]) != (
            "same_scope_disagreement_preserve_both", "noncomparable_statement_scope"):
        raise ValueError("scientific discordance scope drift")
    schema_hashes = {name: hashlib.sha256((SCHEMAS / name).read_bytes()).hexdigest() for name in (
        "relationship.schema.json", "scientific_entity.schema.json", "provenance.schema.json", "evidence.schema.json")}
    return {"passed": len(results), "standards": len(sources), "baseline_schema_hashes": schema_hashes,
            "fixture_outcomes": results, "production_writes": 0, "actual_assertion_admissions": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    print(json.dumps(verify(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
