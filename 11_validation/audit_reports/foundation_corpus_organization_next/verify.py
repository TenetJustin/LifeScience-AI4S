"""Review a fixed synthetic pretraining manifest and its evaluation boundary."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
SHA256 = re.compile(r"[0-9a-f]{64}")
ROLES = {"training", "validation", "heldout_evaluation"}
KINDS = {"document", "native_observation", "generated_output"}


def assess(packets):
    families = defaultdict(set)
    digests = defaultdict(set)
    counts = Counter()
    findings = set()
    seen = set()
    for packet in packets:
        key = packet.get("id")
        role = packet.get("role")
        if not key or key in seen:
            findings.add("missing_or_duplicate_record_identity")
        seen.add(key)
        if role not in ROLES or packet.get("content_kind") not in KINDS:
            findings.add("unknown_record_role_or_modality")
            continue
        counts[role] += 1
        if not all(packet.get(field) for field in ("asset", "release", "component", "source_locator", "observation_unit")):
            findings.add("unresolved_fixed_source_or_unit")
        family = packet.get("source_family")
        digest = packet.get("sha256")
        if family and isinstance(digest, str) and SHA256.fullmatch(digest):
            families[family].add(role)
            digests[digest].add(role)
        else:
            findings.add("unresolved_family_or_digest")
        rights = packet.get("rights")
        expected = {field: packet.get(field) for field in ("asset", "release", "component", "role")}
        if not isinstance(rights, dict) or rights.get("scope") != expected or not rights.get("locator"):
            findings.add("unresolved_rights_for_role_and_release")
        elif rights.get("state") == "verified_restriction":
            findings.add("role_excluded_by_source_terms")
        elif rights.get("state") != "fixture_reviewed":
            findings.add("unresolved_rights_for_role_and_release")
        if packet.get("content_kind") == "native_observation" and not packet.get("scientific_support"):
            findings.add("observation_support_unresolved")
        if packet.get("content_kind") == "generated_output" and not packet.get("generation_record"):
            findings.add("generation_provenance_unresolved")
        if role == "heldout_evaluation" and packet.get("upstream_exposure") != "bounded_fixture_inventory":
            findings.add("heldout_prior_exposure_unresolved")

    if not counts["training"] or not counts["heldout_evaluation"]:
        findings.add("training_or_heldout_inventory_missing")
    if any(len(roles) > 1 for roles in families.values()):
        findings.add("same_source_family_crosses_partition")
    if any(len(roles) > 1 for roles in digests.values()):
        findings.add("same_bytes_cross_partition")
    return {
        "counts_by_role": {role: counts[role] for role in sorted(ROLES)},
        "findings": sorted(findings),
        "actual_corpus_admission_or_model_access": False,
    }


def run_checks(source_cache=None):
    def record(identifier, role, kind, digest):
        item = {"id": identifier, "asset": f"fixture-{identifier}", "release": "fixture-v1",
                "component": "fixture-content", "source_locator": "local fixture pointer",
                "role": role, "source_family": f"source-family-{identifier}",
                "content_kind": kind, "observation_unit": "fixture independently scoped record",
                "sha256": digest * 64}
        item["rights"] = {"state": "fixture_reviewed", "scope": {
            k: item[k] for k in ("asset", "release", "component", "role")}, "locator": "fixture evidence"}
        if kind == "native_observation":
            item["scientific_support"] = "synthetic fixed space-time location"
        if role == "heldout_evaluation":
            item["upstream_exposure"] = "bounded_fixture_inventory"
        return item

    text = record("text", "training", "document", "a")
    tile = record("tile", "training", "native_observation", "b")
    heldout = record("hold", "heldout_evaluation", "document", "c")
    base = [text, tile, heldout]
    cases = [
        ("bounded_mixed_manifest", base, []),
        ("mirror_crosses_source_family", [text, tile, {**heldout,"source_family":text["source_family"]}],
         ["same_source_family_crosses_partition"]),
        ("mirror_renamed_same_bytes", [text, tile, {**heldout,"sha256":text["sha256"]}],
         ["same_bytes_cross_partition"]),
        ("tile_rights_from_another_collection", [text, {**tile,"rights":text["rights"]}, heldout],
         ["unresolved_rights_for_role_and_release"]),
        ("file_not_acquired_and_no_digest", [text, {**tile,"sha256":None}, heldout],
         ["unresolved_family_or_digest"]),
        ("generated_output_without_lineage", [{**text,"content_kind":"generated_output"}, tile, heldout],
         ["generation_provenance_unresolved"]),
        ("record_unknown_sensor_support", [text, {**tile,"scientific_support":None}, heldout],
         ["observation_support_unresolved"]),
        ("no_model_training_source_disclosure", [text, tile, {**heldout,"upstream_exposure":"unknown"}],
         ["heldout_prior_exposure_unresolved"]),
        ("publication_excludes_training", [{**text,"rights":{**text["rights"],"state":"verified_restriction"}}, tile, heldout],
         ["role_excluded_by_source_terms"]),
        ("no_independent_heldout_inventory", [text, tile], ["training_or_heldout_inventory_missing"]),
        ("unknown_component", [{**text,"component":None},tile,heldout],
         ["unresolved_fixed_source_or_unit", "unresolved_rights_for_role_and_release"]),
        ("duplicate_record_id", [{**text,"id":tile["id"]},tile,heldout],
         ["missing_or_duplicate_record_identity"]),
    ]
    results = {}
    for name, records, expected in cases:
        result = assess(records)
        if result["findings"] != sorted(expected) or result["actual_corpus_admission_or_model_access"]:
            raise ValueError(f"{name}: {result}")
        results[name] = result
    evidence = json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
    if len(evidence) != 7 or len({row["id"] for row in evidence}) != 7:
        raise ValueError("seven source snapshots required")
    for row in evidence:
        if (row["http_status"] != 200 or not row["official_url"].startswith("https://")
                or row["bytes_received"] <= 0 or not SHA256.fullmatch(row["sha256"]) or not row["locators"]):
            raise ValueError(f"unverifiable source receipt: {row['id']}")
        if source_cache is not None:
            content = (source_cache / row["id"]).read_bytes()
            if len(content) != row["bytes_received"] or hashlib.sha256(content).hexdigest() != row["sha256"]:
                raise ValueError(f"acquired source snapshot differs: {row['id']}")
    return {"official_receipts": len(evidence), "synthetic_cases": len(results),
            "results": results, "released_real_corpora": 0, "training_runs": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path, help="compare acquired source bytes, if locally retained")
    print(json.dumps(run_checks(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
