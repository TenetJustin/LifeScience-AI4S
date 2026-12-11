"""Test source-backed scientific entity identity rules and both metadata editions."""

from copy import deepcopy
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[2] / "01_research/phase_07a"
sys.path.insert(0, str(PHASE / "m1"))
from validate import M1Validator, original


KEY_FIELDS = ("kind", "authority", "scheme", "value", "snapshot")


def key(record):
    return tuple(record.get(field) for field in KEY_FIELDS)


def identity_status(request, authorities):
    if any(value is None for value in key(request)):
        return "pending_qualified_identity"
    item = authorities.get(key(request))
    if item is None:
        return "pending_source_lookup"
    if item["source_record_state"] != "current_in_snapshot":
        return "pending_audited_replacement"
    return "verified_source_identity"


def normalized_entities(identities, version):
    return [
        {"id": row["id"], "schema_version": version, "entity_kind": row["kind"], "label": row["label"],
         "identifiers": [{"scheme": row["scheme"], "value": row["value"], "scope": "record",
                          "authority": row["authority"]}],
         "terms": [{"system": row["authority"], "term": row["value"], "version": row["snapshot"]}]}
        for row in identities
    ]


def verify():
    package = json.loads((HERE / "identity_sources.json").read_text(encoding="utf-8"))
    identities = package["identities"]
    authorities = {key(row): row for row in identities}
    by_id = {row["id"]: row for row in identities}
    receipts = {row["id"]: row for row in package["sources"]}
    assert len(authorities) == len(by_id) == 4
    assert len(receipts) == len(package["sources"]) == 5
    assert all(row["status"] == 200 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) for row in receipts.values())
    assert all(row["source_ids"] and set(row["source_ids"]) <= receipts.keys() for row in identities)
    taxon, gene, protein, disease = identities
    assert (gene["value"], protein["value"], disease["value"]) == ("HGNC:11998", "P04637", "MONDO:0007254")
    assert taxon["value"] == f'NCBITaxon:{protein["observed"]["taxon_id"]}'
    link, = package["source_links"]
    assert (by_id[link["from"]]["kind"], by_id[link["to"]]["kind"], link["equivalence_claim"]) == ("gene", "protein", False)

    held = deepcopy(authorities)
    obsolete = {**disease, "value": "MONDO:fixture-legacy", "source_record_state": "historical_test_only"}
    held[key(obsolete)] = obsolete
    cases = [
        ("taxon_id_in_namespace", taxon, "verified_source_identity"),
        ("hgnc_approved_id", gene, "verified_source_identity"),
        ("uniprot_reviewed_accession", protein, "verified_source_identity"),
        ("disease_at_ols_release", disease, "verified_source_identity"),
        ("gene_symbol_is_not_accession", {**gene, "value": "P53"}, "pending_source_lookup"),
        ("gene_and_protein_are_distinct", {**protein, "kind": "gene"}, "pending_source_lookup"),
        ("canonical_accession_does_not_verify_isoform", {**protein, "value": protein["value"] + "-2"}, "pending_source_lookup"),
        ("same_disease_id_in_unchecked_release", {**disease, "snapshot": "fixture-unchecked-version"}, "pending_source_lookup"),
        ("label_without_authority", {"label": "breast cancer"}, "pending_qualified_identity"),
        ("obsolete_term_needs_documented_replacement", obsolete, "pending_audited_replacement"),
    ]
    outcomes = {}
    for name, record, expected in cases:
        actual = identity_status(record, held)
        if actual != expected:
            raise ValueError(f"{name}: {actual} != {expected}")
        outcomes[name] = actual

    validations = {}
    editions = {"0.1.0": original.BundleValidator(PHASE / "phase07a_v0.1.0"), "0.2.0-m1": M1Validator()}
    for version, validator in editions.items():
        records = {kind: [] for kind in original.SCHEMA_TYPES}
        # M1 retains the original 0.1.0 scientific-entity schema.
        records["scientific_entity"] = normalized_entities(identities, "0.1.0")
        errors = validator.validate({"profile": "internal", "records": records})
        if errors:
            raise ValueError(f"{version}: {errors}")
        validations[version] = len(records["scientific_entity"])

    return {"source_records": len(receipts), "identity_cases": outcomes, "core_entities_validated": validations,
            "sequence_payloads": package["sequence_payloads"], "clinical_interpretations": package["clinical_interpretations"]}


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
