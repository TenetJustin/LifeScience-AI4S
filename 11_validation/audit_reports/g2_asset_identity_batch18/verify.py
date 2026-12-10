#!/usr/bin/env python3
"""Replay two graph release identities and leave unsigned payload claims separate."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def relation(row, kind, target):
    return any(entry["relationType"] == kind and entry["relatedIdentifier"] == target
               for entry in row["relatedIdentifiers"])


def license_present(row, expected):
    return any(entry.get("rightsIdentifier", "").casefold() == expected.casefold() for entry in row["rightsList"])


def verify():
    outcome = read("review.json")
    receipts = read("source_receipts.json")
    ob = outcome["cases"]["OpenBiodiv-LOD"]
    kw = outcome["cases"]["KnowWhereGraph-Seed"]
    ob_registry = receipts["OB-04"]
    ob_repo = receipts["OB-03"]
    ob_file = ob_repo["files"][0]
    kw_repo = receipts["KW-01"]
    kw_registry = receipts["KW-03"]
    kw_file = kw_repo["published_files"][0]
    exception_status = {"OB-06": 404, "KW-06": 302}
    checks = {
        "source_responses_and_known_exceptions": len(receipts) == 13 and all(
            row["status"] == exception_status.get(ident, 200) for ident, row in receipts.items()
        ),
        "publisher_names_data_doi_and_publication_is_separate": (
            ob["actual_graph_release_doi"] in receipts["OB-01"]["publisher_named_download"]
            and receipts["OB-01"]["article_doi"].casefold() == ob["original_publication_doi"].casefold()
            and receipts["OB-02"]["doi"].casefold() == ob["original_publication_doi"].casefold()
            and receipts["OB-02"]["resource_type"] == "Journal article"
            and all(item["key"].endswith(".pdf") for item in receipts["OB-02"]["files"])
        ),
        "ob_graph_and_formal_predecessor_distinct": (
            ob_registry["doi"] == ob_repo["doi"] == ob["actual_graph_release_doi"]
            and ob_registry["version"] == ob_repo["version"] == ob["released_version"]
            and ob_repo["graph_dump_date_stated"]
            and ob_repo["publication_date"] == ob["publication_date"]
            and ob_repo["license"].casefold() == ob["licence"].casefold()
            and license_present(ob_registry, ob["licence"])
            and relation(ob_registry, "IsNewVersionOf", ob["previous_graph_release_doi"])
            and relation(ob_registry, "IsVersionOf", ob["actual_graph_concept_doi"])
            and relation(receipts["OB-05"], "IsVersionOf", ob["previous_graph_concept_doi"])
            and ob["actual_graph_concept_doi"] != ob["previous_graph_concept_doi"]
        ),
        "ob_head_has_documented_length_not_content_checksum": (
            receipts["OB-07"]["method"] == "HEAD" and receipts["OB-07"]["status"] == ob["anonymous_head_status"]
            and receipts["OB-07"]["url"] == ob_file["links"]["self"]
            and receipts["OB-07"]["response_headers"]["Content-Length"] == str(ob["registered_bytes"])
            and ob_file["size"] == ob["registered_bytes"]
            and ob_file["checksum"] == ob["registered_checksum"] and ob_file["key"] == ob["archive"]
        ),
        "seed_release_and_licence_sources_separately_confirmed": (
            kw_repo["doi"] == kw_registry["doi"] == kw["seed_doi"]
            and kw_repo["version"] == kw["figshare_release"] and receipts["KW-02"]["catalogue_versions"] == [1]
            and kw_repo["published_date"].startswith(kw["published_date"])
            and kw_repo["license"]["name"] is None == kw["figshare_license_field"]
            and license_present(kw_registry, kw["datacite_license"])
            and license_present(receipts["KW-04"], kw["datacite_license"])
            and relation(kw_registry, "IsIdenticalTo", kw["record_without_version_suffix"])
        ),
        "seed_302_does_not_supply_payload_observation": (
            kw_file["name"] == kw["archive"] and kw_file["size"] == kw["registered_bytes"]
            and kw_file["computed_md5"] == kw["registered_checksum"]
            and receipts["KW-06"]["url"] == kw_file["download_url"] and receipts["KW-06"]["method"] == "HEAD"
            and receipts["KW-06"]["status"] == kw["anonymous_head_status"]
            and kw["actual_archive_bytes_observed"] is None
            and receipts["KW-05"]["DOI"] == kw["related_paper_doi"]
            and kw["exact_release_relation_to_related_paper"] is None and kw["production_graph_identity"] is None
        ),
        "no_gate_admission_or_semantic_approval": all(
            outcome[field] is False for field in (
                "payload_fetched", "checksum_independently_computed", "formal_admission", "g2_approved"
            )
        ) and ob["independent_cross_track_scope_verified"] is False
        and kw["independent_cross_track_scope_verified"] is False,
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
