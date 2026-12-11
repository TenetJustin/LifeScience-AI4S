"""Replay a distinct publisher's versioned route-event count metadata."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(name):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{name}"], cwd=REPOSITORY)


def require(value, detail):
    if not value:
        raise ValueError(detail)


def as_text(root, name):
    node = next(item for item in root.iter() if item.tag.rsplit("}", 1)[-1] == name)
    return " ".join("".join(node.itertext()).split())


def plain(html):
    return " ".join(re.sub(r"<[^>]*>", " ", unescape(html)).split())


def verify_actual_sources(case, receipts, response_contents):
    registry = json.loads(response_contents["NORWEGIAN_BIRD_DOI"])["data"]["attributes"]
    gbif = json.loads(response_contents["NORWEGIAN_BIRD_GBIF"])
    eml = ElementTree.fromstring(response_contents["NORWEGIAN_BIRD_EML"])
    webpage = response_contents["NORWEGIAN_BIRD_PUBLISHER"].decode("utf8")
    public_listing = json.loads(response_contents["NORWEGIAN_GBIF_METADATA_LIST"])
    require(registry["doi"] == gbif["doi"] == case["doi"] and registry["types"]["resourceTypeGeneral"] == "Dataset",
            "independent dataset DOI")
    require(gbif["key"] == case["gbif_uuid"] and gbif["version"] == case["version"] == "1.2" and
            gbif["type"] == case["publication_type"] == "SAMPLING_EVENT", "fixed catalog release")
    require(gbif["pubDate"][:10] == as_text(eml, "pubDate") == case["publisher_date"], "publication date")
    require(eml.attrib["packageId"] == case["versioned_eml_package"] and
            f"Version {case['version']}" in webpage and case["publisher_date"] in webpage, "publisher page and frozen EML")
    require(any(node.tag.rsplit("}", 1)[-1] == "alternateIdentifier" and node.text == case["gbif_uuid"]
                for node in eml.iter()), "publisher package maps to GBIF registry UUID")
    records_block = webpage.split('id="anchor-dataRecords"', 1)[1].split('id="anchor-versions"', 1)[0]
    require("Darwin Core Archive" in plain(records_block) and "extension data table" in plain(records_block),
            "package layout declared without archive")
    for field, anchors in receipts["safe_eml_anchors"].items():
        for anchor in anchors:
            require(anchor in as_text(eml, field), f"{field}: declared metadata anchor")
    require([item["type"] for item in public_listing] == ["EML"], "only EML exposed by metadata listing")
    require(not any(item.tag.rsplit("}", 1)[-1] in {"dataTable", "attributeList", "enumeratedDomain"}
                    for item in eml.iter()), "no separate release dictionary in EML")


def verify_sources(entry, review, response_dir):
    metadata = {source["id"]: source for source in entry["metadata_responses"]}
    require(len(metadata) == len(entry["metadata_responses"]) == 5, "five fixed metadata response receipts")
    observed = {}
    for key, source in metadata.items():
        require(source["status"] == 200 and source["bytes"] > 0 and len(bytes.fromhex(source["sha256"])) == 32, key)
        require(not source["original_response_in_git"] and not source["science_records_or_files_loaded"], key)
        if response_dir:
            blob = (response_dir / f"{key}.raw").read_bytes()
            require(len(blob) == source["bytes"] and hashlib.sha256(blob).hexdigest() == source["sha256"], key)
            observed[key] = blob
    if response_dir:
        verify_actual_sources(review["independent_case"], entry, observed)
    return metadata


def verify_baseline(review):
    inherited = {}
    for path, digest in review["pinned_older_evidence"].items():
        content = git(path)
        require(hashlib.sha256(content).hexdigest() == digest, path)
        inherited[path] = json.loads(content)
    inbo = next(data for name, data in inherited.items() if "g2_batch66" in name)
    require(not inbo["scientific_decision"]["actual_release_has_concurrent_three_criteria_evidence"] and
            inbo["subject"]["doi"] != review["independent_case"]["doi"], "independent case leaves INBO unverified")
    mappings = {str(row["row"]): row for row in map(json.loads, git(review["mapping_registry"]).splitlines())}
    for row, previous in review["protected_mappings"].items():
        require({field: mappings[row][field] for field in previous} == previous, row)
        require(previous["exact_match_authorized"] is previous["usable_for_automatic_conversion"] is False, row)
    require(mappings["90"]["proposed_relation"] == "conditional_same_scope", "conditional shared scope")


def classify(case):
    if not case["release"]:
        return "hold_release_binding"
    if not case["event_unit"]:
        return "hold_event_unit"
    if not case["recorded_quantity"]:
        return "hold_count_semantics"
    if not (case["completed"] and case["event_frame"]):
        return "support_route_unit_hold_review_frame"
    if not case["explicit_missing_policy"]:
        return "support_direct_count_only"
    return "independent_review_bounded_count_and_status"


def run(response_dir):
    review = load("review.json")
    receipts = load("source_receipts.json")
    require(review["baseline"] == receipts["baseline"] == BASELINE and review["g2"] == "open", "pinned baseline")
    verify_baseline(review)
    metadata = verify_sources(receipts, review, response_dir)
    case = review["independent_case"]
    require(case["quantity_field"] == "organismQuantity" and case["not_a_population_estimate"], "bounded observed abundance")
    require(not any(case[key] for key in ("exact_event_execution_field_bound", "exact_per_event_taxonomic_range_bound",
                                         "acceptable_missingness_or_zero_policy_bound", "exact_quantity_type_enumeration_bound")),
            "public evidence limited to release and stated aggregation")
    counts = {key: 0 for key in ("support", "hold", "exclude")}
    for decision in review["condition_verdicts"]:
        require(decision["condition"] and decision["reason"], "written reason")
        counts[decision["result"]] += 1
    require(counts == {"support": 3, "hold": 2, "exclude": 1}, "each bounded decision")
    fixtures = {}
    for case in review["synthetic_fixtures"]:
        result = classify(case)
        require(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    require(not any(review[key] for key in ("formal_type_admissions", "mapping_changes", "candidate_field_changes",
                                             "measurement_payloads_fetched", "formal_gate_signed")) and
            receipts["measurement_payloads_fetched"] == 0, "no formal changes")
    return {
        "result": "passed_independent_fixed_route_event_aggregated_count_evidence_replay",
        "baseline": BASELINE, "dreq": review["dreq_id"], "mapping_row": 90,
        "independent_release": review["independent_case"]["doi"], "release_version": review["independent_case"]["version"],
        "metadata_receipts": len(metadata),
        "fixed_count_and_route_event_description_verified": True,
        "event_execution_and_event_target_frame_verified": False,
        "release_specific_missing_policy_verified": False,
        "condition_counts": counts, "fixtures": fixtures, "formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="check original public metadata responses")
    args = parser.parse_args()
    print(json.dumps(run(args.response_dir), ensure_ascii=False, indent=2))
