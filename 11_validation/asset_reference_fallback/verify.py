#!/usr/bin/env python3
"""Replay the offline consistency checks for saved fallback-reference observations."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main():
    manifest = load("review.json")
    receipts = load("receipts.json")
    sources = receipts["sources"]
    jrc = manifest["jrc"]
    usgs = manifest["usgs"]
    footprint_candidates = [
        row["item_id"]
        for row in sources["REF-08"]["scenes"]
        if row["all_four_window_corners_inside"] is True
        and row["acquired"].startswith("2021-")
        and row["platform"] == "LANDSAT_8"
        and row["tier"] == "T1"
    ]
    bounds = sources["REF-03"]["collection_extent"]["spatial"]["bbox"][0]
    west, south, east, north = manifest["target"]["nominal_bbox_crs84"]
    checks = {
        "catalogue_and_document_sources_responded": all(
            row["status"] == 200 for ident, row in sources.items() if ident != "REF-06"
        ),
        "fixed_collection_and_annual_band": (
            sources["REF-03"]["collection_id"] == jrc["id"]
            and sources["REF-03"]["band"]["name"] == jrc["target_band"]
            and sources["REF-03"]["band"]["gsd"] == [30]
            and jrc["year_selector"] == {"field": "year", "value": 2021}
        ),
        "nominal_overlap_only": (
            bounds[0] <= west <= east <= bounds[2] and bounds[1] <= south <= north <= bounds[3]
            and jrc["tile_valid_pixel_coverage"] is None
        ),
        "anonymous_runtime_blocker_preserved": sources["REF-06"]["status"] == 401,
        "selected_landsat_scenes_match": (
            footprint_candidates == usgs["selected_items"]
            and receipts["inspection_window_bbox_crs84"] == usgs["window_crs84"]
            and sources["REF-07"]["collection_id"] == usgs["collection"]
            and sources["REF-07"]["linked_policy"] == sources["REF-09"]["url"]
        ),
        "no_claim_of_equivalence_or_truth": (
            all(row["relation"] != "equivalent" for row in jrc["crosswalk"])
            and jrc["is_ground_truth"] is False
            and usgs["labelled_units"] is None
            and manifest["reference_eligible"] is False
        ),
        "documentation_only": manifest["dataset_payload_fetched"] is False and manifest["g3_accepted"] is False,
    }
    print(json.dumps({"checks": checks, "passed": all(checks.values())}, indent=2))
    return int(not all(checks.values()))


if __name__ == "__main__":
    raise SystemExit(main())
