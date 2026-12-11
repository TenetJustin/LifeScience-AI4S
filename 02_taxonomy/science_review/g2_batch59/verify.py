"""Replay event counts, occurrence reporting, and species trends at fixed scope."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "b0349fca23a58585c837fd567f76f5334196ceea"


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def original(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, context):
    if not condition:
        raise ValueError(context)


def eml_text(root, name):
    node = next(item for item in root.iter() if item.tag.split("}")[-1] == name)
    return " ".join("".join(node.itertext()).split()).lower()


def verify_metadata(case, data):
    event = case["gbif_schema"] == "SAMPLING_EVENT"
    if event:
        eml_key, gbif_key, registry_key = "INBO_EML_PIN", "INBO_GBIF_CATALOG", "INBO_BUTTERFLY_REGISTRY"
        role, licence = "sampling event dataset", "cc-by-nc-4.0"
    else:
        eml_key, gbif_key, registry_key = "NATUURPUNT_EML_PIN", "NATUURPUNT_GBIF_CATALOG", "NATUURPUNT_CITIZEN_REGISTRY"
        role, licence = "species occurrence dataset", "cc0-1.0"
    eml = ElementTree.fromstring(data[eml_key])
    gbif = json.loads(data[gbif_key])
    doi_record = json.loads(data[registry_key])["data"]["attributes"]
    check(gbif["doi"] == doi_record["doi"] == case["doi"], case["id"])
    check(gbif["type"] == case["gbif_schema"] and gbif["version"] == case["version"], case["id"])
    check(eml.attrib["packageId"] == f"{gbif['key']}/v{case['version']}", case["id"])
    check(gbif["pubDate"][:10] == eml_text(eml, "pubDate") == case["publication_date"], case["id"])
    check(doi_record["rightsList"][0]["rightsIdentifier"] == licence, "formal registry licence")
    description = gbif["description"].lower()
    check(role in description, "published resource role")
    if event:
        check(all(term in description for term in ("eventid", "occurrenceid", "number of recorded individuals", "status (present/absent)")),
              "event count and status evidence")
        check("attribution non commercial" in eml_text(eml, "intellectualRights") and
              "creativecommons.org/licenses/by-nc/4.0" in gbif["license"] and
              "creative commons zero waiver" in description, "formal terms differ from narrative")
    else:
        check("cc0 1.0" in eml_text(eml, "intellectualRights") and
              "creativecommons.org/publicdomain/zero/1.0" in gbif["license"], "separate occurrence licence")
        check(b"butterfly observations by volunteers" in data["ZOOKEYS_DISTRIBUTION"], "publisher occurrence contrast")
        check(b'content="2016/04/27"' in data["ZOOKEYS_DISTRIBUTION"] and
              json.loads(data["ZOOKEYS_DISTRIBUTION_CROSSREF"])["message"]["published"]["date-parts"] == [[2016, 3, 27]],
              "paper dates remain separately recorded")


def verify_sources(record, review, cache):
    receipts = {source["id"]: source for source in record["sources"]}
    check(len(receipts) == len(record["sources"]) == 8, "eight distinct metadata endpoints")
    check(record["blocked_public_rendering"]["http_status"] == 403 and record["science_payloads_fetched"] == 0,
          "registry is fallback, no scientific payloads")
    check(record["related_article_date_discrepancy"]["not_used_for_data_date"], "article not dataset date")
    data = {}
    for key, receipt in receipts.items():
        check(receipt["http_status"] == 200 and receipt["response_bytes"] > 0 and
              len(bytes.fromhex(receipt["sha256"])) == 32, key)
        check(not receipt["response_committed"] and not receipt["science_records_loaded"], key)
        if cache:
            body = (cache / f"{key}.raw").read_bytes()
            check(len(body) == receipt["response_bytes"] and hashlib.sha256(body).hexdigest() == receipt["sha256"], key)
            data[key] = body
    for case in review["matched_cases"]:
        if cache:
            verify_metadata(case, data)
        check({receipts[key]["doi"] for key in case["source_ids"]} <= {case["doi"], "10.3897/zookeys.585.8019"}, case["id"])
    return receipts


def verify_fixed_review(review):
    for filename, digest in review["pinned_files"].items():
        check(hashlib.sha256(original(filename)).hexdigest() == digest, filename)
    dreq, = (entry for entry in map(json.loads, original(review["source_registry"]).splitlines())
             if entry["demand_id"] == "DREQ-0234")
    check({key: dreq[key] for key in review["registry_as_found"]} == review["registry_as_found"], "original DREQ preserved")
    check(dreq["admission"] == "candidate_only" and dreq["independent_scientific_acceptance"] == "pending", "pending type")
    previous = json.loads(original(review["admission_review_baseline"]))
    check(previous["conditional_paths"] == ["A06.03.02", "E02.02.01.02"], "existing proposed path")
    roles = {str(row["row"]): row for row in map(json.loads, original(review["mapping_registry"]).splitlines())}
    for row, fields in review["protected_mappings"].items():
        check({key: roles[row][key] for key in fields} == fields, row)
        check(fields["proposed_relation"] == "conditional_same_scope" and
              fields["usable_for_automatic_conversion"] is fields["exact_match_authorized"] is False, row)
    trend = review["historical_population_trend_comparator"]
    earlier_cases = json.loads(original(trend["source"]))["scientific_scope_assessments"]
    check(any(case["id"] == trend["case"] and case["scope_role"] == "species_specific_population_trend_estimates"
              for case in earlier_cases), "actual species trend comparator")
    check(trend["candidate_primary"] == [roles["89"]["a"], roles["89"]["e"]], "trend siblings")


def classify(row):
    status = row["stated_status"]
    if row["role"] == "event_counts":
        if not row["event_identity"]:
            return "hold_event_identity", "unknown"
        if status == "present":
            return "candidate_event_observed_count", "present_as_recorded"
        if status == "explicit_nondetection":
            return "candidate_event_explicit_status", "nondetection_as_recorded"
        return "candidate_event_unknown_status", "unknown"
    return {
        "occurrence": ("review_occurrence_distribution", "present_as_recorded"),
        "species_trends": ("review_separate_population_trends", "unknown"),
        "matrix": ("hold_comparable_matrix", "unknown"),
        "unverified_interaction": ("hold_interaction_evidence", "unknown"),
    }[row["role"]]


def run(cache):
    review = read("review.json")
    source_record = read("source_receipts.json")
    check(review["baseline"] == source_record["baseline"] == BASELINE and review["g2"] == "open", "pinned open baseline")
    verify_fixed_review(review)
    verify_sources(source_record, review, cache)
    event, occurrence = review["matched_cases"]
    check(event["gbif_schema"] == "SAMPLING_EVENT" and event["candidate_primary"] == ["A06.03.02", "E02.02.01.02"],
          "conditional assemblage sub-scope")
    check(occurrence["gbif_schema"] == "OCCURRENCE" and occurrence["candidate_primary"] == ["A06.03.03", "E02.02.01.03"],
          "occurrence near sibling")
    condition = review["row90_clarification"]
    check(condition["status"] == "research_note_only" and not condition["did_apply"] and not condition["automatic_conversion"],
          "scope precision only")
    cases = {}
    for row in review["table_status_examples"]:
        route, status = classify(row)
        check(route == row["expected"] and status == row["presence_state"] and row["id"] not in cases, row["id"])
        cases[row["id"]] = {"route": route, "presence_state": status}
    no_changes = ("candidate_field_changes", "formal_type_admissions", "formal_mapping_changes",
                  "science_payloads_fetched", "formal_gate_approval")
    check(not any(review[key] for key in no_changes), "no validation shortcut")
    return {"result": "passed_event_count_occurrence_and_population_peer_boundary_replay",
            "baseline": BASELINE, "dreq": "DREQ-0234", "official_metadata_endpoints": len(source_record["sources"]),
            "matched_fixed_records": {case["doi"]: case["version"] for case in review["matched_cases"]},
            "publication_comparable_matrix_verified": False, "row90_candidate_condition_unchanged": True,
            "resource_rights_conflict_recorded": True, "synthetic_fixtures": cases, "formal_type_admissions": 0, "g2": "open"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="check original metadata response bytes")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
