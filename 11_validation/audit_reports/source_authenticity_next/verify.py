"""Evaluate authenticity evidence in layers, without inferring scientific approval."""

import json
from pathlib import Path


def assess(case):
    identity = case["identity"]
    authority = case["responsible_source"]
    files = case["file_fixity"]
    lineage = case["lineage"]
    conflict = (authority == "conflicting" or files == "mismatch" or identity == "conflicting")

    if conflict:
        result = "hold_identity_or_integrity_conflict"
    elif identity != "fixed_release" or authority != "verified_for_release":
        result = "hold_for_exact_release_and_source"
    elif files != "match_issuer_release_manifest":
        result = "verified_release_metadata_only"
    elif lineage != "verified_for_claim":
        result = "verified_release_and_bytes_claim_lineage_pending"
    else:
        result = "verified_release_bytes_and_documented_lineage"

    return {
        "decision": result,
        "identity": identity,
        "responsible_source": authority,
        "file_fixity": files,
        "claim_lineage": lineage,
        "repository_certificate": case.get("repository_certificate", "unknown"),
        "scientific_truth": "requires_separate_review",
        "access_or_admission": "requires_separate_review",
    }


def run_checks():
    complete = {
        "identity": "fixed_release",
        "responsible_source": "verified_for_release",
        "file_fixity": "match_issuer_release_manifest",
        "lineage": "verified_for_claim",
    }
    tests = [
        ("verified_location_and_lineage", {}, "verified_release_bytes_and_documented_lineage"),
        ("source_claim_still_unsupported", {"lineage": "missing"}, "verified_release_and_bytes_claim_lineage_pending"),
        ("reputation_does_not_resolve_release",
         {"repository_certificate": "known", "identity": "collection_only"}, "hold_for_exact_release_and_source"),
        ("format_and_title_match_only", {"identity": "unresolved"}, "hold_for_exact_release_and_source"),
        ("candidate_mirror_matches_its_own_digest", {"responsible_source": "mirror_claim_only"},
         "hold_for_exact_release_and_source"),
        ("publisher_and_registry_disagree", {"responsible_source": "conflicting"}, "hold_identity_or_integrity_conflict"),
        ("same_fixed_id_conflicting_target", {"identity": "conflicting"}, "hold_identity_or_integrity_conflict"),
        ("declared_size_and_digest_only", {"file_fixity": "not_recomputed"}, "verified_release_metadata_only"),
        ("header_only", {"file_fixity": "head_only"}, "verified_release_metadata_only"),
        ("same_size_different_digest", {"file_fixity": "mismatch"}, "hold_identity_or_integrity_conflict"),
    ]
    outcomes = {}
    for name, changes, expected in tests:
        result = assess({**complete, **changes})
        if result["decision"] != expected or not result["scientific_truth"] == result["access_or_admission"] == "requires_separate_review":
            raise ValueError(f"{name}: {result}")
        outcomes[name] = result["decision"]

    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    readings = {r["id"]: r["observed"] for r in receipts if r["http_status"] == 200}
    world = readings["WORLDCOVER-DATACITE"]
    if not (world["doi"] == "10.5281/zenodo.7254221" and world["version"] == "v200"
            and world["is_version_of"] == "10.5281/zenodo.7254220"):
        raise ValueError("WorldCover fixed release and collection identities differ from the registry")
    noaa = readings["GHCN-DATACITE"]
    if noaa["doi"] != "10.7289/v5d21vhz" or noaa["version_field"] is not None:
        raise ValueError("do not infer that the catalog entry fixes a file snapshot")
    if readings["GHCN-NCEI"]["readme_version"] != "3.35":
        raise ValueError("observed documentation version is required")
    if readings["CTS-PDF"]["release_version"] != "01.00":
        raise ValueError("CoreTrustSeal specification version missing")
    return {
        "source_receipts": len(readings),
        "synthetic_checks": len(outcomes),
        "outcomes": outcomes,
        "public_metadata_cases": 2,
        "asset_files_fetched": 0,
        "scientific_acceptances": 0,
    }


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
