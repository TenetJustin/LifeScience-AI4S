"""Replay asset identity, document anchors and the virtual-organ evidence boundary."""

import argparse
import gzip
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
REGISTER = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
BASELINE = REGISTER["baseline"]


def require(condition, description):
    if not condition:
        raise ValueError(description)


def fixed_json(path):
    return json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT,
    ))


def sha256(body):
    return hashlib.sha256(body).hexdigest()


def relations(record):
    return {(row["relationType"], row["relatedIdentifier"])
            for row in record["relatedIdentifiers"]}


def check_identity():
    paths = REGISTER["prior_receipts"]
    prior = fixed_json(paths["cardiac_asset_and_software"])
    review = fixed_json(paths["cardiac_curation"])
    original = REGISTER["identity"]["scientific_asset"]
    derived = REGISTER["identity"]["software"]
    record = prior["CARD-13-03"]
    concept = prior["CARD-13-04"]
    require(record["status"] == concept["status"] == 200 and
            record["doi"] == original["record_doi"] and concept["doi"] == original["concept_doi"],
            "independent source record and concept identities")
    require(record["version"] is None and original["declared_version"] is None and
            original["resource_type"] == record["types"]["resourceTypeGeneral"] == "Dataset",
            "scientific record version missing and role explicit")
    require(relations(record) == {("IsVersionOf", concept["doi"])} and
            relations(concept) == {("HasVersion", record["doi"])}, "record/concept reciprocal links")

    require(review["original_scientific_asset"]["published"] == original["published"],
            "scientific asset issue date")
    software = prior["CARD-13-10"]
    require(software["doi"] == derived["concept_doi"] != concept["doi"] and
            software["types"]["resourceTypeGeneral"] == "Software", "distinct software family")
    for row, key in zip(derived["releases"], ("CARD-13-08", "CARD-13-09")):
        saved = prior[key]
        require(saved["status"] == 200 and saved["version"] == row["version"] and saved["doi"] == row["doi"]
                and saved["types"]["resourceTypeGeneral"] == "Software", f"{key}: software release")
        require({("IsVersionOf", software["doi"]), ("IsDerivedFrom", record["doi"])} <= relations(saved)
                and ("HasVersion", saved["doi"]) in relations(software), f"{key}: exact roles")
    require(not derived["new_scientific_asset_release_established_here"] and
            not review["derived_software"]["new_scientific_cohort_release_verified"] and
            not review["archive_payload_requested"], "no inferred cohort release or archive read")
    return {
        "scientific_asset_record": original["record_doi"],
        "scientific_asset_concept": original["concept_doi"],
        "scientific_asset_declared_version": None,
        "software_release_versions": [row["version"] for row in derived["releases"]],
        "published_derivation_relations": len(derived["releases"]),
        "new_scientific_asset_release_established": False,
    }


def check_reference_roles():
    existing = fixed_json(REGISTER["prior_receipts"]["physical_contrast"])
    sources = existing["sources"]
    receipt = sources["ERA5-DOI"]
    author = sources["GRAPHCAST"]
    catalogue = sources["ERA5-PRODUCT"]
    require(receipt["version"] == "10.24381/cds.adbb2d47" and receipt["http_status"] == 200,
            "ERA5 product identity")
    require(catalogue["locators"]["assimilation"]["locator"] == "called data assimilation" and
            author["locators"]["source_ground_truth"]["locator"] ==
            "We use ERA5 as the ground truth for evaluating GraphCast", "published comparator role")
    require(not existing["verification"]["simulation_runs"], "no new simulation evidence")
    return {"author_reference": "ERA5_reanalysis",
            "support_for_direct_observation_equivalence": False,
            "existing_author_comparator_locators_checked": 2}


