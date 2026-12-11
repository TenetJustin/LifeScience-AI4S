"""Reproduce the recorded, bounded scope review offline."""

import gzip
import hashlib
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
BASELINE = REVIEW["baseline"]


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def document(path):
    return json.loads(fixed(path))


def decide(fixture):
    if not fixture["identified"]:
        return "pending_identity"
    if fixture["role"] in {"unspecified", "mixed_unresolved"}:
        return "pending_scientific_object"
    return {
        "biotic_community": "bounded_freshwater_community_status",
        "resource_ratio": "resource_accounting",
    }.get(fixture["role"], "context_or_other_subject")


def main():
    source_hashes = {}
    for key, receipt in RECEIPTS.items():
        assert receipt["http_status"] == 200 and receipt["bytes"] > 0
        assert receipt["effective_url"] == receipt["url"] and receipt["url"].startswith("https://")
        assert datetime.fromisoformat(receipt["retrieved_at"]).strftime("%z") == "+0800"
        assert re.fullmatch(r"[0-9a-f]{64}", receipt["sha256"])
        source_hashes[key] = receipt["sha256"]

    standard = RECEIPTS["anzsrc"]["anchors"]
    assert standard["field_code"] == "310304" and standard["field_label"] == "Freshwater ecology"
    assert standard["group_code"] == "3103"
    assert "other than its environmental applications" in standard["group_definition"]
    assert "24 October 2025" in standard["release"]
    entries = document("07_evidence/evidence_registry.json")["evidence"]
    original = next(entry for entry in entries if entry["id"] == "ANZSRC-FOR-XLSX")
    assert source_hashes["anzsrc"] == original["source_sha256"]
    matches = gzip.decompress(fixed("01_research/classification_standards/normalized/nodes.jsonl.gz")).splitlines()
    authority = json.loads(matches[137])
    assert authority["id"] == REVIEW["authority"]["id"] and authority["source_code"] == standard["field_code"]
    assert authority["label"] == standard["field_label"] and authority["version"] == "ANZSRC 2020 / 2025-10-24"

    report = RECEIPTS["epa_report"]["anchors"]
    findings = RECEIPTS["epa_findings"]["anchors"]
    catalog = RECEIPTS["epa_catalog"]["anchors"]
    assert report["citation"] == "EPA 841-R-24-006" and report["title_confirmed"]
    assert (report["survey_year"], report["public_citation_year"]) == (2022, 2024)
    assert report["benthic_and_habitat_roles"] and findings["public_findings_distinguish_habitat_and_benthos"]
    assert findings["visible_title_current"] and catalog["visible_title_current"] and findings["links_report"]
    assert findings["head_description_has_2017"] and catalog["head_description_has_2017"]
    previous = fixed("02_taxonomy/science_review/g2_batch56/README.md").decode()
    assert "EPA 841-R-22-004" in previous and report["citation"] not in previous
    indicator = RECEIPTS["unsd"]["anchors"]
    assert (indicator["series"], indicator["indicator"], indicator["revision"]) == ("ER_H2O_STRESS", "6.4.2", "2024-07-29")
    assert indicator["withdrawal_relative_to_resources"] and indicator["environmental_flow_adjustment"]

    tree = document("02_taxonomy/m1/candidate_nodes.json")
    assert tree["version"] == "m1-draft.1"
    indexed = {node["node_id"]: node for node in tree["nodes"]}
    queries = ("淡水生态", "湖泊生态", "freshwater ecology", "lake ecology")
    names = []
    for node in tree["nodes"]:
        names.extend([node.get("name_zh", ""), node.get("name_en", ""), *node.get("aliases", [])])
    name_matches = [name for name in names if any(query in name.casefold() for query in queries)]
    assert not name_matches
    expected_parents = {
        "A06.03.02": "A06.03", "E02.02.01.02": "E02.02.01",
        "A06.04.02": "A06.04", "E02.03.01.02": "E02.03.01",
        "A08.04.01": "A08.04", "E04.05.01.01": "E04.05.01",
    }
    assert set(expected_parents) == {node for group in REVIEW["candidate_paths"].values() for node in group}
    for node_id, parent in expected_parents.items():
        assert indexed[node_id]["parent_id"] == parent and node_id in indexed[parent]["child_ids"]
    for node_id in REVIEW["candidate_paths"]["direct_community_results"]:
        node = indexed[node_id]
        assert "共存物种组成" in node["candidate_inclusion"]
        assert any(ref["endpoint"] == "ANZSRC-FOR:3103" for ref in node["authority"])
    for node_id in REVIEW["candidate_paths"]["distinct_abiotic_response_subject"]:
        assert "生物响应" in indexed[node_id]["candidate_inclusion"]
    for node_id in REVIEW["candidate_paths"]["distinct_agricultural_water_subject"]:
        assert "农业生产系统" in indexed[node_id]["candidate_definition"]
    authority_audit = document("02_taxonomy/m1/authority_audit.json")["mappings"]
    assert not any(row["endpoint"] == authority["id"] for row in authority_audit)
    crosswalk = document("02_taxonomy/m1/crosswalk.json")["mappings"][89]
    assert (crosswalk["a_node_id"], crosswalk["e_node_id"]) == tuple(REVIEW["candidate_paths"]["direct_community_results"])
    assert crosswalk["m1_disposition"] == "phase03_conditional_carried"

    cases = REVIEW["fixtures"]
    result = {case["id"]: decide(case) for case in cases}
    assert len(result) == len(cases)
    assert all(result[case["id"]] == case["expected"] for case in cases)
    output = {
        "baseline": BASELINE,
        "candidate_tree_version": tree["version"],
        "source_snapshot_sha256": source_hashes,
        "source_receipts_sha256": hashlib.sha256((HERE / "source_receipts.json").read_bytes()).hexdigest(),
        "artifact_status": "bounded_review_replay_passed",
        "current_candidate_node_count": len(indexed),
        "named_or_alias_dedicated_matches": len(name_matches),
        "exact_authority_field_endpoints": 0,
        "candidate_path_parent_pairs_checked": len(expected_parents),
        "existing_crosswalk_status": crosswalk["m1_disposition"],
        "actual_report_case": report["citation"],
        "normative_indicator_version": indicator["revision"],
        "fixture_decisions": result,
        "approval": REVIEW["formal_approval"],
        "task_status_suggestions": REVIEW["tasks"],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
