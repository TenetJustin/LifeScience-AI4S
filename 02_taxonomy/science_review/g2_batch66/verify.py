"""Check version-specific metadata without reading butterfly event or occurrence rows."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "259425eca2ebca0a92549eccad01e071161d861f"
DICTIONARY_TAGS = {"dataTable", "attributeList", "attribute", "enumeratedDomain"}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def git(name):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{name}"], cwd=REPOSITORY)


def require(check, detail):
    if not check:
        raise ValueError(detail)


def element_name(element):
    return element.tag.rsplit("}", 1)[-1]


def element_text(root, name):
    item = next(element for element in root.iter() if element_name(element) == name)
    return " ".join("".join(item.itertext()).split())


def verify_originals(review, record, content):
    subject = review["subject"]
    dictionary = review["direct_dictionary_assessment"]
    original = ElementTree.fromstring(content["INBO_RELEASE_EML"])
    projection = ElementTree.fromstring(content["GBIF_DATASET_DOCUMENT"])
    require(original.attrib["packageId"] == subject["frozen_eml_package_id"] and
            element_text(original, "pubDate") == subject["date"], "frozen publisher metadata")
    require(projection.attrib["packageId"] == dictionary["registry_document_package_id"] != original.attrib["packageId"],
            "separate registry projection package identity")
    require(all(not any(element_name(element) in DICTIONARY_TAGS for element in tree.iter())
                for tree in (original, projection)), "no attribute dictionary in tested EML responses")
    abstract = element_text(original, "abstract").lower()
    require(all(phrase in abstract for phrase in ("eventid", "occurrenceid", "the number of recorded individuals",
                                                 "status (present/absent)")), "publisher's count and observation declaration")
    require("the dataset covers 51 species" in element_text(original, "generalTaxonomicCoverage").lower(),
            "dataset coverage, not event target list")
    ranks = {item.text.strip().lower() for item in original.iter("taxonRankName")}
    require(ranks == {"kingdom", "phylum", "class", "order"}, "finest structured taxonomy rank in coverage is order")
    require("counted with different intensities" in element_text(original, "purpose").lower(), "heterogeneous observation effort")
    metadata = json.loads(content["GBIF_DATASET_METADATA_LIST"])
    require([item["type"] for item in metadata] == dictionary["registry_metadata_list_types"] == ["EML"],
            "one official listed metadata document type")
    registry = json.loads(content["GBIF_DATASET_REGISTRY"])
    require(registry["type"] == subject["schema"] and registry["version"] == subject["fixed_publisher_version"] and
            registry["doi"] == subject["doi"], "fixed registry metadata")
    web = content["INBO_RELEASE_WEB"].decode("utf8")
    require("Version 1.7" in web and subject["doi"] in web, "fixed publisher page")
    require(json.loads(content["INBO_GITHUB_TAGS"]) == dictionary["github_public_tags_returned"] == [],
            "observed tag list, no inference about unlisted documents")
    historical = json.loads(content["INBO_REPORT_CROSSREF"])["message"]
    require(historical["DOI"] == "10.21436/inbor.1834447" and historical["published"]["date-parts"] == [[2020]] and
            b"10.21436/inbor.1834447" in content["INBO_RELEASE_EML"], "older report citation remains contextual")
    require(hashlib.sha256(content["INBO_RELEASE_EML"]).hexdigest() == record["versioned_inbo_eml_sha256_matches_prior"],
            "frozen response matches before")


def verify_sources(review, record, response_dir):
    sources = {item["id"]: item for item in record["source_records"]}
    require(len(sources) == len(record["source_records"]) == 7, "seven documented metadata responses")
    payload = {}
    for key, receipt in sources.items():
        require(receipt["http_status"] == 200 and receipt["response_bytes"] > 0 and
                len(bytes.fromhex(receipt["response_sha256"])) == 32, key)
        require(not receipt["response_committed"] and not receipt["scientific_data_loaded"], key)
        if response_dir:
            body = (response_dir / f"{key}.raw").read_bytes()
            require(len(body) == receipt["response_bytes"] and hashlib.sha256(body).hexdigest() == receipt["response_sha256"], key)
            payload[key] = body
    require([item["http_status"] for item in record["blocked_requests"]] == [404, 403, 404], "actual access observations")
    require(sources["INBO_RELEASE_EML"]["response_sha256"] == record["versioned_inbo_eml_sha256_matches_prior"],
            "prior frozen metadata and receipt match")
    if response_dir:
        verify_originals(review, record, payload)
    return len(sources)


def verify_history(review):
    for path, digest in review["pinned_prior"].items():
        require(hashlib.sha256(git(path)).hexdigest() == digest, path)
    mappings = map(json.loads, git(review["mapping_registry"]).splitlines())
    row, = (item for item in mappings if item["row"] == 90)
    require({key: row[key] for key in review["row90_as_found"]} == review["row90_as_found"], "current row stays unchanged")
    require(row["proposed_relation"] == "conditional_same_scope" and
            row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False, "scope conditional")


def classify(case):
    if not case["pinned"]:
        return "hold_release_binding"
    if not case["executed"]:
        return "hold_event_execution" if case["per_event_frame"] else "hold_execution_and_frame"
    if not case["per_event_frame"]:
        return "hold_common_frame"
    if not case["count_description"]:
        return "hold_count_or_status"
    if not case["missing_policy"]:
        return "positive_count_scope_only"
    return "direct_count_and_missing_policy_ready_for_review"


def run(response_dir):
    review = read("review.json")
    record = read("source_receipts.json")
    require(review["baseline"] == record["baseline"] == BASELINE and review["g2"] == "open", "fixed open baseline")
    verify_history(review)
    source_count = verify_sources(review, record, response_dir)
    decision = review["scientific_decision"]
    require(decision["positive_event_linked_count_scope_remains_supported"] and
            not decision["actual_release_has_concurrent_three_criteria_evidence"], "published scope and missing proof")
    require(not (decision["all_event_count_scope_as_verified_data_type"] or decision["release_specific_absence_inferred"]),
            "preserve blocked release-specific semantics")
    fixtures = {}
    for case in review["fixtures"]:
        result = classify(case)
        require(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    require(not any(review[key] for key in ("formal_type_admissions", "candidate_field_edits",
                                             "mapping_edits", "scientific_payloads_fetched", "gate_signed")),
            "no live release inference or admission")
    return {
        "result": "passed_inbo_v17_public_documentation_boundary_replay",
        "baseline": BASELINE, "dreq": "DREQ-0234",
        "source_responses": source_count, "versioned_publisher_eml_matches_prior": True,
        "confirmed_release_occurrence_counts_and_states": True,
        "release_specific_field_dictionary_verified": False,
        "simultaneous_event_execution_and_multitaxon_frame_verified": False,
        "unknown_missingness_not_converted_to_absence": True,
        "synthetic_fixtures": fixtures, "formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original public metadata bytes")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
