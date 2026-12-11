"""Review individual counts as event-linked records without inferring a matrix."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASELINE = "99b40298684e2d1bf35ca74f30259591c37f5e72"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPO)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def prose(html):
    return " ".join(re.sub(r"<[^>]+>", " ", unescape(html)).split())


def verify_originals(register, content):
    darwin = content["DARWIN_CORE_TERMS"].decode("utf8")
    terms = register["standard_anchors"]["DARWIN_CORE_TERMS"]
    for term, phrase in terms.items():
        block = darwin.split(f'<span id="{term}">', 1)[1].split('<span id="dwc:', 1)[0]
        check(phrase in prose(block), term)
    gbif = content["GBIF_FORMAL_GUIDE"].decode("utf8")
    for heading, phrase in register["standard_anchors"]["GBIF_FORMAL_GUIDE"].items():
        block = re.split(rf'<h[234] id="{re.escape(heading)}"[^>]*>', gbif, maxsplit=1)[1]
        block = re.split(r'<h[234] id=', block, maxsplit=1)[0]
        check(phrase in prose(block), heading)
    gbif_meta = json.loads(content["GBIF_GUIDE_VERSION"])
    check(gbif_meta["tag_name"] == register["gbif_version"]["tag"] and
          gbif_meta["published_at"] == register["gbif_version"]["published_utc"], "normative version")
    check('id="revnumber">version v2.0,' in gbif, "rendered official version")


def verify_sources(register, response_dir):
    sources = {item["id"]: item for item in register["sources"]}
    check(len(sources) == len(register["sources"]) == 3, "three standards and release responses")
    content = {}
    for key, source in sources.items():
        check(source["http_status"] == 200 and source["response_bytes"] > 0 and
              len(bytes.fromhex(source["sha256"])) == 32, key)
        check(not source["source_response_in_git"] and not source["scientific_data_payload"], key)
        if response_dir:
            blob = (response_dir / f"{key}.raw").read_bytes()
            check(len(blob) == source["response_bytes"] and hashlib.sha256(blob).hexdigest() == source["sha256"], key)
            content[key] = blob
    check(register["darwin_core_version_binding"] is None, "live source captured without inferring edition")
    if response_dir:
        verify_originals(register, content)
    return sources


def verify_snapshot(review):
    nodes = {node["node_id"]: node for node in json.loads(git(review["tree_registry"]))["nodes"]}
    for key, preserved in review["as_found_nodes"].items():
        check({field: nodes[key][field] for field in preserved} == preserved, key)
        check("共存物种组成" in nodes[key]["candidate_definition"], "common node concept")
    maps = {str(row["row"]): row for row in map(json.loads, git(review["mapping_registry"]).splitlines())}
    for row, preserved in review["as_found_mappings"].items():
        check({key: maps[row][key] for key in preserved} == preserved, row)
        check(preserved["usable_for_automatic_conversion"] is preserved["exact_match_authorized"] is False, row)
    check(maps["90"]["proposed_relation"] == "conditional_same_scope", "direct scope is conditional")
    inherited = {}
    for key, source in review["inherited_evidence"].items():
        body = git(source["path"])
        check(hashlib.sha256(body).hexdigest() == source["sha256"], key)
        inherited[key] = json.loads(body)
    candidates = inherited["docket"]["candidates"]
    demand, = (entry for entry in candidates if entry["demand_id"] == "DREQ-0234")
    check(demand["mapping_row"] == 90 and demand["review_eligible_only"], "submission scope not approved")
    cases = inherited["actual_inbo_and_occurrence"]["matched_cases"]
    check(cases[0]["version"] == "1.7" and cases[0]["gbif_schema"] == "SAMPLING_EVENT" and
          "recorded_individual_count" in cases[0]["reported_elements"], "fixed source evidence")
    check(cases[1]["gbif_schema"] == "OCCURRENCE", "occurrence comparator not a common survey event")
    check(not inherited["actual_matrix"]["axis_and_semantics"]["matrix_row_identity_verified"], "published shape only")
    check(not inherited["differential_status"]["official_release"]["exact_schema_bound_to_release"], "release-specific gap")
    return inherited


def classify(case):
    if not case["release_known"]:
        return "hold_release_identity", "hold_direct_count"
    if not case["event_completed"]:
        return "hold_event_completion", "hold_direct_count"
    if not case["event_resolved"]:
        return "hold_event_identity", "hold_direct_count"
    if not case["occurrence_resolved"] or not case["taxon_resolved"]:
        return "hold_record_or_taxon_identity", "hold_direct_count"
    if not case["direct_count_reported"]:
        return "exclude_direct_count_and_row90_basis", "exclude_direct_count"
    if not case["individual_unit_declared"]:
        return "hold_count_unit", "hold_direct_count"
    count = "support_occurrence_individual_count"
    if case["requires_rollup"] and not case["rollup_disjoint_or_defined"]:
        return "hold_event_taxon_rollup", count
    if not case["community_primary_and_frame_verified"]:
        return "exclude_row90_assembly_only", count
    return "support_row90_common_assembly_scope", count


def run(response_dir):
    review = load("review.json")
    register = load("source_receipts.json")
    check(review["baseline"] == register["baseline"] == BASELINE and review["g2"] == "open", "fixed open baseline")
    sources = verify_sources(register, response_dir)
    inherited = verify_snapshot(review)
    decisions = {"support": [], "hold": [], "exclude": []}
    for finding in review["findings"]:
        check(finding["rationale"] and finding["condition"] and
              all(item in sources or item in inherited for item in finding["evidence_refs"]), finding["id"])
        decisions[finding["verdict"]].append(finding["id"])
    check([len(decisions[key]) for key in decisions] == [4, 4, 3], "support, hold, and exclude all reviewed")
    fixtures = {}
    for case in review["synthetic_fixtures"]:
        route, count = classify(case)
        check(route == case["expected"] and count == case["count_scope_expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = {"row_or_scope": route, "individual_count": count}
    referral = review["scientific_referral"]
    check(referral["outcome"] == "support_bounded_direct_event_linked_individual_count" and
          not (referral["matrix_admission"] or referral["broader_dreq_split_or_merge_approved"] or
               referral["formal_scientific_acceptance_record_changed"]), "limited direct unit only")
    check(not any(review[key] for key in ("candidate_changes", "admission_changes", "mapping_changes",
                                          "scientific_payloads_fetched", "gate_signed")), "no live changes")
    return {
        "result": "passed_independent_bounded_event_linked_individual_count_assessment",
        "baseline": BASELINE, "dreq": "DREQ-0234", "mapping_row": 90,
        "official_normative_responses": len(sources), "locked_prior_evidence": len(inherited),
        "scientific_reviewer_dispositions": decisions,
        "scientifically_separable_from_cross_event_matrix": True,
        "row90_conditional_common_assemblage_scope_supported": True,
        "release_specific_matrix_and_missingness_verified": False,
        "fixtures": fixtures, "formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original standard responses and definition anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
