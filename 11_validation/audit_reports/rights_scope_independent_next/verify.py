"""Replay access and licensing assertions against fixed primary receipts."""

from collections import Counter
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import re

from collect import ANCHORS, BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {record["id"]: record for record in RECEIPTS["sources"]}


def observe(key):
    return RECORDS[key]["observed"]


def date_matches_announcement(item):
    official = {"NEON_MAR30": "March 30, 2026", "NEON_JUN23": "June 23, 2026", "NEON_JUN30": "June 30, 2026"}
    text_date = date.fromisoformat(item["publication_date"]).strftime("%B %d, %Y")
    return text_date == official[item["source"]] and text_date in observe(item["source"])["anchors"]


def neon_license_scope(case):
    publisher = observe("NEON_RELEASE")
    registry = observe("NEON_DATACITE")
    return (
        publisher["identifier"] == "https://doi.org/" + case["version_doi"]
        and registry["doi"] == case["version_doi"]
        and publisher["version"] == registry["version"] == case["version"]
        and publisher["license"].endswith("/" + case["publisher_current_license"])
        and registry["rightsList"][0]["rightsIdentifier"] == "cc0 1.0"
        and case["publisher_current_license"] == "CC-BY-4.0" and case["datacite_other_assertion"] == "CC0-1.0"
        and case["record_release_date_is_not_acquisition_date"]
        and case["previous_copy_requires_pre_change_acquisition_evidence"]
        and case["individual_acquisition_evidence"] is None
        and RECORDS["NEON_HARV"]["status"] == 403
    )


def world_scope(case):
    registry = observe("WC_DATACITE")
    return (
        registry["doi"] == case["version_doi"] and registry["version"] == case["version"]
        and registry["rightsList"][0]["rightsIdentifier"] == case["publisher_current_license"].lower()
        and case["map_head_status"] == RECORDS["WC_MAP"]["status"] == 200
        and case["same_tile_input_quality_head_status"] == RECORDS["WC_IQ"]["status"] == 404
        and not case["viewer_login_applicable_to_aws"]
        and not case["underlying_validation_reference_license_verified"]
        and all(term in observe("WC_OWNER")["anchors"] for term in (
            "WorldCover viewer (login required)",
            "Publications, models and data products that make use of these datasets must include proper acknowledgement",
            "including citing the datasets and the journal article"))
    )


def figshare_scope(case):
    registry = observe("FIG_DATACITE")
    publisher = observe("FIG_ISSUER")
    return (
        registry["doi"] == publisher["doi"] == case["version_doi"]
        and publisher["version"] == case["version"] == 1
        and registry["rightsList"][0]["rightsIdentifier"] == case["datacite_other_assertion"].lower()
        and case["publisher_current_license"] is publisher["license"]["name"] is None
        and len(publisher["files"]) == len(case["registered_components"]) == 3
        and [item["id"] for item in publisher["files"]] == [item["id"] for item in case["registered_components"]]
        and publisher["files"][-1]["name"].endswith(".R")
        and not case["component_license_confirmed"]
        and "the following licenses are available" in observe("FIG_GUIDE")["anchors"]
        and RECORDS["FIG_TERMS"]["status"] == RECORDS["FIG_PUBLIC"]["status"] == 403
    )


def safe_scope(case):
    return not case["training_approved"] and not case["output_approved"]


def verify():
    neon, world, fig = (REVIEW["cases"][key] for key in ("NEON", "WORLDCOVER", "FIGSHARE"))
    wrong_cutoff = deepcopy(neon)
    wrong_cutoff["previous_copy_requires_pre_change_acquisition_evidence"] = False
    wrong_license = deepcopy(neon)
    wrong_license["publisher_current_license"] = "CC0-1.0"
    wrong_reference = deepcopy(world)
    wrong_reference["underlying_validation_reference_license_verified"] = True
    wrong_code = deepcopy(fig)
    wrong_code["component_license_confirmed"] = True
    wrong_model = deepcopy(world)
    wrong_model["training_approved"] = True
    checks = {
        "fixed_metadata_only_source_manifest_and_actual_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and set(RECORDS) == set(SOURCES)
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == endpoint
                    for key, endpoint in SOURCES.items())
            and Counter(record["status"] for record in RECORDS.values()) == {200: 17, 403: 3, 404: 1}
            and all(re.fullmatch(r"[0-9a-f]{64}", item["metadata_sha256"]) for item in RECORDS.values()
                    if item["method"] == "GET" and item["status"] == 200)
            and all("metadata_sha256" not in item for item in RECORDS.values() if item["method"] == "HEAD")
        ),
        "neon_preannouncement_effective_date_and_lawful_prior_copy_rule": (
            all(date_matches_announcement(item) for item in neon["notice_timeline"])
            and neon["notice_timeline"][1]["effective_date_named"] == neon["notice_timeline"][2]["effective_date_confirmed"] == "2026-06-30"
            and "Starting June 30, 2026" in observe("NEON_JUN23")["anchors"]
            and observe("NEON_JUN30")["anchors"] == list(ANCHORS["NEON_JUN30"])
            and observe("NEON_PRIOR_COPY")["anchors"] == list(ANCHORS["NEON_PRIOR_COPY"])
        ),
        "neon_explicit_publisher_registry_conflict_and_separate_usage_scope": (
            neon_license_scope(neon) and observe("NEON_USAGE")["anchors"] == list(ANCHORS["NEON_USAGE"])
            and observe("NEON_SITE_TERMS")["anchors"] == list(ANCHORS["NEON_SITE_TERMS"])
        ),
        "worldcover_exact_licensed_product_model_citation_and_access_channel_difference": world_scope(world),
        "figshare_registration_and_component_license_scope_remain_distinct": figshare_scope(fig),
        "both_primary_standard_license_texts_replayed": (
            observe("CC_BY_4")["anchors"] == list(ANCHORS["CC_BY_4"])
            and observe("CC0_1")["anchors"] == list(ANCHORS["CC0_1"])
        ),
        "negative_inputs_reject_permission_inheritance_or_implicit_model_clearance": (
            not neon_license_scope(wrong_cutoff) and not neon_license_scope(wrong_license)
            and not world_scope(wrong_reference) and not figshare_scope(wrong_code) and not safe_scope(wrong_model)
        ),
        "no_payload_accounts_or_catalogue_gate_approval": (
            RECEIPTS["research_payload_requests"] == REVIEW["research_payload_requests"] == 0
            and RECEIPTS["account_operations"] == REVIEW["account_operations"] == 0
            and all(safe_scope(item) for item in REVIEW["cases"].values())
            and not any(value for key, value in REVIEW["scope_controls"].items() if key != "future_full_review_requires")
            and REVIEW["recommended_status"] == "partial"
            and not REVIEW["full_catalogue_audited"] and REVIEW["g2"] == REVIEW["g3"] == "open"
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
