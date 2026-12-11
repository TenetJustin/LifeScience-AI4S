"""Replay identifiable published matrix evidence without reading matrix cells."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=REPOSITORY)


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_actual(record, release, data):
    part = data["DRYAD_MATRIX_COMPONENT"]["data"]["attributes"]
    dataset = data["DRYAD_MATRIX_PARENT"]["data"]["attributes"]
    publisher = data["DRYAD_MATRIX_PUBLISHER"]
    version = data["DRYAD_MATRIX_VERSION"]
    manifest = data["DRYAD_MATRIX_MANIFEST"]
    article = data["MATRIX_ARTICLE_CROSSREF"]["message"]
    check(part["doi"] == release["file_component_doi"] and
          part["types"]["resourceTypeGeneral"] == release["component_registry_type"] == "Other" and
          part["types"]["resourceType"] == release["component_specific_type"] == "DataFile", "component role")
    check(part["version"] is release["independent_component_revision"] is None, "not an independent dataset version")
    check(part["relatedIdentifiers"] == [{"relationType": "IsPartOf", "relatedIdentifier": dataset["doi"],
                                         "relatedIdentifierType": "DOI"}], "exact component-parent relation")
    check(dataset["doi"] == release["dataset_doi"] and dataset["types"]["resourceTypeGeneral"] == "Dataset",
          "distinct dataset identity")
    check(any(link["relationType"] == "IsCitedBy" and link["relatedIdentifier"] == article["DOI"]
              for link in dataset["relatedIdentifiers"]), "article and archived data have separate identities")
    check(version["versionNumber"] == publisher["versionNumber"] == release["dataset_version"] == 1 and
          version["publicationDate"] == publisher["publicationDate"] == release["dataset_publication_date"], "version data")
    check(publisher["_links"]["stash:version"]["href"] == f"/api/v2/versions/{release['repository_version_identifier']}",
          "folder-independent immutable version endpoint")
    check(manifest["count"] == manifest["total"] == release["number_of_files_described"] == 1, "one file in the manifest")
    item, = manifest["_embedded"]["stash:files"]
    receipt = record["publisher_manifest_claim"]
    check(item["description"] == receipt["file_description"] and
          "species abundance matrix" in item["description"].lower() and item["path"].endswith(".xlsx"),
          "published workbook explicitly described as a matrix")
    check(item["digest"] == receipt["declared_digest"] and item["size"] == receipt["declared_bytes"] and
          item["digestType"] == receipt["declared_digest_type"] and not receipt["file_hash_checked_against_actual_bytes"],
          "server digest remains declarative")
    check(all(item["rightsList"][0]["rightsIdentifier"] == "cc0-1.0" for item in (part, dataset)),
          "both DOI records declare CC0")
    check(article["DOI"] == release["research_article_doi"] and
          article["published-online"]["date-parts"][0] == [2017, 2, 23], "separately dated research article")
    abstract = " ".join(re.sub(r"<[^>]*>", " ", unescape(article["abstract"])).lower().split())
    check("butterfly communities" in abstract and "transect surveys" in abstract, "passive macro ecology context")


def verify_receipts(record, release, response_dir):
    sources = {source["id"]: source for source in record["official_responses"]}
    check(len(sources) == len(record["official_responses"]) == 6, "six metadata endpoints")
    data = {}
    for key, receipt in sources.items():
        check(receipt["http_status"] == 200 and receipt["response_bytes"] > 0 and
              len(bytes.fromhex(receipt["response_sha256"])) == 32, key)
        check(not receipt["scientific_file_fetched"] and not receipt["response_persisted_in_git"], key)
        if response_dir:
            raw = (response_dir / f"{key}.raw").read_bytes()
            check(len(raw) == receipt["response_bytes"] and hashlib.sha256(raw).hexdigest() == receipt["response_sha256"], key)
            data[key] = json.loads(raw)
    check(record["blocked_direct_publisher_abstract"]["status"] == "HTTP 403" and
          not record["blocked_direct_publisher_abstract"]["fulltext_fetched"], "abstract legitimate fallback")
    if response_dir:
        verify_actual(record, release, data)
    return sources


def verify_fixed(review):
    for path, digest in review["upstream_sha256"].items():
        check(hashlib.sha256(git(path)).hexdigest() == digest, path)
    demand, = (item for item in map(json.loads, git(review["registry_path"]).splitlines())
               if item["demand_id"] == "DREQ-0234")
    check({key: demand[key] for key in review["as_found"]} == review["as_found"] and
          demand["independent_scientific_acceptance"] == "pending" and demand["admission"] == "candidate_only",
          "no compatibility or approval change")
    previous = next(path for path in review["upstream_sha256"] if path.endswith("g2_batch59/verification.json"))
    check(json.loads(git(previous))["publication_comparable_matrix_verified"] is False, "historical gap retained")
    rows = {str(row["row"]): row for row in map(json.loads, git(review["mapping_path"]).splitlines())}
    for key, fields in review["original_mappings"].items():
        check({field: rows[key][field] for field in fields} == fields, key)
        check(fields["exact_match_authorized"] is fields["usable_for_automatic_conversion"] is False, key)


def classify(case):
    if not case["is_published"]:
        return "unverified_release"
    if not case["is_matrix"]:
        return "event_rows_no_published_matrix" if case["row_key_specified"] else "hold_output_shape"
    if not case["row_key_specified"]:
        return "matrix_output_only"
    if not case["denominator_and_states"]:
        return "matrix_units_only"
    return "ready_for_comparability_review"


def run(response_dir):
    review = load("review.json")
    record = load("source_receipts.json")
    check(review["baseline"] == record["baseline"] == BASELINE and review["g2"] == "open", "fixed base")
    verify_fixed(review)
    release = review["release"]
    sources = verify_receipts(record, release, response_dir)
    positive = review["positive_assessment"]
    axes = review["axis_and_semantics"]
    check(positive["matrix_component_metadata_verified"] and not positive["independently_issued_dataset_for_component"],
          "published component status only")
    check(positive["candidate_routes"] == ["A06.03.02", "E02.02.01.02"] and
          not axes["matrix_row_identity_verified"] and not axes["candidate_event_scope_or_pooling_verified"],
          "unknown row identity")
    check(not axes["comparison_denominator_verified"] and not axes["zero_values_mean_nondetection_verified"] and
          not axes["matrix_cell_values_loaded"] and not axes["duplicate_and_missingness_semantics_verified"],
          "unknown matrix semantics")
    fixtures = {}
    for case in review["synthetic_replay"]:
        outcome = classify(case)
        check(case["id"] not in fixtures and outcome == case["expected"], case["id"])
        fixtures[case["id"]] = outcome
    actions = ("scientific_payloads_fetched", "formal_type_admissions", "formal_mapping_changes",
               "candidate_field_edits", "formal_acceptance")
    check(not any(review[key] for key in actions) and record["science_payloads_fetched"] == 0, "no live changes")
    return {
        "result": "passed_independently_identifiable_published_matrix_component_boundary",
        "baseline": BASELINE, "dreq": review["dreq_id"], "official_metadata_responses": len(sources),
        "identified_published_matrix_component": release["file_component_doi"],
        "parent_dataset_edition": release["dataset_version"],
        "separate_component_dataset_release_verified": False,
        "cross_event_matrix_comparability_verified": False,
        "synthetic_fixtures": fixtures, "formal_type_admissions": 0, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original metadata responses and locators")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
