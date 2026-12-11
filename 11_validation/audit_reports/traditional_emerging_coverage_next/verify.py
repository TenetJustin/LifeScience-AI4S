import argparse
from datetime import datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def pinned(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path)
    args = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    evidence = json.loads((HERE / "source_receipts.json").read_text())["official_source_receipts"]
    sources = {row["id"]: row for row in evidence}
    assert len(evidence) == len(sources) == 10
    for entry in evidence:
        assert datetime.fromisoformat(entry["retrieved_at_utc"]).utcoffset() is not None
        assert entry["requested_url"].startswith("https://") and entry["version_or_role"]
        if entry["http_status"] == 200:
            assert entry["final_url"].startswith("https://")
            assert re.fullmatch(r"[0-9a-f]{64}", entry["response_sha256"])
            assert entry["response_bytes"] > 0 and entry["anchors"]
            locators = {anchor["locator"] for anchor in entry["anchors"]}
            assert len(locators) == len(entry["anchors"])
        else:
            assert entry["id"] == "USFS-FIA" and entry["http_status"] == 403
            assert not any(key in entry for key in ("response_sha256", "anchors"))

    prior = json.loads(pinned(commit, "02_taxonomy/phase_03/review/coverage.json"))
    tracker = json.loads(pinned(commit, "TASK_TRACKER.json"))
    assert next(row for row in tracker["tasks"] if row["id"] == review["task"])["status"] == "planned"
    original = {row["topic"]: row for row in prior["items"]}
    tree = json.loads(pinned(commit, "02_taxonomy/m1/candidate_nodes.json"))
    assert tree["version"] == review["version"] and tree["g2"] == review["limits"]["g2"] == "open"
    nodes = {row["node_id"]: row for row in tree["nodes"]}
    rules = json.loads(pinned(commit, "02_taxonomy/m1/cross_domain_rules.json"))
    rule_by_id = {rule["id"]: rule for rule in rules["rules"]}
    registered = json.loads(pinned(commit, "07_evidence/evidence_registry.json"))["evidence"]
    m1 = json.loads(pinned(commit, "07_evidence/m1/source_observations.json"))["sources"]
    by_id = {row["id"]: row for row in registered + m1}
    corroborated = set()
    for case in review["cases"]:
        assert original[case["prior_phase03_topic"]]["result"] == case["prior_status"]
        assert set(case["nodes"]) == {"A", "E"}
        assert all(nodes[node]["scheme"] == scheme and nodes[node]["candidate_definition"]
                   for scheme, group in case["nodes"].items() for node in group)
        assert all(key in sources for key in case["source_receipts"])
        assert all(key in by_id for key in case.get("fixed_evidence", []))
        assert case["unresolved"]
        if "boundary_rule" in case:
            assert rule_by_id[case["boundary_rule"]]["scope"]
        if "fixed_review" in case:
            edits = json.loads(pinned(commit, case["fixed_review"]))
            assert edits["status"] == "proposed_not_applied"
            assert any(edit["id"] == "E01.07.03.02" and "自然物候" in edit["after"] for edit in edits["changes"])
        corroborated.update(case["source_receipts"])

    workbook = sources["ABS-FOR-XLSX"]
    assert workbook["response_sha256"] == Path(by_id["ANZSRC-FOR-XLSX"]["path"]).parent.name
    cells = {entry["locator"]: entry["excerpt"] for entry in workbook["anchors"]}
    if args.workbook:
        from openpyxl import load_workbook

        with args.workbook.open("rb") as handle:
            assert sha256(handle.read()).hexdigest() == workbook["response_sha256"]
            handle.seek(0)
            sheets = load_workbook(handle, read_only=True, data_only=True)
            for locator, excerpt in cells.items():
                sheet, address = locator.rsplit("!", 1)
                assert sheets[sheet][address].value == excerpt, locator
            sheets.close()

    assert cells["Table 3!D79"] == "Forest biodiversity"
    assert cells["Table 3!D80"] == "Forest ecosystems"
    assert cells["Table 3!D87"] == "Tree nutrition and physiology"
    assert "4104 Environmental management" in cells["Table 4!E17"]
    assert "4611 Machine learning" in cells["Table 4!E184"]
    assert "specific to a particular application domain" in cells["Table 4!E193"]
    norm_path = "01_research/classification_standards/normalized/nodes.jsonl.gz"
    authority_ids = {"ANZSRC-FOR:3007", "ANZSRC-FOR:4602", "ANZSRC-FOR:4611",
                     "GB-T-13745:1803420", "GB-T-13745:1803430", "GB-T-13745:1803440"}
    authorities = {}
    for line in gzip.decompress(pinned(commit, norm_path)).splitlines():
        row = json.loads(line)
        if row["id"] in authority_ids:
            authorities[row["id"]] = row["label"]
            if len(authorities) == len(authority_ids):
                break
    assert set(authorities) == authority_ids
    for proposal in review["authority_suggestions"]:
        assert proposal["endpoint"] in authorities
        assert proposal["relation"] in {"partial_overlap", "related_method_context"}
        assert set(proposal["source_locators"]) <= set(cells)
        if "prior_broad_endpoint" in proposal:
            assert all(any(old["endpoint"] == proposal["prior_broad_endpoint"] and old["scope"] == "family_context"
                           for old in nodes[node]["authority"]) for node in proposal["nodes"])

    report = {
        "baseline": commit,
        "historical_domain_rows_preserved": len(original),
        "independent_scope_examples": len(review["cases"]),
        "traditional_examples": sum(row["group"] == "traditional" for row in review["cases"]),
        "emerging_examples": sum(row["group"].startswith("emerging") for row in review["cases"]),
        "exact_authority_code_labels": authorities,
        "workbook_anchors": len(cells),
        "official_successful_receipts": sum(sources[key]["http_status"] == 200 for key in corroborated),
        "official_blocked_receipts": sum(sources[key]["http_status"] == 403 for key in corroborated),
        "candidate_authority_suggestions": len(review["authority_suggestions"]),
        "limits": review["limits"],
        "status": "passed_scoped_replay",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
