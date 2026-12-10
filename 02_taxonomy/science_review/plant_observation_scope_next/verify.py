"""Replay limited plant scope references while preserving the approved taxonomy baseline."""

import argparse
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NODE_TABLE = "02_taxonomy/m1/candidate_nodes.json"
OPEN_REVIEW = "11_validation/audit_reports/phase03_level_two_acceptance_next/verification.json"
ASSESSMENTS = {
    "individual_phenology_time_status": "scoped_route_candidate",
    "individual_morphology_and_structure": "scope_competition_keep_pending",
    "physical_source_archive_catalogue": "catalog_scope_only",
    "multiproxy_climate_collection": "external_companion_scope",
    "mixed_trait_reference_collection": "hold_multiple_specific_scopes",
    "organ_formation_as_main_result": "related_development_path",
}


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def content(response, kind):
    if kind == "html":
        text = response.decode(errors="replace")
        text = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", text, flags=re.I | re.S)
    else:
        parsed = json.loads(response)
        if kind == "neon":
            product = parsed["data"]
            text = json.dumps({key: product[key] for key in
                               ("productCode", "productName", "productDescription", "releases")}, ensure_ascii=False)
        elif kind == "crossref":
            text = json.dumps(parsed["message"], ensure_ascii=False)
        elif kind == "datacite":
            text = json.dumps(parsed["data"]["attributes"], ensure_ascii=False)
        else:
            raise ValueError(f"Unknown source response type {kind}")
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def verify_registration(awaited, product, edition):
    if product["productCode"] != awaited["family"] or awaited["version"] not in {
        record["release"] for record in product["releases"]
    }:
        raise ValueError("Product registration and cited edition do not agree")
    if (edition["doi"], edition["version"]) != (awaited["doi"], awaited["version"]):
        raise ValueError("DOI points to a different registered release")
    if not any(awaited["family"] in item["title"] for item in edition["titles"]):
        raise ValueError("DOI title does not identify the intended product")
    assert edition["types"]["resourceTypeGeneral"] == "Dataset"


def verify_sources(cache):
    receipts = json.loads((HERE / "source_receipts.json").read_text())
    sources = {row["id"]: row for row in receipts["sources"]}
    assert len(sources) == len(receipts["sources"]) == 9
    for identifier, source in sources.items():
        assert source["status"] == 200 and source["bytes"] > 0
        assert datetime.fromisoformat(source["retrieved_at"]).utcoffset() is not None
        assert re.fullmatch(r"[0-9a-f]{64}", source["sha256"]) and source["locator"]
        if cache is not None:
            raw = (cache / identifier).read_bytes()
            assert len(raw) == source["bytes"] and sha256(raw).hexdigest() == source["sha256"]
            evidence = content(raw, source["format"])
            assert all(piece.casefold() in evidence.casefold() for piece in source["excerpts"]), identifier
    bindings = receipts["registration_bindings"]
    assert [(row["family"], row["version"]) for row in bindings] == [
        ("DP1.10045.001", "RELEASE-2021"), ("DP1.10055.001", "RELEASE-2026")
    ]
    edge = receipts["publication_companion"]
    if cache is not None:
        for label, expected in zip(("WOODY", "PHENOLOGY"), bindings):
            product = json.loads((cache / f"NEON-{label}-REGISTRY").read_bytes())["data"]
            edition = json.loads((cache / f"NEON-{label}-EDITION").read_bytes())["data"]["attributes"]
            verify_registration(expected, product, edition)
        collection = json.loads((cache / "PAGES2K-ARCHIVE").read_bytes())["data"]["attributes"]
        assert collection["doi"] == edge["collection"] and collection["types"]["resourceTypeGeneral"] == "Collection"
        assert any(link["relationType"] == edge["relation"] and link["relatedIdentifier"] == edge["article"]
                   for link in collection["relatedIdentifiers"])
    return sources, bindings, edge


def verify_case(case, sources):
    if case["assessment"] != ASSESSMENTS[case["role"]] or not case["reason"].strip():
        raise ValueError("Scientific role does not support the proposed documentary outcome")
    if not case["sources"] or not set(case["sources"]) <= sources.keys():
        raise ValueError("Condition requires a source identity")
    return case["assessment"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    tree = json.loads(pinned(commit, NODE_TABLE))
    old_open = json.loads(pinned(commit, OPEN_REVIEW))
    assert tree["version"] == "m1-draft.1" and tree["g2"] == old_open["g2"] == "open"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    assert sorted(review["nodes"]) == ["A05.01", "E01.07"]
    fragments = {}
    for identifier, change in review["nodes"].items():
        track = nodes[identifier]["scheme"]
        assert identifier in old_open["results"][track]["open_boundary_ids"]
        leaf = nodes[identifier]
        assert nodes[leaf["parent_id"]]["parent_id"] == f"{track}-ROOT"
        field = change["field"]
        assert field in {"candidate_inclusion", "candidate_exclusion"} and change["fragment"].strip()
        assert change["fragment"] != leaf[field]
        fragments[identifier] = {"field": field, "previous": leaf[field], "fragment": change["fragment"],
                                 "parent_id": leaf["parent_id"], "policy": "local_scope_note_only"}
    assert nodes["A05.01.02"]["parent_id"] == "A05.01"
    assert nodes[nodes["E01.07.03.02"]["parent_id"]]["parent_id"] == "E01.07"
    sources, bindings, edge = verify_sources(args.source_cache)
    observed = {case["id"]: verify_case(case, sources) for case in review["observed"]}
    assert len(observed) == len(review["observed"]) == 5
    for case in review["synthetic"]:
        assert case["assessment"] == ASSESSMENTS[case["role"]]
    inherited = {}
    for entry in review["pinned_inherited"]:
        data = pinned(commit, entry["path"])
        assert isinstance(json.loads(data), dict)
        inherited[entry["path"]] = sha256(data).hexdigest()

    valid = review["observed"][0]
    negative_cases = {
        "whole_plant_claim_from_climate_proxy": {**valid, "role": "multiproxy_climate_collection"},
        "study_role_from_unverified_source": {**valid, "sources": ["generic_search_result"]},
        "catalogue_is_not_fixed_biological_case": {**valid, "role": "physical_source_archive_catalogue"},
    }
    for name, fixture in negative_cases.items():
        try:
            verify_case(fixture, sources)
        except ValueError:
            continue
        raise AssertionError(f"Invalid scope passed: {name}")
    assert review["limits"] == {"g2": "open", "formal_assignments": 0, "node_full_acceptance": False,
                                "automatic_conversion": False, "payload_downloads": 0}
    print(json.dumps({"baseline": commit, "scoped_open_level_two_nodes": fragments, "observed_roles": observed,
                      "checked_source_receipts": len(sources), "fixed_registrations": bindings,
                      "publication_companion": edge, "inherited_receipts": inherited,
                      "synthetic_cases": len(review["synthetic"]), "rejected_cases": list(negative_cases),
                      "limits": review["limits"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
