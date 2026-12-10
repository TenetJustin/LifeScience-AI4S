"""Rebuild selected GB/T 13745-2009 page images from archived official preview tiles."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "07_evidence/evidence_registry.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--pages", nargs="+", required=True, type=int, help="Zero-based official viewer IDs")
    args = parser.parse_args()
    records = json.loads(REGISTRY.read_bytes())["evidence"]
    html_path = next(row["path"] for row in records if row["id"] == "GB-ONLINE")
    html = (ROOT / html_path).read_text()
    pages = {
        int(index): (tile, body) for index, tile, body in re.findall(
            r'<div id="([0-9]+)" class="page" bg="([^"]+)"[^>]*>(.*?)</div>', html, re.S)
    }
    assets = {
        parse_qs(urlsplit(row["source_url"]).query)["fileName"][0]: ROOT / row["path"]
        for row in records if row["role"] == "official_preview_asset"
    }
    if len(pages) != 105 or len(assets) != 26:
        raise ValueError("Expected 105 pages and 26 official preview graphics")
    args.output.mkdir(parents=True, exist_ok=True)
    for index in args.pages:
        tile, body = pages[index]
        pieces = re.findall(r'<span class="pdfImg-(\d)-(\d)" style="background-position: -(\d+)px -(\d+)px;"', body)
        if not pieces:
            raise ValueError(f"No preview geometry for page {index}")
        page = Image.new("RGB", (2320, 3280), "white")
        with Image.open(assets[unquote(tile)]) as source:
            for x, y, dx, dy in (map(int, part) for part in pieces):
                crop = source.crop((dx, dy, dx + 232, dy + 328)).convert("RGBA")
                page.paste(crop, (x * 232, y * 328), crop.getchannel("A"))
        path = args.output / f"GB-{index:03}.png"
        page.save(path)
        print(f"official viewer ID {index}: {path}")


if __name__ == "__main__":
    main()
