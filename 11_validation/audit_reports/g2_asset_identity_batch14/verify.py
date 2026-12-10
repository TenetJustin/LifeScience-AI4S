#!/usr/bin/env python3
"""Check the captured GBIF archive and Retraction Watch artifact descriptions offline."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    data = read("review.json")
    sources = read("source_receipts.json")
    gbif = data["cases"]["GBIF-BACKBONE"]
    rw = data["cases"]["RETRACTION-WATCH"]
    gbif_registry = sources["GB-01"]
    gbif_doi = sources["GB-02"]
    gbif_edition = sources["GB-05"]
    gbif_alias = sources["GB-06"]
    rw_file = sources["RW-08"]
    rw_raw = sources["RW-09"]
    known_docs = ("GB-03", "GB-04", "RW-01", "RW-02", "RW-03", "RW-07")
    checks = {
        "metadata_and_only_four_head_requests": (
            len(sources) == 15 and sum(row["method"] == "HEAD" for row in sources.values()) == 4
            and all(row["status"] == 200 and "error" not in row for row in sources.values())
        ),
        "publisher_doc_and_agreement_locators": all(
            all(sources[ident]["locators_found"].values()) for ident in known_docs
        ),
        "gbif_checklist_and_licence_verified": (
            gbif_registry["key"] == gbif["dataset_key"]
            and gbif_registry["doi"] == gbif_doi["doi"] == gbif["conceptual_dataset_doi"]
            and gbif_registry["type"] == "CHECKLIST" and gbif_registry["subtype"] == "TAXONOMIC_AUTHORITY"
            and gbif_registry["pubDate"].startswith(gbif["archive_publisher_edition"])
            and gbif_doi["version"] is gbif["registered_version"] is None
            and gbif_doi["rightsList"][0]["rightsIdentifier"].casefold() == gbif["published_license"].casefold()
        ),
        "gbif_release_and_alias_headers_observed": (
            gbif_edition["resolved_url"] == gbif["archive_edition_url"]
            and gbif_alias["resolved_url"] == gbif["archive_alias_url"] == gbif_registry["endpoints"][0]["url"]
            and gbif_alias["headers"] == gbif_edition["headers"]
            and gbif_edition["headers"]["Content-Length"] == str(gbif["header_bytes"])
            and gbif["binary_equivalence_verified"] is False
        ),
        "rw_pinned_tree_matches_file_headers": (
            sources["RW-04"]["id"] == rw["project_id"]
            and sources["RW-05"]["id"] == rw["repository_commit"] == rw_file["headers"]["X-Gitlab-Commit-Id"]
            and sources["RW-05"]["title"].endswith(rw["snapshot_date"])
            and {"name": rw["file"], "id": rw["content_blob"], "type": "blob"}
            in sources["RW-06"]["repository_files"]
            and rw_file["headers"]["X-Gitlab-Blob-Id"] == rw["content_blob"]
            and rw_file["headers"]["X-Gitlab-Size"] == rw_raw["headers"]["Content-Length"] == str(rw["head_bytes"])
            and rw_file["headers"]["X-Gitlab-Content-Sha256"] == rw["registered_content_sha256"]
            and rw_file["headers"]["Content-Length"] != rw_file["headers"]["X-Gitlab-Size"]
        ),
        "rw_open_access_not_promoted_to_named_licence": (
            rw["dataset_specific_standard_license"] is None and rw["actual_content_hash_verified"] is False
            and rw["project_id_is_release_doi"] is False
            and all(row["name"] in {"README.md", rw["file"]} for row in sources["RW-06"]["repository_files"])
        ),
        "scope_without_admission": all(data[field] is False for field in
                                       ("payload_requested", "formal_admission", "g2_approved")),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