def scope_examples():
    requirements = {
        "direct_measurement": {"measurement_source", "same_unit_time"},
        "same_data_calibration": {"fit_input_overlap", "matched_quantity"},
        "external_validation": {"fixed_model_release", "independent_reference", "external_group",
                                "aligned_outcome", "actual_comparison"},
        "formal_dataset_release": {"record_id", "dataset_type", "published_identity"},
        "bounded_author_reference": {"author_declared_reference", "reference_role_preserved"},
    }
    fixtures = [
        ("direct_measurement", {"geometry_from_images", "fixed_model_release"}, False),
        ("same_data_calibration", {"fit_input_overlap", "matched_quantity"}, True),
        ("external_validation", {"fit_input_overlap", "aligned_outcome", "actual_comparison"}, False),
        ("external_validation", {"fixed_model_release", "aligned_outcome", "independent_reference",
                                 "actual_comparison"}, False),
        ("external_validation", {"fixed_model_release", "independent_reference", "external_group",
                                 "aligned_outcome", "actual_comparison"}, True),
        ("formal_dataset_release", {"concept_id", "dataset_type"}, False),
        ("formal_dataset_release", {"record_id", "software_type", "published_identity",
                                    "derived_from_dataset"}, False),
        ("bounded_author_reference", {"author_declared_reference", "reference_role_preserved"}, True),
    ]
    for claim, evidence, expected in fixtures:
        require((requirements[claim] <= evidence) == expected, claim)
    return {"synthetic_cases_passed": len(fixtures), "synthetic_cases_total": len(fixtures)}


def check_card_snapshot(path):
    entry = REGISTER["source_documents"]["cardiac_publisher_snapshot"]
    manifest = fixed_json("07_evidence/storage_manifest.json")["external_evidence"]
    registered = next(row for row in manifest if row["id"] == entry["evidence_id"])
    require(registered["source_sha256"] == entry["source_sha256"] and
            registered["stored_sha256"] == entry["compressed_sha256"] and
            registered["source_bytes"] == entry["n_bytes_uncompressed"], "original document registered")
    result = {"registered_source_sha256_matches": True, "exact_raw_article_replayed": False}
    if path is None:
        return result
    compressed = path.read_bytes()
    require(sha256(compressed) == entry["compressed_sha256"], "paper compressed bytes")
    raw = gzip.decompress(compressed)
    require(len(raw) == entry["n_bytes_uncompressed"] and sha256(raw) == entry["source_sha256"],
            "paper original response bytes")
    page = raw.decode("utf-8")
    for anchor, phrase in entry["locators"]:
        location = page.find(anchor)
        require(location >= 0, anchor)
        snippet = page[location:location + 4000]
        normalized = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", snippet)).split())
        require(phrase in normalized, f"{anchor}: {phrase}")
    return {"registered_source_sha256_matches": True, "exact_raw_article_replayed": True,
            "article_anchor_count": len(entry["locators"])}


def check_guidance(path):
    guidance = REGISTER["source_documents"]["credibility_guidance"]
    result = {"saved_landing_status": guidance["landing"]["status"], "saved_pdf_status": guidance["pdf"]["status"],
              "version": guidance["version"], "exact_original_pdf_replayed": False}
    if path is None:
        return result
    data = path.read_bytes()
    pdf = guidance["pdf"]
    require(len(data) == pdf["bytes"] and sha256(data) == pdf["sha256"], "FDA guidance original PDF")
    pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"]).decode("utf-8").split("\f")
    for number, marker in pdf["locators"]:
        require(marker in " ".join(pages[number - 1].split()), f"FDA page {number}: {marker}")
    result["exact_original_pdf_replayed"] = True
    result["guidance_anchor_count"] = len(pdf["locators"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cardiac-html-gz", type=Path)
    parser.add_argument("--fda-pdf", type=Path)
    args = parser.parse_args()
    result = {
        "baseline": BASELINE, "task": REGISTER["master_task"],
        "assessment": REGISTER["assessment"],
        "identity": check_identity(), "reference_roles": check_reference_roles(),
        "article": check_card_snapshot(args.cardiac_html_gz), "guidance": check_guidance(args.fda_pdf),
        "scope_check": scope_examples(), "scope_counts": REGISTER["scope_counts"],
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
