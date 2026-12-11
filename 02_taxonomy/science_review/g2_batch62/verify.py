"""Replay scoped NEON and GBIF reporting semantics, without reading observation rows."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_anchors(record, response_dir):
    for anchor in record["official_pdf_text_anchors"]:
        page = str(anchor["page"])
        raw = response_dir / f"{anchor['source']}.raw"
        text = subprocess.check_output(["pdftotext", "-layout", "-f", page, "-l", page, str(raw), "-"],
                                       encoding="utf-8")
        line = text.splitlines()[anchor["display_line"] - 1]
        require(anchor["safe_phrase"] in " ".join(line.split()), f"{anchor['source']}/{page}/{anchor['display_line']}")


def verify_original(record, review, bodies, response_dir):
    release = review["official_release"]
    data = json.loads(bodies["NEON_PRODUCT_SCHEMA"])["data"]
    doi = json.loads(bodies["NEON_V2025_DOI_REGISTRY"])["data"]["attributes"]
    require(doi["doi"] == release["doi"] and doi["version"] == release["release"], "published release identity")
    require(data["productCode"] == release["product"], "exact product")
    pinned, = (item for item in data["releases"] if item["release"] == release["release"])
    require(pinned["generationDate"] == release["generation_utc"], "primary release generation")
    require(doi["relatedIdentifiers"] == [] and not release["exact_schema_bound_to_release"], "no historical document binding")
    standard = record["document_version_pins"]["GBIF_SURVEY_GUIDE"]
    guide = bodies["GBIF_SURVEY_GUIDE"].decode("utf-8")
    require(f'<span id="revnumber">version {standard["version"]},</span>' in guide and
            f'<span id="revdate">{standard["date"]}</span>' in guide, "official document version")
    section = guide.split('<h3 id="reporting-absences-or-non-detections">', 1)[1].split("<h3 id=", 1)[0]
    prose = " ".join(re.sub(r"<[^>]*>", " ", unescape(section)).split())
    for anchor in ("Implicit reporting of absences is impossible if taxonomic scope is not fully reported",
                   "dwc:occurrenceStatus as notDetected",
                   "eco:isAbsenceReported = false for all relevant Events because no absences are explicitly reported"):
        require(anchor in prose, anchor)
    tags = json.loads(bodies["GBIF_GUIDE_TAGS"])
    editions = json.loads(bodies["GBIF_GUIDE_RELEASES"])
    require(any(tag["name"] == standard["version"] and tag["commit"]["sha"] == standard["git_commit"] for tag in tags),
            "official tagged standard")
    require(any(item["tag_name"] == standard["version"] and item["published_at"][:10] == standard["date"]
                for item in editions), "standard release date")
    verify_anchors(record, response_dir)


def verify_sources(record, review, response_dir):
    sources = {source["id"]: source for source in record["sources"]}
    require(len(sources) == len(record["sources"]) == 7, "seven official definition and version responses")
    bodies = {}
    for key, receipt in sources.items():
        require(receipt["http_status"] == 200 and receipt["response_bytes"] > 0 and
                len(bytes.fromhex(receipt["response_sha256"])) == 32, key)
        require(not receipt["response_in_git"] and not receipt["science_data_files_loaded"], key)
        if response_dir:
            body = (response_dir / f"{key}.raw").read_bytes()
            require(len(body) == receipt["response_bytes"] and hashlib.sha256(body).hexdigest() == receipt["response_sha256"],
                    key)
            bodies[key] = body
    if response_dir:
        verify_original(record, review, bodies, response_dir)
    return sources


def verify_frozen_scope(review):
    for path, value in review["prior_sha256"].items():
        require(hashlib.sha256(git(path)).hexdigest() == value, path)
    demand, = (item for item in map(json.loads, git(review["registry"]).splitlines())
               if item["demand_id"] == "DREQ-0234")
    require({key: demand[key] for key in review["prior_dreq_state"]} == review["prior_dreq_state"],
            "preserved candidate demand")
    require(demand["admission"] == "candidate_only" and demand["independent_scientific_acceptance"] == "pending",
            "pending status")
    mappings = {str(row["row"]): row for row in map(json.loads, git(review["mapping"]).splitlines())}
    for key, expected in review["mapping_as_found"].items():
        require({field: mappings[key][field] for field in expected} == expected, key)
        require(expected["exact_match_authorized"] is expected["usable_for_automatic_conversion"] is False,
                "conditional relation kept")
    old, new = review["new_product_scope"]
    release = review["official_release"]
    require(old["published"] < release["generation_utc"][:10] < new["published"], "version order")
    require(old["documented_event_join_keys"] == ["eventID"] and
            new["documented_event_join_keys"] == ["eventID", "plotID", "pointID"], "documented join differs")
    require(not old["identifies_product_level_explicit_no_survey_value"] and
            new["identifies_product_level_explicit_no_survey_value"], "product history only")
    require(release["applied_document_version"] is None and not release["exact_schema_bound_to_release"] and
            not review["authoritative_non_detection_policy"]["applied_to_neon2025"], "no retroactive binding")


def classify(case):
    count, status = case["present_count"], case["explicit_status"]
    if case["survey_performed"] is False:
        if status == "present" or (count is not None and count > 0):
            return "conflicting_event_and_observation"
        return "not_surveyed"
    if case["survey_performed"] is None:
        return "survey_status_unknown"
    if status == "notDetected":
        return "explicit_non_detection" if case["full_scope"] else "missing_or_unreported_unknown"
    if count is not None:
        return "positive_count_as_reported" if count > 0 else "zero_measure_pending_semantics"
    if case["full_scope"] and case["published_implicit"]:
        return "scoped_inferred_non_detection"
    return "missing_or_unreported_unknown"


def run(response_dir):
    review = load("review.json")
    record = load("source_receipts.json")
    require(review["baseline"] == record["baseline"] == BASELINE and review["g2"] == "open", "pinned baseline")
    verify_frozen_scope(review)
    sources = verify_sources(record, review, response_dir)
    fixtures = {}
    for case in review["fixtures"]:
        decision = classify(case)
        require(decision == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = decision
    no_changes = ("formal_admissions", "candidate_field_edits", "mapping_edits", "science_payloads_fetched", "gate_signed")
    require(not any(review[key] for key in no_changes) and record["science_payloads_fetched"] == 0, "no live classification")
    return {
        "result": "passed_source_defined_survey_status_and_scoped_detection_distinction",
        "baseline": BASELINE, "dreq_id": review["dreq_id"],
        "official_metadata_or_guide_responses": len(sources),
        "historical_documented_join": review["new_product_scope"][0]["documented_event_join_keys"],
        "later_documented_join": review["new_product_scope"][1]["documented_event_join_keys"],
        "release_2025_field_dictionary_verified": False,
        "release_2025_per_taxon_nondetection_policy_verified": False,
        "synthetic_tests": fixtures, "science_payloads_fetched": 0, "formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify raw documentation bytes and safe PDF text locators")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
