"""Verify fixed release links, the separate dictionary gap, and state semantics."""

import hashlib
import json
import re
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPT_PATH = HERE / "source_receipts.json"
SOURCES = json.loads(RECEIPT_PATH.read_text())


def fixed(path):
    return subprocess.check_output(["git", "show", f"{REVIEW['baseline']}:{path}"], cwd=ROOT)


def anchors(key):
    record = SOURCES[key]
    assert record["http_status"] == 200 and record["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", record["sha256"])
    return record["anchors"]


def check_neon():
    neon = REVIEW["neon"]
    release = anchors("neon_release")
    product = anchors("neon_product")
    assert release["release"] == neon["release"] and product["product_code"] == neon["product"]
    expected_doi = "https://doi.org/" + neon["doi"]
    assert release["target_product"] == {"product_code": neon["product"], "doi_link": expected_doi}
    assert len(product["public_release_links"]) == 1
    link = product["public_release_links"][0]
    assert link["release"] == neon["release"] and link["productDoi"]["url"] == expected_doi
    assert link["generationDate"] == release["generation_date"]
    assert product["spec_count"] == 5 and product["named_variable_dictionary_specs"] == 0
    assert any(row["url"].endswith("NEON_phenology_userGuide_vG") for row in product["reader_documents"])
    previous = json.loads(fixed("02_taxonomy/science_review/g2_batch63/review.json"))
    assert "2026-03-16" in json.dumps(previous) and release["generation_date"][:10] < "2026-03-16"
    assert all(
        value is True for name, value in anchors("neon_quick_start").items() if name != "doc_id"
    )
    spec = anchors("neon_interface")
    assert not spec["named_variables_or_dictionary_path"]
    package = spec["tested_get_paths"]["/releases/{releaseTag}/data/{productCode}/{siteCode}/{year-month}"]
    assert package == {"releaseTag": True, "productCode": True, "siteCode": True, "year-month": True}
    return "pending_version_bound_artifact"


def check_dryad():
    dryad = REVIEW["dryad"]
    canonical = anchors("dryad_dataset")
    version = anchors("dryad_fixed_version")
    assert canonical["doi_identifier"] == "doi:" + dryad["doi"]
    assert canonical["fixed_version_path"] == dryad["fixed_endpoint"]
    assert SOURCES["dryad_fixed_version"]["url"].endswith(dryad["fixed_endpoint"])
    assert canonical["version"] == version["version"] == dryad["version"]
    assert version["publication_date"] == dryad["publication_date"]
    assert version["visibility"] == "public" and version["curation_status"] == "Published"
    assert all(version["versioned_usage_notes"].values())
    return "documented_analysis_inclusion"


def decide(assertion, neon_gap, dryad_role):
    if assertion == "neon_release_link":
        return "confirmed_in_publisher_api"
    if assertion.startswith("neon_"):
        return neon_gap
    if assertion == "dryad_flag_semantics":
        return dryad_role
    return "unsupported_state_inference"


if __name__ == "__main__":
    pending = check_neon()
    role = check_dryad()
    result = {row["id"]: decide(row["assertion"], pending, role) for row in REVIEW["fixtures"]}
    assert len(result) == len(REVIEW["fixtures"])
    assert all(result[row["id"]] == row["expected"] for row in REVIEW["fixtures"])
    print(json.dumps({
        "baseline": REVIEW["baseline"],
        "dreq": REVIEW["dreq"],
        "status": "bounded_release_semantics_replayed",
        "source_receipts_sha256": hashlib.sha256(RECEIPT_PATH.read_bytes()).hexdigest(),
        "neon": REVIEW["neon"],
        "dryad": REVIEW["dryad"],
        "fixture_decisions": result,
        "formal_approval": REVIEW["formal_approval"],
    }, ensure_ascii=False, indent=2))
