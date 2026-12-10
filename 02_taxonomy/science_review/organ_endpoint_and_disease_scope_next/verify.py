"""Replay a bounded clinical evidence comparison for two open second-level nodes."""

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
    "organ_clinical_outcome": "candidate_to_specific_organ_disease",
    "population_association": "candidate_to_population_research",
    "aggregate_or_catalogue": "population_reference_scope",
    "terminology_reference": "term_reference_only",
    "direct_shared_pathology_not_verified": "leave_common_pathology_pending",
}
ROOT_SCOPE = {"A07.04", "E03.01"}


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
            selected, = record["resultList"]["result"]
        elif form == "mesh":
            selected = {"identifier": record["identifier"], "label": record["label"]}
        else:
            raise ValueError(f"Unsupported metadata format: {form}")
        text = json.dumps(selected, ensure_ascii=False)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def sources(cache):
    document = json.loads((HERE / "source_receipts.json").read_text())
    rows = {row["id"]: row for row in document["sources"]}
    assert len(rows) == len(document["sources"]) == 6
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
    assert unavailable["status"] == 503 and unavailable["id"] not in rows and unavailable["substitute"] in rows
    return rows, unavailable


def check_outcome(case, available):
    if (not case["reason"].strip() or EXPECTED[case["role"]] != case["assessment"]
            or not case["sources"] or not set(case["sources"]) <= available.keys()):
        raise ValueError("The documented case cannot support that assessment")
    return case["assessment"]


def field_fragments(drafts, nodes, inventory):
    if set(drafts) != ROOT_SCOPE:
        raise ValueError("Review scope must match the two selected open nodes")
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
    assert nodes["A07.04.04"]["parent_id"] == "A07.04"
    assert nodes["E03.02.01.04"]["parent_id"] == "E03.02.01"
    assert nodes["E03.02.01"]["parent_id"] == "E03.02" and nodes["E03.02"]["parent_id"] == "E03"
    assert nodes["E03.01.01"]["parent_id"] == "E03.01"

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
        "cardiac_predictor_is_not_shared_pathology": {**example, "assessment": "confirmed_shared_mechanism"},
        "missing_publication_or_database": {**example, "sources": [unavailable["id"]]},
        "organ_name_cannot_reclassify_a_population_study": {
            **example, "role": "population_association", "sources": ["POPULATION-JOURNAL-REGISTRY"]},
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
                      "synthetic_cases": len(review["synthetic"]), "pinned_inherited_cases": inherited,
                      "rejected_cases": list(wrong), "limits": review["limits"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
