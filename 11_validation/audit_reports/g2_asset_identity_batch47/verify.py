"""Replay LoveDA release context and the author and upstream rights evidence."""

from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, COMMITS, REPO, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(name):
    return ROWS[name]["observed"]


def relation(record, label, identifier):
    return any(row["relationType"] == label and row["relatedIdentifier"] == identifier for row in record["relatedIdentifiers"])


def release_scope(case):
    zenodo = observed("ZENODO_EXACT")
    history = observed("ZENODO_HISTORY")
    exact = observed("DATACITE_EXACT")
    concept = observed("DATACITE_CONCEPT")
    return (
        case["exact_doi"] == zenodo["doi"] == exact["doi"]
        and case["concept_doi"] == zenodo["conceptdoi"] == concept["doi"]
        and relation(exact, "IsVersionOf", case["concept_doi"]) and relation(concept, "HasVersion", case["exact_doi"])
        and zenodo["description_links_author_project"] and observed("GITHUB_REPOSITORY")["html_url"] == REPO
        and case["displayed_issued"] == zenodo["issued"] == exact["dates"][0]["date"]
        and case["record_created_utc"] == zenodo["created"] == history["entries"][0]["created"]
        and case["record_updated_utc"] == zenodo["updated"]
        and case["datacite_exact_record_metadata_update"] == exact["updated"]
        and case["record_api_revision"] == zenodo["revision"] == 12
        and case["public_version_count"] == history["count"] == 1 and not case["record_api_revision_is_public_archive_release_count"]
        and case["explicit_version_label"] is zenodo["version"] is exact["version"] is None
        and case["structured_registry_license"] == zenodo["structured_license"] == exact["rightsList"][0]["rightsIdentifier"]
        and exact["rightsList"][0]["rightsIdentifier"] == concept["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
        and case["record_author_description_license"] == "CC BY-NC-SA 4.0"
        and zenodo["description_marks_commercial_prohibition"] and zenodo["description_marks_nc_sa"]
        and not case["licence_change_timestamp_verified"]
    )


def pinned_readme(label, date):
    ref = COMMITS[label][1]
    expected = observed("COMMIT_" + label)["pinned_readme_commits"]
    readme = observed("README_" + label)
    return (
        expected == [{"sha": ref, "committer_utc": date}] and readme["path"] == "README.md"
        and readme["html_url"] == f"{REPO}/blob/{ref}/README.md"
        and re.fullmatch(r"[a-f0-9]{40}", readme["sha"]) is not None
    )


def author_timeline(case):
    on_deposit = datetime.fromisoformat(case["deposit_day_checked_utc"])
    deposit = datetime.fromisoformat(REVIEW["release"]["record_created_utc"])
    return (
        pinned_readme("BEFORE_ISSUED", case["initial_checked_utc"])
        and pinned_readme("DEPOSIT_DAY", case["deposit_day_checked_utc"])
        and pinned_readme("RECENT_PIN", case["recent_checked_utc"])
        and not any(observed("README_BEFORE_ISSUED")["selected_notice_anchors"].values())
        and all(observed("README_DEPOSIT_DAY")["selected_notice_anchors"].values())
        and all(observed("README_RECENT_PIN")["selected_notice_anchors"].values())
        and not case["initial_checked_contains_exact_archive_terms"]
        and case["deposit_day_snapshot_has_exact_doi_and_nc_sa"] and case["recent_snapshot_has_exact_doi_and_nc_sa"]
        and deposit.date() == on_deposit.date() and int((on_deposit - deposit).total_seconds()) == case["deposit_day_seconds_after_zenodo_creation"] == 628
        and not case["first_editorial_addition_or_historic_legal_effect_determined"]
    )


def origin_and_permission(case):
    notice = observed("GOOGLE_CURRENT_GUIDELINES")
    datasheet = observed("ZENODO_EXACT")["official_datasheet_entry"]
    head = ROWS["DATASHEET_HEAD"]
    return (
        case["author_lists_google_earth_current_guidelines"]
        and case["guidelines_restrict_commercial_or_promotional_use"] and case["guidelines_require_attribution"]
        and all(notice.values())
        and not case["specific_imagery_coverage_and_original_archive_permissions_proven"]
        and not case["publication_or_zenodo_rights_field_overrides_author_restriction"]
        and case["github_repo_license_endpoint_status"] == ROWS["GITHUB_LICENSE_PROBE"]["status"] == 404
        and observed("GITHUB_REPOSITORY")["license"] is None
        and datasheet == [{"name": "Datasheet.pdf", "bytes": 828005, "url": head["url"]}]
        and head["status"] == 200 and head["method"] == "HEAD" and int(head["headers"]["Content-Length"]) == 828005
        and not case["actual_datasheet_bytes_read"] and case["license_conflict_unresolved"]
    )


def rejects(predicate, obj, key, value):
    modified = deepcopy(obj)
    modified[key] = value
    return not predicate(modified)


def verify():
    release, dates, rights, limits = (REVIEW[key] for key in ("release", "dated_author_statements", "upstream_rights", "limits"))
    prior = subprocess.check_output(["git", "show", f"{BASELINE}:{REVIEW['prior_case']}"], cwd=ROOT, text=True)
    return {
        "fixed_allowlist_and_observed_redirects_statuses": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE and set(ROWS) == set(SOURCES)
            and Counter(row["status"] for row in ROWS.values()) == {200: 14, 302: 2, 404: 1}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == entry[:2] for key, entry in SOURCES.items())
            and all(row["url"] == row["effective_url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET" and row["status"] == 200)
                    for row in ROWS.values())
            and ROWS["EXACT_DOI_HEAD"]["headers"]["Location"] == "https://zenodo.org/record/5706578"
            and ROWS["CONCEPT_DOI_HEAD"]["headers"]["Location"] == "https://zenodo.org/record/5706577"
        ),
        "one_release_and_registry_record_revision_separate": release_scope(release),
        "earlier_deposit_day_and_current_author_terms": author_timeline(dates),
        "upstream_licence_scope_and_pdf_metadata_only": origin_and_permission(rights),
        "negative_examples_reject_equivalence_retroactivity_or_override": (
            rejects(release_scope, release, "record_api_revision_is_public_archive_release_count", True)
            and rejects(author_timeline, dates, "first_editorial_addition_or_historic_legal_effect_determined", True)
            and rejects(origin_and_permission, rights, "publication_or_zenodo_rights_field_overrides_author_restriction", True)
        ),
        "no_scientific_asset_or_gate_changes": (
            "LoveDA" in prior and observed("CONFERENCE_RECORD")["conference_title_linked_to_same_project"]
            and limits["archive_data_model_or_imagery_requests"] == RECEIPTS["archive_data_model_or_imagery_requests"] == 0
            and not limits["redirects_followed"] and not RECEIPTS["redirects_followed"]
            and not any(limits[key] for key in ("programme_or_operational_content_retained", "location_or_observation_values_retained",
                                                "historical_mapping_changed", "formal_admission"))
            and limits["g2"] == limits["g3"] == "open"
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
