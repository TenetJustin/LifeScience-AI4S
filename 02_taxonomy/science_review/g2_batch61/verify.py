"""Check that article pooling describes the analysis, not the workbook rows."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4"
ARTICLE = "10.1111/btp.12421"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def require(value, context):
    if not value:
        raise ValueError(context)


def verify_text_anchor(anchor, cache):
    page = str(anchor["pdf_page"])
    publication = cache / f"{anchor['source']}.raw"
    text = subprocess.check_output(["pdftotext", "-layout", "-f", page, "-l", page, str(publication), "-"], encoding="utf-8")
    prefix = re.compile(rf"^\s*{anchor['manuscript_line']}\s+")
    lines = [prefix.sub("", line) for line in text.splitlines() if prefix.search(line)]
    require(len(lines) == 1 and anchor["safe_phrase"] in " ".join(lines[0].lower().split()),
            f"PDF page {page}, author line {anchor['manuscript_line']}")


def verify_source_receipts(record, cache):
    sources = {item["id"]: item for item in record["sources"]}
    require(len(sources) == len(record["sources"]) == 6, "six metadata/discovery/author-document receipts")
    require(record["version_attribution"]["institutional_label"] == "Accepted Version" and
            record["version_attribution"]["discovery_service_label"] == "submittedVersion" and
            record["version_attribution"]["used_label_from"] == "hosting institution", "repository governs document label")
    bodies = {}
    for key, source in sources.items():
        require(source["status"] == 200 and source["response_bytes"] > 0 and
                len(bytes.fromhex(source["response_sha256"])) == 32, key)
        require(not source["response_committed"] and not source["scientific_data_payload"], key)
        if cache:
            body = (cache / f"{key}.raw").read_bytes()
            require(len(body) == source["response_bytes"] and hashlib.sha256(body).hexdigest() == source["response_sha256"],
                    key)
            if key != "WHITEROSE_AUTHOR_TEXT":
                bodies[key] = body
    require([(x["pdf_page"], x["manuscript_line"]) for x in record["text_anchors"]] == [(7, 6), (8, 24)],
            "precise safe statistical anchors")
    require(all(item["status"] == "HTTP 403" for item in record["obstacles"]), "publisher version access")
    if cache:
        dryad = json.loads(bodies["DRYAD_PINNED_META"])
        require(dryad["versionNumber"] == 1 and dryad["publicationDate"] == "2016-09-27", "fixed Dryad release")
        require("Species abundance matrix and associated environmental variables." in dryad["usageNotes"],
                "publisher usage notes describe the file")
        require(ARTICLE.encode() in bodies["WHITEROSE_RECORD"] and b"Accepted Version" in bodies["WHITEROSE_RECORD"],
                "institutional record confirms article DOI and accepted status")
        discovery = json.loads(bodies["OPENALEX_DOI"])
        require(any(item["version"] == "submittedVersion" and "129734" in item["landing_page_url"]
                    for item in discovery["locations"] if item.get("landing_page_url")), "discovery service version conflict")
        for anchor in record["text_anchors"]:
            verify_text_anchor(anchor, cache)
    return len(sources)


def verify_fixed(review):
    for path, digest in review["fixed_inputs"].items():
        require(hashlib.sha256(git(path)).hexdigest() == digest, path)
    old_report = next(path for path in review["fixed_inputs"] if path.endswith("verification.json"))
    old = json.loads(git(old_report))
    require(old["identified_published_matrix_component"] == review["asset"]["component_doi"] and
            not old["cross_event_matrix_comparability_verified"], "previous publication-only verification")
    mappings = {str(row["row"]): row for row in map(json.loads, git(review["mapping_registry"]).splitlines())}
    for key, fields in review["protected_mappings"].items():
        require({field: mappings[key][field] for field in fields} == fields, key)
        require(fields["exact_match_authorized"] is fields["usable_for_automatic_conversion"] is False, key)


def classify(case):
    if not case["file_row_binding"]:
        if case["study_pooling"]:
            return "study_granularity_verified_matrix_rows_pending"
        return "published_output_only"
    if not (case["denominator"] and case["missing_semantics"]):
        return "matrix_units_verified_comparability_pending"
    return "ready_for_independent_comparability_review"


def run(cache):
    review = load("review.json")
    sources = load("source_receipts.json")
    require(BASELINE == review["baseline"] == sources["baseline"] and review["g2"] == "open", "pinned baseline")
    verify_fixed(review)
    source_count = verify_source_receipts(sources, cache)
    study = review["article_statistical_scope"]
    matrix = review["published_matrix_scope"]
    require(study["article_aggregation_supported"] and study["analysis_does_not_identify_file_rows"] and
            not study["single_transect_as_analysis_unit_supported"], "study is an analytical aggregate")
    require(not matrix["matrix_rows_linked_to_article_analysis_unit"] and not matrix["positional_key_named_in_usage_notes"] and
            not matrix["matrix_comparison_denominator_verified"] and not matrix["matrix_null_and_zero_semantics_verified"],
            "workbook audit remains unknown")
    fixtures = {}
    for case in review["validation_examples"]:
        result = classify(case)
        require(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    require(not any(review[key] for key in ("formal_scientific_signoff", "formal_type_admissions",
                                             "mapping_edits", "scientific_payloads_fetched")) and
            sources["scientific_payloads_fetched"] == 0, "formal and actual data scope held")
    return {
        "result": "passed_published_analysis_pooling_unit_distinguished_from_workbook_row_identity",
        "baseline": BASELINE, "dreq_id": review["dreq_id"],
        "official_and_discovery_metadata_receipts": source_count,
        "accepted_manuscript_statistical_anchors": len(sources["text_anchors"]),
        "study_plot_pooling_confirmed": True,
        "study_survey_round_model_role_confirmed": True,
        "matrix_row_binding_or_denominator_verified": False,
        "matrix_missingness_or_zero_semantics_verified": False,
        "synthetic_fixtures": fixtures, "new_formal_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original source bytes and safe PDF anchors with pdftotext")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
