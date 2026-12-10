"""Replay the fixed release, rights and prior wording without opening attachments."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
RECORDS = {item["id"]: item for item in RECEIPTS["sources"]}
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def observed(key):
    return RECORDS[key]["observed"]


def has_relation(meta, relation, identifier):
    return any(row["relationType"] == relation and row["relatedIdentifier"] == identifier
               for row in meta["relatedIdentifiers"])


def flight_scope(case):
    archive = observed("FLIGHT_ARCHIVE")
    exact = observed("FLIGHT_DOI")
    concept = observed("FLIGHT_CONCEPT")
    history = {item["doi"]: item for item in observed("FLIGHT_HISTORY")["records"]}
    return (
        case["archive_doi"] == archive["doi"] == exact["doi"]
        and case["concept_doi"] == archive["concept_doi"] == concept["doi"]
        and case["release_version"] == archive["version"] == exact["version"] == observed("FLIGHT_NATIVE")["version_label"]
        and case["released"] == archive["issued"]
        and has_relation(exact, "IsVersionOf", case["concept_doi"])
        and has_relation(concept, "HasVersion", case["archive_doi"])
        and has_relation(concept, "HasVersion", case["later_release_doi"])
        and case["later_release_issued"] == history[case["later_release_doi"]]["issued"]
        and case["archive_licence"] == archive["license"] == exact["rightsList"][0]["rightsIdentifier"] == "cc-by-nd-4.0"
        and case["concept_registry_licence_as_seen"] == concept["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
        and "produce and reproduce, but not Share, Adapted Material" in observed("ND_TERMS")["anchors"]
        and not case["concept_terms_override_exact_release"]
    )


def flight_manifest_matches(case):
    archive = observed("FLIGHT_ARCHIVE")
    files = {item["name"]: item for item in archive["selected_nongeographic_manifest_entries"]}
    selected = case["selected_files"]
    head = RECORDS["FLIGHT_README_HEAD"]
    return (
        case["file_count"] == archive["file_count"] == 13
        and case["data_components_by_type"] == archive["file_type_counts"]
        and set(files) == {item["name"] for item in selected} == {"Flight_masterfile.csv", "README.txt"}
        and all(item["size_bytes"] == files[item["name"]]["bytes"]
                and item["archive_md5"] == files[item["name"]]["archive_md5"] for item in selected)
        and head["method"] == "HEAD" and head["status"] == 200 and head["url"] == files["README.txt"]["url"]
        and int(head["headers"]["Content-Length"]) == files["README.txt"]["bytes"]
        and next(item["head_status"] for item in selected if item["name"] == "Flight_masterfile.csv") is None
    )


def call_outer_object_scope(case):
    figshare = observed("CALLS_FIGSHARE")
    archive = figshare["files"]
    obj = case["only_outer_manifest_attachment"]
    head = RECORDS["CALLS_DOCX_HEAD"]
    return (
        len(archive) == case["outer_manifest_object_count"] == 1
        and archive[0]["mimetype"] == obj["declared_mime_type"] == DOCX_TYPE
        and archive[0]["id"] == obj["id"] == 69424655
        and archive[0]["name"] == obj["name"] and obj["name"].endswith(".docx")
        and archive[0]["size"] == obj["size_bytes"]
        and archive[0]["supplied_md5"] == archive[0]["computed_md5"] == obj["archive_md5"]
        and not archive[0]["is_link_only"]
        and head["url"] == archive[0]["download_url"] and head["method"] == obj["requested_without_following_redirects"] == "HEAD"
        and head["status"] == obj["http_status"] == 302
        and head["redirect_host_only"] == obj["observed_redirect_host_only"]
        and not case["sound_recording_is_a_separately_listed_file"]
        and not case["whether_docx_contains_embedded_audio_verified"]
        and not case["audio_exists_in_a_separate_unverified_repository_inferred"]
        and not case["file_computed_locally_or_docx_opened"]
    )


def publication_scope(flight, calls):
    preprint = observed("FLIGHT_PREPRINT")
    article = observed("CALLS_ARTICLE")
    return (
        flight["preprint_doi_relevant_to_study_topic"] == preprint["DOI"] and preprint["type"] == "posted-content"
        and preprint["author_natural_events_anchor"] and not preprint["exact_zenodo_release_mentioned_in_registry_references"]
        and not flight["preprint_explicitly_bound_to_exact_v6_verified"]
        and calls["article_doi"].casefold() == article["DOI"].casefold() and article["type"] == "journal-article"
        and "https://doi.org/" + calls["article_doi"] in observed("CALLS_FIGSHARE")["references"]
        and has_relation(observed("CALLS_DOI"), "IsSupplementTo", calls["article_doi"])
        and not calls["calls_and_flight_exact_shared_individual_event_or_file_evidence"]
        and not calls["calls_license_overrides_flight_v6_terms"]
    )


def verify():
    flight, calls = REVIEW["flight_events"], REVIEW["calls_supplement"]
    reconciled = REVIEW["baseline_scope_reconciliation"]
    wrong_license = deepcopy(flight)
    wrong_license["concept_terms_override_exact_release"] = True
    wrong_audio = deepcopy(calls)
    wrong_audio["sound_recording_is_a_separately_listed_file"] = True
    wrong_embedded = deepcopy(calls)
    wrong_embedded["whether_docx_contains_embedded_audio_verified"] = True
    wrong_input_relation = deepcopy(calls)
    wrong_input_relation["calls_and_flight_exact_shared_individual_event_or_file_evidence"] = True
    checks = {
        "fixed_public_sources_head_limits_and_actual_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(RECORDS) == set(SOURCES)
            and Counter(row["status"] for row in RECORDS.values()) == {200: 12, 302: 1}
            and all((RECORDS[key]["method"], RECORDS[key]["url"]) == source[:2] for key, source in SOURCES.items())
            and all(re.fullmatch(r"[0-9a-f]{64}", row["metadata_sha256"])
                    for row in RECORDS.values() if row["method"] == "GET")
            and all("metadata_sha256" not in row for row in RECORDS.values() if row["method"] == "HEAD")
        ),
        "flight_version_six_rights_diverge_from_concept_registry": flight_scope(flight) and flight_manifest_matches(flight),
        "calls_versioned_doi_nonversioned_alias_and_license": (
            calls["archive_doi"] == observed("CALLS_FIGSHARE")["doi"] == observed("CALLS_DOI")["doi"]
            and calls["release_version"] == observed("CALLS_FIGSHARE")["version"] == 2
            and str(calls["release_version"]) == observed("CALLS_DOI")["version"]
            and calls["publisher_released"] == observed("CALLS_FIGSHARE")["published_date"]
            and calls["nonversioned_registry_alias"] == observed("CALLS_ALIAS")["doi"]
            and has_relation(observed("CALLS_DOI"), calls["alias_registered_relation"], calls["nonversioned_registry_alias"])
            and calls["archive_licence"] == observed("CALLS_DOI")["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
            and observed("CALLS_FIGSHARE")["license"]["name"] == "CC BY 4.0"
        ),
        "calls_has_one_declared_word_document_without_inference_about_embedded_objects": call_outer_object_scope(calls),
        "paper_scope_and_exact_study_archive_conflation_rejected": publication_scope(flight, calls),
        "batch34_old_wording_still_present_in_pinned_baseline": (
            len(reconciled) == 2 and all(entry["before_literal"] in subprocess.check_output(
                ["git", "show", f"{BASELINE}:{entry['path']}"], cwd=ROOT, text=True) for entry in reconciled)
            and all("DOCX" in entry["proposed_refinement"] for entry in reconciled)
        ),
        "negative_examples_reject_audio_listing_embedded_audio_claim_license_and_provenance_transfer": (
            not flight_scope(wrong_license) and not call_outer_object_scope(wrong_audio)
            and not call_outer_object_scope(wrong_embedded) and not publication_scope(flight, wrong_input_relation)
        ),
        "no_payload_sensitive_records_or_gate_change": (
            REVIEW["related_mapping_indices"] == [62, 64] and REVIEW["scientific_cases_reviewed"] == 2
            and REVIEW["limits"]["g2"] == "open" and not REVIEW["limits"]["historical_mapping_changed"]
            and not REVIEW["limits"]["formal_admission"]
            and all(REVIEW["limits"][name] == RECEIPTS[name] == 0 for name in (
                "research_payload_requests", "archive_video_names_retained", "sensitive_observation_fields_retained"))
            and re.search(r'"(?:geoLocations|latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
