"""Replay a bounded comparative animal scope review for one open second-level node."""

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
OPEN_INVENTORY = "11_validation/audit_reports/phase03_level_two_acceptance_next/verification.json"
EXPECTED = {
    "explicit_multispecies_comparison": "scoped_comparison_candidate",
    "trait_catalogue_without_single_comparison": "retain_trait_catalogue_scope",
    "multigroup_inventory": "hold_comparative_primary_scope",
    "registered_software_media": "hold_underlying_measurement_identity",
    "taxonomy_only": "taxonomy_reference_only",
}
ROOT_SCOPE = {"A05.03"}


def fixed(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def content(raw, form):
    if form == "html":
        text = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", raw.decode(errors="replace"), flags=re.I | re.S)
    else:
        record = json.loads(raw)
        if form == "crossref":
            selected = record["message"]
        elif form == "europe_pmc":
            selected, = [row for row in record["resultList"]["result"]
                         if row.get("doi", "").casefold() == "10.1111/ele.13898"]
        elif form == "datacite":
            selected = record["data"]["attributes"]
        else:
            raise ValueError(f"Unsupported metadata format: {form}")
        text = json.dumps(selected, ensure_ascii=False)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def sources(cache):
    document = json.loads((HERE / "source_receipts.json").read_text())
    rows = {row["id"]: row for row in document["sources"]}
    assert len(rows) == len(document["sources"]) == 8
    for identifier, row in rows.items():
        assert row["status"] == 200 and row["bytes"] > 0
        assert datetime.fromisoformat(row["retrieved_at"]).utcoffset() is not None
        assert re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) and row["locator"] and row["excerpts"]
        if cache is not None:
            raw = (cache / identifier).read_bytes()
            assert len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"]
            observed = content(raw, row["format"])
            assert all(excerpt.casefold() in observed.casefold() for excerpt in row["excerpts"]), identifier
    unavailable, = document["unavailable"]
    assert unavailable["status"] == 404 and unavailable["id"] not in rows and unavailable["substitute"] in rows
    if cache is not None:
        records = {key: json.loads((cache / key).read_bytes())["data"]["attributes"]
                   for key in ("AVONET-FIXED-EDITION", "AMNIOTE-FIXED-EDITION", "SHEARD-ARCHIVE")}
        assert records["AVONET-FIXED-EDITION"]["types"]["resourceTypeGeneral"] == "Dataset"
        assert any("10.111/ele.13898" in title["title"] for title in records["AVONET-FIXED-EDITION"]["titles"])
        amniote = records["AMNIOTE-FIXED-EDITION"]
        assert amniote["types"]["resourceTypeGeneral"] == "Collection"
        assert any(link["relatedIdentifier"] == "10.1890/15-0846r.1" and link["relationType"] == "IsSupplementTo"
                   for link in amniote["relatedIdentifiers"])
        assert records["SHEARD-ARCHIVE"]["types"]["resourceTypeGeneral"] == "Software"
    return rows, unavailable


def check_outcome(case, available):
    if (not case["reason"].strip() or EXPECTED[case["role"]] != case["assessment"]
            or not case["sources"] or not set(case["sources"]) <= available.keys()):
        raise ValueError("The documented case cannot support that assessment")
    return case["assessment"]


def field_fragments(drafts, nodes, inventory):
    if set(drafts) != ROOT_SCOPE:
        raise ValueError("Review scope must match the one selected open node")
    output = {}
    for identifier, draft in drafts.items():
        node = nodes[identifier]
        assert identifier in inventory["results"][node["scheme"]]["open_boundary_ids"]
        key = draft["field"]
        if key not in {"candidate_inclusion", "candidate_exclusion"} or not draft["fragment"].strip():
            raise ValueError("Invalid candidate field or empty fragment")
        assert node["scientific_containment_status"] == "open_boundary_conflict"
        output[identifier] = {"field": key, "previous": node[key], "fragment": draft["fragment"],
                              "parent": node["parent_id"], "policy": "local_scope_note_only"}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    data = json.loads(fixed(commit, NODE_TABLE))
    inventory = json.loads(fixed(commit, OPEN_INVENTORY))
    assert data["version"] == "m1-draft.1" and data["g2"] == inventory["g2"] == "open"
    nodes = {row["node_id"]: row for row in data["nodes"]}
    proposals = field_fragments(review["nodes"], nodes, inventory)
    assert nodes["A05.03.01"]["parent_id"] == nodes["A05.03.02"]["parent_id"] == "A05.03"
    assert nodes["E01.07.05.01"]["parent_id"] == nodes["E01.07.05.02"]["parent_id"] == "E01.07.05"
    assert nodes["E01.07.05"]["parent_id"] == "E01.07"

    available, unavailable = sources(args.source_cache)
    results = {row["id"]: check_outcome(row, available) for row in review["cases"]}
    assert len(results) == len(review["cases"]) == 4
    for row in review["synthetic"]:
        assert row["assessment"] == EXPECTED[row["role"]]
    inherited = {}
    for entry in review["pinned_inherited"]:
        raw = fixed(commit, entry["path"])
        assert isinstance(json.loads(raw), dict) and entry["condition"]
        inherited[entry["path"]] = sha256(raw).hexdigest()

    example = review["cases"][0]
    wrong = {
        "morphological_proxy_is_not_movement_observation": {**example, "assessment": "direct_movement_observation"},
        "missing_publication_or_database": {**example, "sources": [unavailable["id"]]},
        "catalogue_scope_does_not_prove_specific_comparison": {
            **example, "role": "multigroup_inventory", "sources": ["AMNIOTE-FIXED-EDITION"]},
    }
    for name, fixture in wrong.items():
        try:
            check_outcome(fixture, available)
        except ValueError:
            continue
        raise AssertionError(f"Invalid interpretation passed: {name}")

    assert review["limits"] == {"g2": "open", "formal_assignments": 0, "node_full_acceptance": False,
                                "automatic_conversion": False, "payload_downloads": 0}
    print(json.dumps({"baseline": commit, "scoped_open_level_two_nodes": proposals,
                      "case_evidence_outcomes": results, "source_receipts": len(available),
                      "documented_unavailable_source": {"id": unavailable["id"], "status": unavailable["status"]},
                      "edition_roles": {"10.6084/m9.figshare.16586228.v4": "Dataset",
                                        "10.6084/m9.figshare.c.3308127.v1": "Collection",
                                        "10.5281/zenodo.3747657": "Software"},
                      "synthetic_cases": len(review["synthetic"]), "pinned_inherited_cases": inherited,
                      "rejected_cases": list(wrong), "limits": review["limits"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
