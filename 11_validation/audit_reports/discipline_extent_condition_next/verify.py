"""Replay the bounded wetland extent/condition review without network access."""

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


def read_json(path):
    return json.loads(fixed(path))


def role(fixture):
    if not fixture["identified"]:
        return "pending_release"
    return {
        "extent_type": "extent_inventory",
        "biotic_condition": "ecological_condition",
        "ecological_landscape_configuration": "landscape_scope_review",
        "community_composition": "community_scope_review",
        "physical_only": "other_or_context",
        "biota_environment_relationship": "environment_response_scope_review",
    }.get(fixture["subject"], "pending_subject")


def main():
    good = {key: receipt for key, receipt in RECEIPTS.items() if receipt["http_status"] == 200}
    blocked = {key: receipt["http_status"] for key, receipt in RECEIPTS.items() if key not in good}
    assert len(good) == 5 and blocked == {"fws_alternate": 404}
    for receipt in RECEIPTS.values():
        assert receipt["url"].startswith("https://")
        assert datetime.fromisoformat(receipt["retrieved_at"]).strftime("%z") == "+0800"
        if receipt["http_status"] == 200:
            assert re.fullmatch(r"[a-f0-9]{64}", receipt["sha256"])
            assert receipt["bytes"] > 0

    fws = good["fws_release"]["anchors"]
    assert fws["publication_date"] == "Mar 22, 2024" and fws["document_type_report"]
    assert fws["fixed_title"] and fws["extent_and_type_change"]
    results = good["epa_2016_results"]["anchors"]
    catalog = good["epa_2016_catalog"]["anchors"]
    findings = good["epa_2016_findings"]["anchors"]
    assert results["fixed_title"] and results["links_findings"] and results["links_catalog"]
    assert catalog["fixed_title"] and catalog["report_lists_biological_and_physical_condition"]
    assert findings["fixed_title"] and findings["vegetation_index_named"] and findings["wetland_area_rated"]
    for batch in (26, 47):
        prior = fixed(f"02_taxonomy/science_review/g2_batch{batch}/README.md").decode()
        assert "national-wetland-condition-assessment-2021-results" in prior
        assert good["epa_2016_results"]["url"] not in prior

    entries = read_json("07_evidence/evidence_registry.json")["evidence"]
    remote = next(entry for entry in entries if entry["id"] == "ANZSRC-FOR-XLSX")
    standard = good["anzsrc"]["anchors"]
    assert remote["source_sha256"] == good["anzsrc"]["sha256"]
    assert (standard["field_id"], standard["field"]) == ("410206", "Landscape ecology")
    assert standard["group_id"] == "4102" and "applications of ecology" in standard["group_definition"]
    lines = gzip.decompress(fixed("01_research/classification_standards/normalized/nodes.jsonl.gz")).splitlines()
    normalized = json.loads(lines[1029])
    assert normalized["id"] == REVIEW["authority"]["id"] and normalized["label"] == standard["field"]
    assert normalized["locator"] == "Table 3 row 1040 / 410206"

    tree = read_json("02_taxonomy/m1/candidate_nodes.json")
    assert tree["version"] == "m1-draft.1"
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    roles = REVIEW["node_roles"]
    expected_axis = {
        "landscape_configuration_change": "地理空间配置",
        "biota_and_environment_relationship": "生物响应",
        "community_structure": "共存物种组成",
    }
    for name, pair in roles.items():
        for node_id in pair:
            node = nodes[node_id]
            assert expected_axis[name] in node["candidate_inclusion"]
            assert node_id in nodes[node["parent_id"]]["child_ids"]
    assert nodes[roles["landscape_configuration_change"][0]]["parent_id"] == nodes[roles["biota_and_environment_relationship"][0]]["parent_id"]
    assert nodes[roles["landscape_configuration_change"][1]]["parent_id"] == nodes[roles["biota_and_environment_relationship"][1]]["parent_id"]
    crosswalk = read_json("02_taxonomy/m1/crosswalk.json")["mappings"][97]
    landscape_pair = (crosswalk["a_node_id"], crosswalk["e_node_id"])
    assert landscape_pair == tuple(roles["landscape_configuration_change"])
    assert crosswalk["m1_disposition"] == "phase03_conditional_carried"
    source_matches = [
        row for row in read_json("02_taxonomy/m1/authority_audit.json")["mappings"]
        if row["endpoint"] == REVIEW["authority"]["id"]
    ]
    assert not source_matches

    fixtures = REVIEW["fixtures"]
    decisions = {case["id"]: role(case) for case in fixtures}
    assert len(decisions) == len(fixtures) and all(decisions[x["id"]] == x["expected"] for x in fixtures)
    assert decisions["extent_and_type"] != decisions["condition_in_area"]
    assert decisions["condition_in_area"] == decisions["condition_as_proportion"]
    print(json.dumps({
        "baseline": BASELINE,
        "status": "bounded_replay_passed",
        "public_report_cases": {case["id"]: case["observed_role"] for case in REVIEW["cases"]},
        "source_receipts_sha256": hashlib.sha256((HERE / "source_receipts.json").read_bytes()).hexdigest(),
        "source_http_success": len(good),
        "source_http_blocked": blocked,
        "valid_candidate_paths_checked": sum(len(pair) for pair in roles.values()),
        "verified_sibling_pairs": 2,
        "crosswalk_status": crosswalk["m1_disposition"],
        "authority_exact_endpoint_matches": len(source_matches),
        "fixture_decisions": decisions,
        "task_suggestions": REVIEW["tasks"],
        "approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
