"""Recheck the BMRB custody, component evidence and redirect boundaries offline."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, PUBLIC_TEXT_ANCHORS, REFERENCES, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {row["id"]: row for row in RECEIPTS["records"]}


def record_component(case, role, record):
    return (
        record["status"] == 200 and record["method"] == "HEAD"
        and record["url"] == record["effective_url"]
        and record["url"].endswith(case["publisher_accession"] + "/" + case["run_subpath"] + role["relative_name"])
        and int(record["headers"]["Content-Length"]) == role["content_length"]
        and record["headers"]["Last-Modified"] == role["last_modified"]
        and record["headers"]["Content-Type"] == "application/octet-stream"
        and bool(record["headers"]["ETag"])
    )


def reference_scope(case):
    key = case["entry_prefix"]
    raw = RECORDS[key + "_FID_HEAD"]
    processed = RECORDS[key + "_PROCESSED_REAL_HEAD"]
    run = RECORDS[key + "_RUN_INDEX"]["observed"]
    processed_index = RECORDS[key + "_PROCESSED_INDEX"]["observed"]
    first_folder = RECORDS[key + "_PROCESSED_FIRST_INDEX"]["observed"]
    return (
        case["publisher_accession"] == REFERENCES[key]
        and case["independent_theory_accession"] == ("bmst000057" if key == "CITRATE" else None)
        and run["selected_direct_links"] == ["fid", "pdata/"]
        and processed_index["processed_child_directories"] == case["processed_child_directories"]
        and first_folder["selected_direct_links"] == ["1r", "1i"]
        and record_component(case, case["raw_signal"], raw)
        and record_component(case, case["processed_component"], processed)
        and raw["headers"]["ETag"] != processed["headers"]["ETag"]
        and case["raw_signal"]["relative_name"] == "fid"
        and case["processed_component"]["relative_name"] == "pdata/1/1r"
        and case["formal_release_version"] is None and case["formal_release_date"] is None
        and not case["deprecation_confirmed"]
    )


def rights_scope(case):
    return (
        case["custodian_statement"] == "worldwide in the public domain"
        and case["subject_of_custodian_statement"] == "BMRB NMR spectral and quantitative data"
        and case["separate_wwpdb_policy_applies_to"] == "PDB archive"
        and case["archive_acknowledgement_doi"] == "10.1093/nar/gkac1050"
        and case["declared_file_specific_licence_identifier"] is None
        and not any(case[key] for key in ("wwpdb_cc0_inherited_for_bmrb_specific_files", "citation_is_data_doi",
                                          "file_headers_determine_reuse_rights", "clinical_use_scope_verified"))
    )


def mirror_scope(case):
    probe = RECORDS["CITRATE_MIRROR_HEAD"]
    target = RECORDS[case["redirect_to_source_id"]]
    return (
        probe["method"] == "HEAD" and case["status"] == probe["status"] == 302
        and probe["url"] == probe["effective_url"]
        and probe["headers"]["Location"] == target["url"]
        and not case["independent_distribution_confirmed"]
    )


def rejects(predicate, case, key, value):
    altered = deepcopy(case)
    altered[key] = value
    return not predicate(altered)


def verify():
    prior = REVIEW["inherited"]
    original = subprocess.check_output(["git", "show", f"{BASELINE}:{prior['source_path']}"], cwd=ROOT, text=True)
    citrate, glucose = REVIEW["references"]
    rights, mirror, limits = (REVIEW[key] for key in ("rights", "mirror", "execution_limits"))
    checks = {
        "fixed_source_allowlist_statuses_and_unfollowed_redirects": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and not RECEIPTS["automated_redirect_following"]
            and set(RECORDS) == set(SOURCES)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == pair for key, pair in SOURCES.items())
            and all(row["url"] == row["effective_url"] for row in RECORDS.values())
            and Counter(row["status"] for row in RECORDS.values()) == {200: 15, 302: 1, 404: 1}
            and all(("metadata_body_sha256" in row) == (row["method"] == "GET") for row in RECORDS.values())
        ),
        "publisher_citation_legal_and_accession_anchors": all(
            set(RECORDS[key]["observed"]["anchor_present"]) == set(anchors)
            and all(RECORDS[key]["observed"]["anchor_present"].values()) for key, anchors in PUBLIC_TEXT_ANCHORS.items()
        ),
        "prior_reference_scope_unchanged": (
            all(ref["publisher_accession"] in original for ref in (citrate, glucose))
            and all(dreq in original for dreq in prior["dreq"])
        ),
        "raw_and_processed_assets_by_accession": reference_scope(citrate) and reference_scope(glucose),
        "two_equal_length_raw_objects_have_distinct_etags": (
            citrate["raw_signal"]["content_length"] == glucose["raw_signal"]["content_length"]
            and RECORDS["CITRATE_FID_HEAD"]["headers"]["ETag"] != RECORDS["GLUCOSE_FID_HEAD"]["headers"]["ETag"]
        ),
        "mirror_alias_and_rights_scope": mirror_scope(mirror) and rights_scope(rights),
        "reject_wrong_component_and_directory_timestamp_as_formal_release": (
            rejects(reference_scope, citrate, "raw_signal", citrate["processed_component"])
            and rejects(reference_scope, glucose, "formal_release_version", "1")
            and rejects(reference_scope, glucose, "formal_release_date", "2020-07-13")
        ),
        "reject_independent_mirror_and_transfer_of_pdb_cc0": (
            rejects(mirror_scope, mirror, "independent_distribution_confirmed", True)
            and rejects(rights_scope, rights, "wwpdb_cc0_inherited_for_bmrb_specific_files", True)
            and rejects(rights_scope, rights, "citation_is_data_doi", True)
        ),
        "one_preliminary_method_error_disclosed_without_body_reads_or_gate_change": (
            limits["initial_unintended_payload_get_requests"] == 1
            and limits["research_payload_bodies_read_or_saved"] == limits["sealed_receipt_payload_get_requests"] == 0
            and limits["intentionally_followed_file_redirects"] == 0
            and not limits["content_hashes_computed_for_components"] and not limits["processed_content_or_derivation_verified"]
            and not limits["historical_mapping_changed"] and not limits["formal_admission"]
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
