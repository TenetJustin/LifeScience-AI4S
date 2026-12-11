"""Replay INBO's exact rights history and reject promotion of unresolved rights."""

from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from collect import CC_NC, CC0_SENTENCE, DOI, LIMIT, NORMS_HISTORIC, NORMS_INTERMEDIATE, NORMS_PATH, SOURCES, UUID, VERSIONS


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52"
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())


def at_baseline(key):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW[key]}"], cwd=ROOT))


def observed(key):
    return RECEIPTS[key]["observed"]


def release_scope(release):
    gbif = observed("I56-GBIF-API")
    registry = observed("I56-DATACITE")
    frozen = observed("I56-EML-1.7")
    current = observed("I56-EML-CURRENT")
    return (
        release["doi"] == gbif["doi"] == registry["doi"] == DOI and gbif["key"] == UUID
        and release["version"] == gbif["version"] == "1.7"
        and release["publication_date"] == gbif["pubDate"][:10] == frozen["publication_date"] == "2025-10-08"
        and release["gbif_metadata_update_date"] == gbif["modified"][:10] == "2026-12-04"
        and {entry["dateType"]: entry["date"] for entry in registry["dates"]}["Updated"] == release["gbif_metadata_update_date"]
        and release["datacite_version"] is registry["version"] is None
        and release["datacite_publication_year"] == registry["publicationYear"] == 2025
        and release["publisher_current_matches_frozen"] and current == frozen
        and RECEIPTS["I56-EML-CURRENT"]["metadata_sha256"] == RECEIPTS["I56-EML-1.7"]["metadata_sha256"]
        and release["frozen_history"] == {
            version: observed(f"I56-EML-{version}")["publication_date"] for version in VERSIONS
        } == {"1.5": "2021-04-15", "1.6": "2022-12-16", "1.7": "2025-10-08"}
    )


def rights_scope(rights):
    listing = observed("I56-IPT-PIN")
    registry = observed("I56-DATACITE")
    norms = observed("I56-NORMS")
    return (
        rights["status"] == "unresolved_conflict" and rights["formal_license"] == "CC-BY-NC-4.0"
        and rights["contradictory_abstract_waiver"] == "CC0-1.0"
        and rights["both_statements_in_all_three_frozen_versions"]
        and all(observed(f"I56-EML-{version}")["structured_rights_uris"] == [CC_NC]
                and observed(f"I56-EML-{version}")["cc0_abstract_claim"] == CC0_SENTENCE
                and observed(f"I56-EML-{version}")["package_id"] == UUID + f"/v{version}"
                and observed(f"I56-EML-{version}")["norms_citation"] == NORMS_HISTORIC for version in VERSIONS)
        and listing["links_previous_versions"] == list(VERSIONS[:-1])
        and listing["formal_license_badge"] and listing["formal_license_uri_linked"] and listing["names_version_1_7"]
        and listing["cc0_abstract_claim"] == CC0_SENTENCE
        and registry["rightsList"][0]["rightsIdentifier"] == rights["formal_license"].lower()
        and observed("I56-GBIF-API")["license"] == CC_NC
        and norms["states_general_cc0_waiver"] and norms["separate_document_attribution_terms"]
        and not norms["names_this_dataset_identifier"] and not rights["general_norms_specific_to_release"]
        and rights["publisher_general_norms_citation_year"] == norms["suggested_citation_year"] == 2014
        and rights["publisher_general_policy_adoption_year_claim"] == norms["stated_policy_adoption_year"] == 2015
        and all(observed("I56-CC-NC").values()) and observed("I56-CC0")["cc0_legal_waiver_present"]
        and rights["formal_license_conditions"] == ["noncommercial_purpose", "attribution_when_sharing"]
        and rights["release_specific_clarification"] is None and rights["requires_clarification_for_broader_reuse"]
        and rights["project_usage"] == "metadata_provenance_only"
        and not any(rights[key] for key in (
            "commercial_reuse_or_training_authorized_by_evidence", "unconditional_redistribution_authorized_by_evidence",
            "noncommercial_dataset_reuse_completed",
        ))
    )


def valid_receipt(key, row):
    return (
        (row["method"], row["url"]) == SOURCES[key][:2] and not row["redirect_followed"]
        and datetime.fromisoformat(row["retrieved_at"]).utcoffset() == timedelta(hours=8)
        and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
        and ("metadata_sha256" not in row or (
            re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"]) and 0 < row["metadata_bytes"] <= LIMIT
        ))
        and "projection_error" not in row
    )


def rejects(rule, record, **mutations):
    for key, value in mutations.items():
        changed = deepcopy(record)
        changed[key] = value
        if rule(changed):
            return False
    return True


def verify():
    research = at_baseline("prior_scientific_review")
    receipts = at_baseline("prior_rights_receipts")
    prior = next(item for item in receipts["declared_rights"] if item["doi"] == DOI)
    case = next(item for item in research["matched_cases"] if item["doi"] == DOI)
    release, rights, scope = (REVIEW[key] for key in ("release", "rights", "scientific_scope"))
    return {
        "exact_metadata_and_independent_norms_redirects": (
            set(RECEIPTS) == set(SOURCES)
            and Counter(row["status"] for row in RECEIPTS.values()) == {200: 10, 301: 2, 403: 1}
            and all(valid_receipt(key, row) for key, row in RECEIPTS.items())
            and RECEIPTS["I56-NORMS-OLD"]["location"] == NORMS_INTERMEDIATE
            and RECEIPTS["I56-NORMS-INTERIM"]["location"] == NORMS_PATH
            and RECEIPTS["I56-GBIF-PAGE"]["status"] == 403
        ),
        "fixed_version_and_dated_licence_history": release_scope(release),
        "sustained_conflict_project_usage_and_general_norms_boundary": rights_scope(rights),
        "original_citation_and_candidate_scope_preserved": (
            REVIEW["baseline"] == BASELINE and prior["formal_metadata"] == rights["formal_license"]
            and prior["conflicting_free_text"] == "CC0 wording in description" and prior["version"] == release["version"]
            and REVIEW["demand_id"] == research["dreq_id"] and case["publication_date"] == release["publication_date"]
            and [scope["a"], scope["e"]] == case["candidate_primary"]
            and [scope["a"], scope["e"]] == [research["protected_mappings"][str(scope["mapping_row"])][track] for track in ("a", "e")]
            and not scope["changes_existing_paths"]
        ),
        "rejects_cc0_transfer_permission_from_general_norms_and_date_replacement": (
            rejects(release_scope, release, publication_date="2026-12-04", datacite_version="1.7")
            and rejects(rights_scope, rights, status="resolved", formal_license="CC0-1.0", general_norms_specific_to_release=True,
                        commercial_reuse_or_training_authorized_by_evidence=True, unconditional_redistribution_authorized_by_evidence=True)
        ),
        "no_occurrence_data_locations_approval_or_gate_change": (
            all(value is False for key, value in REVIEW["limits"].items() if key not in {"g2", "g3"})
            and REVIEW["limits"]["g2"] == REVIEW["limits"]["g3"] == "open"
            and len(REVIEW["pending"]) == 2
            and re.search(r'"(?:coverage|latitude|longitude|coordinates|methods|archive)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
