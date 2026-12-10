"""Review draft auxiliary and comparative-biology scope using bounded evidence."""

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
TREE = "02_taxonomy/m1/candidate_nodes.json"
EARLIER = "02_taxonomy/science_review/proposal_scope.json"
FIELDS = {"candidate_inclusion", "candidate_exclusion"}


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def auxiliary_case(known_version, domains, irreducible):
    if not known_version or not domains:
        return "pending"
    if len(domains) == 1:
        return "single_domain"
    if irreducible is None:
        return "pending"
    return "auxiliary_candidate" if irreducible else "separate_components_review"


def candidate_fields(proposals, nodes, older):
    if set(proposals) != {"A00", "E00", "A05"}:
        raise ValueError("Candidate edit exceeds the scoped review")
    result = {}
    for key, fields in proposals.items():
        node = nodes[key]
        if set(fields) != FIELDS or not all(isinstance(text, str) and text.strip() for text in fields.values()):
            raise ValueError("Candidate inclusion and exclusion are required")
        if node["candidate_definition"] != node["candidate_exclusion"]:
            raise ValueError("Stale original duplicate-field diagnosis")
        if len({*fields.values(), node["candidate_definition"]}) != 3:
            raise ValueError("The proposed scope still repeats a definition or exclusion")
        result[key] = {}
        for field in sorted(fields):
            assert older[key]["previous"][field] == node[field]
            result[key][field] = {"before": node[field], "earlier_unadopted": older[key]["proposed"][field],
                                  "candidate": fields[field]}
    return result


def source_metadata(receipts, cache):
    result = {row["id"]: row for row in receipts}
    assert len(result) == len(receipts) == 4
    for key, entry in result.items():
        assert entry["status"] == 200 and entry["response_bytes"] > 0
        assert datetime.fromisoformat(entry["retrieved_at_utc"]).utcoffset() is not None
        assert re.fullmatch(r"[0-9a-f]{64}", entry["response_sha256"])
        if cache is None:
            continue
        raw = (cache / key).read_bytes()
        assert len(raw) == entry["response_bytes"] and sha256(raw).hexdigest() == entry["response_sha256"]
        if "excerpt" in entry:
            plain = " ".join(unescape(re.sub(r"<[^>]+>", " ", raw.decode(errors="replace"))).split())
            assert entry["excerpt"] in plain
        else:
            metadata = json.loads(raw)["data"]["attributes"]
            info = entry["extracted"]
            assert info["doi"] == metadata["doi"] and info["title"] == metadata["titles"][0]["title"]
            assert info["version_field"] == metadata.get("version")
            assert info["type"] == metadata["types"]["resourceTypeGeneral"]
            assert info["version_relations"] == [r["relatedIdentifier"] for r in metadata["relatedIdentifiers"]
                                                 if r["relationType"] == "IsVersionOf"]

    assert result["IPBES-NEXUS-FIXED"]["extracted"]["version_relations"] == ["10.5281/zenodo.13850289"]
    assert result["IPBES-NEXUS-FIXED"]["extracted"]["type"] == "Report"
    assert result["HF003-FIXED"]["extracted"]["version_field"] is None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    raw_tree = json.loads(pinned(commit, TREE))
    assert raw_tree["version"] == review["candidate_version"] and raw_tree["g2"] == review["limits"]["g2"] == "open"
    nodes = {row["node_id"]: row for row in raw_tree["nodes"]}
    older = {row["node_id"]: row for row in json.loads(pinned(commit, EARLIER))["nodes"]}
    edits = candidate_fields(review["nodes"], nodes, older)
    for key in edits:
        assert nodes[key]["parent_id"] == f"{nodes[key]['scheme']}-ROOT"
    for key in ("A00.01", "E00.01", "A05.01", "A05.02", "A05.03"):
        assert nodes[key]["parent_id"] == key.split(".")[0]

    receipts = json.loads((HERE / "source_receipts.json").read_text())["sources"]
    sources = source_metadata(receipts, options.source_cache)
    assert set(sources) == {row["id"] for row in review["actual_sources"]}
    preserved = {path: json.loads(pinned(commit, path)) for path in review["historical_replays"]}
    assert all(item["g2"] == "open" for item in preserved.values())
    assert list(preserved.values())[1]["empirically_qualified_mapping_cases"] == 0

    cases = {}
    for row in review["fixtures"]:
        keys = row["tracks"]
        assert set(keys) == {"A", "E"}
        calculated = {}
        for track, domains in keys.items():
            for domain in set(domains):
                assert nodes[domain]["parent_id"] == f"{track}-ROOT" and domain != f"{track}00"
            calculated[track] = auxiliary_case(row["edition_fixed"], set(domains), row["cannot_reconstruct_purpose"])
        assert calculated == row["expected"] and row["id"] not in cases
        cases[row["id"]] = calculated
    assert len(cases) == 7 and cases["a_partitions_differ_from_e"]["E"] == "single_domain"
    assert auxiliary_case(True, {"A05", "A05"}, True) == "single_domain"

    for row in review["botany_controls"]:
        a_path, e_path = row["a_candidate"], row["e_candidate_path"]
        if row["role"] == "aggregate_spatial_proxy":
            assert a_path is e_path is None
        else:
            assert a_path == "A05" and nodes[e_path]["scheme"] == "E"
    assert len(review["botany_controls"]) == 4
    controls = {
        "identical_scope_fields": {**review["nodes"], "A00": {
            **review["nodes"]["A00"], "candidate_exclusion": review["nodes"]["A00"]["candidate_inclusion"]}},
        "blank_exclusion": {**review["nodes"], "A05": {**review["nodes"]["A05"], "candidate_exclusion": " "}},
        "wrong_level": {**review["nodes"], "A05.01": review["nodes"]["A05"]},
    }
    for label, probe in controls.items():
        try:
            candidate_fields(probe, nodes, older)
        except ValueError:
            continue
        raise AssertionError(f"Invalid scope was accepted: {label}")

    preview = {"baseline": commit, "status": "research_preview", "candidate_fields": edits,
               "synthetic_auxiliary_cases": cases, "botany_controls": review["botany_controls"],
               "limits": review["limits"]}
    result = {"baseline": commit, "review_candidate_nodes": sorted(edits), "proposed_fields": sum(map(len, edits.values())),
              "official_pages_checked": len(sources), "earlier_replays_bound": len(preserved),
              "auxiliary_rule_fixture_count": len(cases), "botany_scope_fixture_count": len(review["botany_controls"]),
              "rejected_scope_fixtures": list(controls), "limits": review["limits"]}
    print(json.dumps(preview if options.preview else result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
