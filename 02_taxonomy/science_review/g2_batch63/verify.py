"""Verify natural phenophase observations at known issue and documentation levels."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "0bc80a715e31709b5e26daa6e50b83fb62ab3d00"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_baseline(review):
    registry = (json.loads(line) for line in git(review["dreq_registry"]).splitlines())
    demand, = (entry for entry in registry if entry["demand_id"] == "DREQ-0190")
    preserved = review["preserved_dreq_fields"]
    require({field: demand[field] for field in preserved} == preserved, "original demand")
    require(demand["admission"] == "candidate_only" and demand["independent_scientific_acceptance"] == "pending",
            "scientific and admission state")
    mappings = (json.loads(line) for line in git(review["mapping_registry"]).splitlines())
    row, = (entry for entry in mappings if entry["row"] == 52)
    require({key: row[key] for key in review["row52_original"]} == review["row52_original"], "row 52 unchanged")
    require(row["proposed_relation"] == "broader_than_candidate" and
            row["usable_for_automatic_conversion"] is row["exact_match_authorized"] is False, "direction and guards")
    require(review["conditional_paths_only"] == [row["a"], row["e"]], "preserved candidate pathways")
    for filename, digest in review["pinned_baseline_documents"].items():
        require(hashlib.sha256(git(filename)).hexdigest() == digest, filename)


def one_abstract(attributes):
    description, = (part["description"] for part in attributes["descriptions"] if part["descriptionType"] == "Abstract")
    return " ".join(re.sub(r"<[^>]*>", " ", unescape(description)).lower().split())


def verify_docs(record, review, data, response_dir):
    case = review["neon_case"]
    product = json.loads(data["NEON_PLANT_API"])["data"]
    deposit = json.loads(data["NEON_PHENO_2026"])["data"]["attributes"]
    require(product["productCode"] == case["code"] and deposit["doi"] == case["doi"] and
            deposit["version"] == case["release"] == "RELEASE-2026", "fixed NEON release")
    require(any(item["dateType"] == "Issued" and item["date"] == case["issued_date_registry"]
                for item in deposit["dates"]), "registered issue date")
    require(any(item["release"] == case["release"] and item["generationDate"] == case["generation_at_publisher_utc"]
                for item in product["releases"]), "publisher generation timestamp")
    require("reproductive phenophases" in one_abstract(deposit) and
            "per phenophase per individual or patch, for each day observed." in one_abstract(deposit),
            "published unit and scientific content")
    require(not deposit["relatedIdentifiers"] and not case["guides"]["exact_release_guide_binding_verified"],
            "publication records do not bind the guide edition")
    for anchor in record["guide_anchors"]:
        page = str(anchor["page"])
        p = response_dir / f"{anchor['source']}.raw"
        safe_page = subprocess.check_output(["pdftotext", "-layout", "-f", page, "-l", page, str(p), "-"], encoding="utf8")
        require(anchor["phrase"] in " ".join(safe_page.split()), f"{anchor['source']} page {page}")
    deposited = json.loads(data["REPRODUCTIVE_PHENO_DATACITE"])["data"]["attributes"]
    independent = review["independent_reproductive_case"]
    require(deposited["doi"] == independent["fixed_doi"] and deposited["publicationYear"] == independent["publication_year"]
            and deposited["types"]["resourceTypeGeneral"] == independent["registry_resource_type"], "new registry release")
    require(deposited["version"] is independent["version_label"] is None and independent["exact_issue_date"] is None,
            "no reconstructed edition or day")
    require(any(item["relatedIdentifier"] == independent["concept_doi"] and item["relationType"] == "IsVersionOf"
                for item in deposited["relatedIdentifiers"]), "fixed DOI versus concept DOI")
    abstract = one_abstract(deposited)
    require(all(word in abstract for word in ("flowering", "fruiting", "phenology records")), "specialist source scope")
    conflict = record["secondary_metadata_rights"]
    require(deposited["rightsList"][0]["rightsIdentifier"] == "cc-by-sa-4.0" and
            "non-commercial purposes" in abstract and not conflict["permission_inferred"], "keep rights discrepancy")


def verify_sources(record, review, response_dir):
    sources = {source["id"]: source for source in record["source_records"]}
    require(len(sources) == len(record["source_records"]) == 5, "five official receipts")
    data = {}
    for key, source in sources.items():
        require(source["http_status"] == 200 and source["response_bytes"] > 0 and
                len(bytes.fromhex(source["sha256"])) == 32, key)
        require(not source["publisher_document_committed"] and not source["measurement_payload_loaded"], key)
        if response_dir:
            content = (response_dir / f"{key}.raw").read_bytes()
            require(len(content) == source["response_bytes"] and hashlib.sha256(content).hexdigest() == source["sha256"], key)
            data[key] = content
    require(len(record["guide_anchors"]) == 8 and record["scientific_data_files"] == 0, "documentary only")
    if response_dir:
        verify_docs(record, review, data, response_dir)
    return sources


def classify(case):
    if not case["unit_bound"]:
        return "hold_direct_measurement_unit"
    mode = case["mode"]
    status = case["status"]
    if mode == "visit":
        if status in ("yes", "no"):
            return "direct_status_review"
        if status == "uncertain":
            return "retain_explicit_uncertainty"
        return "missing_unknown"
    return {"unobserved": "unobserved_unknown", "first_positive": "first_observed_only",
            "bracket": "derived_interval_review", "phenometric": "derived_scope_pending"}[mode]


def run(response_dir):
    review = load("review.json")
    record = load("source_receipts.json")
    require(review["baseline"] == record["baseline"] == BASELINE and review["g2"] == "open", "pinned baseline")
    verify_baseline(review)
    sources = verify_sources(record, review, response_dir)
    decision = review["decision"]
    require(decision["limited_work_to_refer_for_independent_review"] ==
            "direct_status_on_observation_day_for_documented_individual_or_patch", "bounded scientific referral")
    require(not any(decision[key] for key in ("formal_scientific_acceptance_changed",
                                              "direct_exact_onset_or_end_scope_referred",
                                              "phenometric_full_coverage_verified",
                                              "release_specific_missing_value_encoding_verified")), "preserve open gaps")
    fixtures = {}
    for case in review["fixtures"]:
        result = classify(case)
        require(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    require(not any(review[key] for key in ("official_type_admissions", "mapping_edits", "taxonomy_edits",
                                             "scientific_data_files", "gate_signed")), "no formal changes")
    return {
        "result": "passed_bounded_dated_phenophase_observation_review",
        "baseline": BASELINE, "dreq": review["dreq_id"], "official_document_receipts": len(sources),
        "fixed_data_dois": [review["neon_case"]["doi"], review["independent_reproductive_case"]["fixed_doi"]],
        "narrow_status_scope_ready_for_independent_review": True,
        "release_specific_value_dictionary_bound": False,
        "exact_onset_peak_end_scope_admitted": False,
        "synthetic_fixtures": fixtures, "formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original documentation bytes and safe PDF text anchors")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
