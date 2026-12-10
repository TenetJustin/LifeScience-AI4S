"""Offline identity, provenance and scope assertions for the fixed receipts."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from collect import BASELINE, ENDPOINTS, ITEM_ID, PAPER_SHARE


ROOT = Path(__file__).resolve().parent
review = json.loads((ROOT / "review.json").read_text())
receipts = json.loads((ROOT / "source_receipts.json").read_text())
sources = {source["id"]: source for source in receipts["sources"]}


def source(key):
    return sources[key]["observed"]


def distribution_identified(item, manifest, head):
    return (
        item["file_id"] == manifest["id"]
        and item["name"] == manifest["name"]
        and item["bytes"] == manifest["size"]
        and item["figshare_md5"] == manifest["supplied_md5"] == manifest["computed_md5"]
        and re.fullmatch(r"[0-9a-f]{32}", item["figshare_md5"]) is not None
        and head["method"] == "HEAD"
        and head["url"] == manifest["download_url"]
        and head["status"] == item["head_redirect_status"]
        and head["followup_head_status"] == item["redirect_target_head_status"]
        and "metadata_sha256" not in head
        and "Location" not in head.get("headers", {})
    )


def map_boundary(item):
    return (
        item["arcgis_item_id"] == ITEM_ID == source("MAP_ITEM")["id"] == source("MAP_SERVICE")["serviceItemId"]
        and item["map_server_url"] == source("MAP_ITEM")["url"]
        and item["arcgis_item_access"] == source("MAP_ITEM")["access"] == "public"
        and item["service_access_field"] == source("MAP_SERVICE")["access"] == "SECURE"
        and item["capabilities"] == source("MAP_SERVICE")["capabilities"].split(",")
        and not item["export_tiles_allowed"] and not source("MAP_SERVICE")["exportTilesAllowed"]
        and not item["service_tiles_access_tested"]
        and item["service_license_declared"] is None and source("MAP_ITEM")["licenseInfo"] is None
        and item["layer_name"] == source("MAP_LAYER")["name"]
        and not item["layer_name_is_original_raster_release_version"]
        and item["service_reports_publication_link"] and source("MAP_ITEM")["cites_publisher_article"]
    )


def article_boundary(item):
    return (
        item["matching_title_and_full_author_list"]
        and item["doi"] == source("FIG_PAPER_CROSSREF")["DOI"]
        and item["paper_links_figshare_alias"] == PAPER_SHARE
        and PAPER_SHARE in source("FIG_PAPER")["literal_terms"]
        and item["paper_alias_http_status"] == sources["FIG_PAPER_SHARE"]["status"] == 403
        and not item["paper_formally_identifies_exact_v1"]
        and not source("FIG_PAPER")["contains_exact_figshare_version_doi"]
    )


def verify():
    flii = review["flii"]
    fig = review["fragmentation"]
    author = flii["author_distribution"]
    map_service = flii["visualization_service"]
    paper = fig["companion_article"]
    files = source("FIG_VERSION")["files"]
    fake_map = deepcopy(map_service)
    fake_map["layer_name_is_original_raster_release_version"] = True
    fake_paper = deepcopy(paper)
    fake_paper["paper_formally_identifies_exact_v1"] = True
    fake_file = deepcopy(fig["dataset_manifest"][0])
    fake_file["bytes"] += 1
    checks = {
        "fixed_sources_and_real_access_outcomes": (
            review["baseline"] == receipts["baseline"] == BASELINE
            and set(sources) == set(ENDPOINTS)
            and all((sources[key]["method"], sources[key]["url"]) == endpoint
                    for key, endpoint in ENDPOINTS.items())
            and Counter(item["status"] for item in sources.values()) == {200: 12, 302: 3, 403: 2, 404: 1}
        ),
        "flii_publication_correction_and_raster_form_remain_distinct": (
            flii["publication_doi"] == source("FLII_CROSSREF")["DOI"]
            and sources["FLII_CORRECTION"]["url"].endswith(flii["correction_doi"].split("/", 1)[1])
            and "The original version of this Article contained an error in Table 2" in source("FLII_CORRECTION")["literal_terms"]
            and source("FLII_AUTHOR")["links_to_form"] and author["submission_required_to_reveal_download"]
            and "Please fill to reveal global dataset download link" in source("FLII_FORM")["literal_terms"]
            and author["original_raster_version"] is author["original_raster_licence"] is author["original_raster_file_manifest"] is None
            and sources["GFW_PATH"]["status"] == 404
        ),
        "map_item_service_identity_and_read_only_boundaries": map_boundary(map_service),
        "figshare_version_and_file_manifests": (
            fig["version_doi"] == source("FIG_VERSION")["doi"] == source("FIG_DATACITE")["doi"]
            and fig["figshare_version"] == source("FIG_VERSION")["version"] == 1
            and fig["figshare_issued"] == source("FIG_VERSION")["published_date"]
            and len(files) == len(fig["dataset_manifest"]) == 3
            and all(distribution_identified(item, manifest, sources[f"FIG_OBJECT_{item['file_id']}"])
                    for item, manifest in zip(fig["dataset_manifest"], files))
        ),
        "figshare_rights_and_access_are_distinct": (
            fig["figshare_version_api_licence"] is source("FIG_VERSION")["license"]["name"] is None
            and fig["datacite_declared_rights"] == source("FIG_DATACITE")["rightsList"][0]["rightsIdentifier"] == "cc-by-4.0"
            and not fig["file_level_reuse_terms_verified"] and sources["FIG_PUBLIC"]["status"] == 403
        ),
        "paper_relationship_corroborated_without_exact_alias_resolution": (
            article_boundary(paper)
            and source("FIG_VERSION")["authors"] == source("FIG_PAPER_CROSSREF")["authors"]
            and re.sub(r"<[^>]+>", "", source("FIG_VERSION")["title"]) == source("FIG_PAPER_CROSSREF")["title"][0] == fig["title"]
        ),
        "negative_identity_promotions_and_invalid_sizes_rejected": (
            not map_boundary(fake_map) and not article_boundary(fake_paper)
            and not distribution_identified(fake_file, files[0], sources["FIG_OBJECT_40688258"])
        ),
        "no_payload_or_gate_state_change": (
            receipts["payload_requests"] == review["conclusion"]["dataset_payload_downloads"] == 0
            and receipts["form_submissions"] == review["conclusion"]["form_submissions"] == 0
            and review["mapping_index"] == 98 and review["conclusion"]["g2"] == "open"
            and not review["conclusion"]["asset_admission"]
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
