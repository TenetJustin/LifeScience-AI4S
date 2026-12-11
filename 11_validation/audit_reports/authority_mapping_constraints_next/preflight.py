"""Read-only gate for proposed mappings restricted to three audited ABS fields."""

import argparse
import json
from pathlib import Path


SPEC = json.loads(Path(__file__).with_name("rules.json").read_text())
VERSIONS = SPEC["versions"]
RULES = {(item["source"], item["target"]): item for item in SPEC["rules"]}
GROUPS = {(item["parent"], item["target"]): item["group_locator"] for item in SPEC["rules"]}


def decide(proposal):
    if any(proposal.get(key) != expected for key, expected in VERSIONS.items()):
        return "blocked_version_evidence"
    source, target = proposal.get("source"), proposal.get("target")
    relation, locator = proposal.get("relation"), proposal.get("locator")
    field = RULES.get((source, target))
    group = GROUPS.get((source, target))
    if field is not None:
        expected = field["decision"]
        if expected == "official_field_exclusion" and relation != expected:
            return "blocked_explicit_exclusion"
        if relation != expected:
            return "blocked_field_scope_promotion"
        if locator != field["field_locator"]:
            return "blocked_field_evidence_locator"
        return "supported_field_exclusion" if expected == "official_field_exclusion" else "supported_field_inclusion"
    if group is not None:
        if relation != "official_partial_correspondence":
            return "blocked_partial_group_promotion"
        if locator != group:
            return "blocked_group_evidence_locator"
        return "supported_partial_group_only"
    return "pending_no_scoped_evidence"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposal", type=Path, help="One JSON mapping proposal")
    args = parser.parse_args()
    decision = decide(json.loads(args.proposal.read_text()))
    print(json.dumps({"decision": decision}, ensure_ascii=False))
    raise SystemExit(0 if decision.startswith("supported_") else 1)
