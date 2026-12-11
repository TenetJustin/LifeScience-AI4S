#!/usr/bin/env python3
"""Check the original and M1 dataset-to-literature rules using saved source observations."""

import json
import sys
from copy import deepcopy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M1 = ROOT / "01_research/phase_07a/m1"
sys.path.insert(0, str(M1))
from validate import M1Validator, original


def without_claims(bundle, target_id):
    bundle["records"]["evidence"] = [
        claim for claim in bundle["records"]["evidence"] if claim["target"]["record_id"] != target_id
    ]


def check_sources(bundle, entry, receipts):
    records = bundle["records"]
    relation = next(row for row in records["relationship"] if row["id"] == entry["relation_id"])
    subject = next(row for row in records["dataset"] if row["id"] == relation["subject"]["record_id"])
    target = next(row for row in records["scientific_entity"] if row["id"] == relation["object"]["record_id"])
    citation = receipts[entry["citation_source"]]
    identity = receipts[entry["publication_identity_source"]]
    claims = {
        claim["target"]["pointer"]: claim for claim in records["evidence"]
        if claim["target"]["record_id"] == relation["id"]
    }
    predicate_sources = claims["/predicate"]["sources"]
    source_locations = {row["locator"]["value"] for row in predicate_sources
                        if row["url"] == citation["url"]}
    assert relation["subject"]["record_type"] == "dataset"
    assert relation["object"]["record_type"] == "scientific_entity"
    assert target["entity_kind"] == "literature"
    assert relation["predicate"] == "cites" and relation["epistemic_type"] == "provenance_statement"
    assert subject["source"]["record_url"]
    assert entry["asset_identifier"].casefold() in {
        item["value"].casefold() for item in subject["identifiers"]
    }
    assert entry["publication_doi"] in {item["value"].casefold() for item in target["identifiers"]}
    assert citation["status"] == identity["status"] == 200
    assert identity["observed"]["doi"] == entry["publication_doi"]
    assert identity["observed"]["type"] == "journal-article"
    observed = citation["observed"]
    assert observed["publication_doi"] == entry["publication_doi"]
    assert observed["asset_identifier"] == entry["asset_identifier"]
    assert {entry["asset_locator"], entry["citation_locator"]} <= source_locations
    leaves = {original.encode_pointer(parts) for parts, _ in original.leaves(relation)} - {"/id", "/schema_version"}
    assert leaves == claims.keys()
    assert all(claim["state"] == "verified" and claim["basis"] == "source_statement" for claim in claims.values())
    return len(leaves)


def validate_suite(validator, version, fixtures, rules, receipts):
    results = []

    def check(case, bundle, expected):
        observed = sorted({error["code"] for error in validator.validate(bundle)})
        results.append({"case": case, "expected": expected, "observed": observed, "passed": expected == observed})

    for entry in rules["official_release_examples"]:
        valid = deepcopy(fixtures[entry["fixture_id"]])
        for asset in valid["records"]["dataset"]:
            asset["schema_version"] = version
        verified = check_sources(valid, entry, receipts)
        check(entry["fixture_id"] + "_verified", valid, [])
        results[-1]["source_supported_relation_fields"] = verified
        for mutation, expected in (
            ("dangling_literature", ["reference"]),
            ("cites_to_non_literature", ["reference"]),
            ("reverse_endpoints", ["endpoint_kind", "reference"]),
            ("epistemic_causal", ["schema"]),
            ("release_without_citation_proof", ["missing_evidence"]),
        ):
            sample = deepcopy(valid)
            relation = next(row for row in sample["records"]["relationship"] if row["id"] == entry["relation_id"])
            if mutation == "release_without_citation_proof":
                sample["records"]["evidence"] = [
                    claim for claim in sample["records"]["evidence"]
                    if (claim["target"]["record_id"], claim["target"]["pointer"]) != (relation["id"], "/predicate")
                ]
            else:
                sample["profile"] = "internal"
                without_claims(sample, relation["id"])
                if mutation == "dangling_literature":
                    relation["object"]["record_id"] = "synthetic-absent-publication"
                elif mutation == "cites_to_non_literature":
                    target_id = relation["object"]["record_id"]
                    target = next(row for row in sample["records"]["scientific_entity"] if row["id"] == target_id)
                    without_claims(sample, target_id)
                    target["entity_kind"] = "model"
                elif mutation == "reverse_endpoints":
                    relation["subject"], relation["object"] = relation["object"], relation["subject"]
                elif mutation == "epistemic_causal":
                    relation["epistemic_type"] = "causal_assertion"
            check(entry["fixture_id"] + "_" + mutation, sample, expected)
    return results


def main():
    rules = original.load_json(HERE / "literature_rules.json")
    captures = original.load_json(HERE / "source_receipts.json")
    sources = captures["sources"]
    assert all(receipt["status"] == 200 and receipt["bytes"] > 0 and receipt["sha256"] for receipt in sources.values())
    for mapping in rules["mappings"]:
        assert all(key in sources for key in mapping["source"].split("|"))
    fixtures = original.load_json(original.ROOT / "validation_cases.json")["fixtures"]
    validators = {"0.1.0": original.BundleValidator(original.ROOT), "0.2.0-m1": M1Validator()}
    results = {
        version: validate_suite(validator, version, fixtures, rules, sources)
        for version, validator in validators.items()
    }
    checked = [row for items in results.values() for row in items]
    count = sum(row["passed"] for row in checked)
    print(original.json_text({
        "baseline": rules["baseline"],
        "task_id": rules["task_id"],
        "published_source_receipts": len(sources),
        "verified": count,
        "total": len(checked),
        "results": results,
    }), end="")
    return 0 if count == len(checked) else 1


if __name__ == "__main__":
    raise SystemExit(main())
