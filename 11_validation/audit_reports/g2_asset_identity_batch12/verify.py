#!/usr/bin/env python3
"""Replay forestry and vertebrate trait identity checks with no external requests."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    audit = read("review.json")
    evidence = read("source_receipts.json")
    fao = audit["cases"]["FAOSTAT-FO"]
    elton = audit["cases"]["EltonTraits-1.0"]
    domain = evidence["FO-02"]["forest_domain"]
    header = evidence["FO-04"]
    collection = evidence["EL-01"]
    item = evidence["EL-04"]
    item_files = {file["name"]: file for file in item["files"]}
    barriers = {"EL-02": 404, "EL-07": 302, "EL-08": 302}
    checks = {
        "bounded_requests_and_open_redirects_recorded": (
            len(evidence) == 12
            and all(row["status"] == barriers.get(ident, 200) for ident, row in evidence.items())
        ),
        "fao_publisher_reference_year_and_use_terms": all(
            all(evidence[ident]["locators_found"].values()) for ident in ("FO-01", "FO-03")
        ),
        "fao_rolling_domain_matches_exact_distribution": (
            evidence["FO-02"]["matching_domain_count"] == 1
            and domain["DatasetCode"] == fao["database_domain"]
            and domain["DateUpdate"] == fao["catalogue_update"]
            and domain["FileRows"] == fao["registered_rows"]
            and domain["FileLocation"] == fao["distribution_url"] == header["actual_url"]
            and header["method"] == "HEAD"
            and header["headers"]["Content-Length"] == str(fao["head_bytes"])
            and "sha256" not in header
            and fao["exact_roundwood_production_subasset"] is None
            and fao["selected_row_reuse_verified"] is False
        ),
        "elton_collection_and_precise_child_resolved": (
            collection["doi"] == elton["collection_doi"] == evidence["EL-05"]["doi"]
            and collection["articles_count"] == len(evidence["EL-03"]["article_list"]) == 1
            and evidence["EL-03"]["article_list"][0]["id"] == item["id"]
            and item["doi"] == elton["data_item_doi"] == evidence["EL-06"]["doi"]
            and collection["version"] == elton["collection_version"] == item["version"] == elton["data_item_version"]
            and collection["references"] == item["references"] == ["https://doi.org/" + elton["primary_publication_doi"]]
        ),
        "elton_collection_and_item_rights_distinct": (
            evidence["EL-05"]["rightsList"][0]["rightsUri"] == elton["collection_licence_uri"]
            and evidence["EL-06"]["rightsList"][0]["rightsIdentifier"].casefold() == elton["data_item_licence"].casefold()
            and item["license"]["name"] == "CC0" and item["is_public"] and not item["is_embargoed"]
        ),
        "elton_scope_and_registered_components": (
            all(item["source_scope"].values()) and elton["animalia_broad_invertebrate_coverage"] is False
            and all(
                item_files[component["file"]]["id"] == component["id"]
                and item_files[component["file"]]["size"] == component["bytes"]
                and item_files[component["file"]]["computed_md5"] == component["registered_md5"]
                for component in elton["named_scientific_components"]
            )
            and evidence["EL-07"]["url"] == item_files["BirdFuncDat.txt"]["download_url"]
            and evidence["EL-08"]["url"] == item_files["MamFuncDat.txt"]["download_url"]
            and elton["payload_hash_verified"] is False
        ),
        "metadata_scope_without_admission": all(
            audit[field] is False for field in ("payload_downloaded", "formal_admission", "g2_approved")
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
