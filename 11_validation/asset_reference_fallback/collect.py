#!/usr/bin/env python3
"""Check fixed public catalogue/method endpoints and selected source footprints; no asset bytes."""

import hashlib
import json
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ESA = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf"
CATALOG = "https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr"
POLICY = (
    "https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/"
    "s3fs-public/atoms/files/Landsat_Data_Policy.pdf"
)
JRC = "https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory"
JRC_ASSET = "https://earthengine.googleapis.com/v1/projects/earthengine-public/assets/JRC/GSW1_4/YearlyHistory/2021"
JRC_STAC = "https://storage.googleapis.com/earthengine-stac/catalog/JRC/JRC_GSW1_4_YearlyHistory.json"
JRC_GUIDE = "https://storage.googleapis.com/global-surface-water/downloads_ancillary/DataUsersGuidev2021.pdf"
JRC_DISTRIBUTION = "https://global-surface-water.appspot.com/download"
TILE = [6, 0, 9, 3]
WINDOW = [6.45, 0, 6.85, 0.45]
QUERY = {
    "bbox": ",".join(str(n) for n in WINDOW),
    "datetime": "2021-01-01T00:00:00Z/2021-12-31T23:59:59Z",
    "sortby": "properties.eo:cloud_cover",
    "limit": 3,
}
SOURCES = {
    "REF-01": (ESA, 5 * 1024 * 1024),
    "REF-02": (JRC, 512 * 1024),
    "REF-03": (JRC_STAC, 64 * 1024),
    "REF-04": (JRC_GUIDE, 2 * 1024 * 1024),
    "REF-05": (JRC_DISTRIBUTION, 256 * 1024),
    "REF-06": (JRC_ASSET, 64 * 1024),
    "REF-07": (CATALOG, 128 * 1024),
    "REF-08": (CATALOG + "/items?" + urlencode(QUERY, safe=",:/"), 128 * 1024),
    "REF-09": (POLICY, 1024 * 1024),
}


def get_document(url, limit):
    row = {
        "method": "GET",
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
    }
    request = Request(url, headers={"User-Agent": "LifeScience-AI4S public evidence audit"})
    try:
        with urlopen(request, timeout=14) as response:
            row.update(status=response.status, final_url=response.url, media_type=response.headers.get_content_type())
            body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("documentation exceeds response limit")
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    except HTTPError as error:
        return dict(row, status=error.code, error=str(error)), None
    except (URLError, OSError, ValueError) as error:
        return dict(row, error=str(error)), None
    return row, body


def inside_polygon(x, y, polygon):
    inside = False
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            inside = not inside
    return inside


def inspect_scene(scene):
    data = scene["properties"]
    west, south, east, north = WINDOW
    footprint = scene["geometry"]["coordinates"][0]
    corners = [(west, south), (west, north), (east, south), (east, north)]
    return {
        "item_id": scene["id"],
        "item_url": next(link["href"] for link in scene["links"] if link["rel"] == "self"),
        "acquired": data["datetime"],
        "platform": data["platform"],
        "tier": data["landsat:collection_category"],
        "cloud_cover_percent_full_scene": data["eo:cloud_cover"],
        "bbox": scene["bbox"],
        "geometry": scene["geometry"],
        "all_four_window_corners_inside": all(inside_polygon(x, y, footprint) for x, y in corners),
    }


def main():
    result = {"scope": "public_documentation_and_metadata_only", "target_bbox_crs84": TILE,
              "inspection_window_bbox_crs84": WINDOW, "sources": {}}
    for ident, (url, limit) in SOURCES.items():
        receipt, body = get_document(url, limit)
        result["sources"][ident] = receipt
        if body is None:
            continue
        if ident == "REF-03":
            stac = json.loads(body)
            receipt["collection_id"] = stac["id"]
            receipt["collection_extent"] = stac["extent"]
            receipt["license_field"] = stac["license"]
            receipt["license_terms"] = next(link["href"] for link in stac["links"] if link["rel"] == "license")
            receipt["band"] = stac["summaries"]["eo:bands"][0]
        if ident == "REF-07":
            stac = json.loads(body)
            receipt.update(collection_id=stac["id"], linked_policy=stac["license"])
        if ident == "REF-08":
            stac = json.loads(body)
            receipt.update(
                matched_items=stac.get("numberMatched"),
                returned_items=stac.get("numberReturned"),
                scenes=[inspect_scene(scene) for scene in stac["features"]],
            )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
