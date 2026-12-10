#!/usr/bin/env python3
"""Capture only reviewed cells from the official ANZSRC classification workbook."""

import json
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen

from openpyxl import load_workbook

OFFICIAL_WORKBOOK = (
    "https://www.abs.gov.au/statistics/classifications/"
    "australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx"
)
MAX_BYTES = 750_000
VERSION = "ANZSRC 2020 / 2025-10-24"
VISIBLE_CELLS = {
    "Contents": ("A2", "A4"),
    "Table 3": ("B24", "C24", "C31", "D31", "B68", "C68", "C69", "D69", "C70", "D70", "C74", "D74"),
    "Table 4": ("B12", "C12", "D12", "B16", "C16", "D16"),
}
EXCERPTED_CELLS = {
    "Table 4!E12": ("a)", "b)", "d)"),
    "Table 4!E16": ("b)",),
}


def get_workbook():
    retrieval = datetime.now(timezone.utc).isoformat()
    with urlopen(OFFICIAL_WORKBOOK, timeout=15) as response:
        content = response.read(MAX_BYTES + 1)
        if len(content) > MAX_BYTES:
            raise ValueError("The official classification workbook exceeds the snapshot read limit")
        return content, {
            "requested_url": OFFICIAL_WORKBOOK,
            "effective_url": response.geturl(),
            "retrieved_utc": retrieval,
            "http_status": response.status,
            "bytes": len(content),
            "response_sha256": sha256(content).hexdigest(),
        }


def selected_cells(content):
    workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    try:
        cells = {
            f"{sheet}!{address}": workbook[sheet][address].value
            for sheet, addresses in VISIBLE_CELLS.items()
            for address in addresses
        }
        exclusions = {}
        for locator, prefixes in EXCERPTED_CELLS.items():
            sheet, address = locator.split("!")
            value = workbook[sheet][address].value
            lines = [line.strip() for line in value.splitlines() if line.strip().startswith(prefixes)]
            if len(lines) != len(prefixes):
                raise ValueError(f"Requested exclusion clauses were not uniquely located in {locator}")
            exclusions[locator] = {
                "whole_cell_sha256": sha256(value.encode("utf-8")).hexdigest(),
                "reviewed_clauses": lines,
            }
        return {"selected_cells": cells, "selected_exclusions": exclusions}
    finally:
        workbook.close()


def main():
    body, source = get_workbook()
    result = {
        "authority_id": "ANZSRC-FOR-XLSX",
        "publisher": "Australian Bureau of Statistics / Stats NZ",
        "version": VERSION,
        "source": source,
        **selected_cells(body),
        "retention": "Official table coordinates and selected non-operational classification excerpts only.",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
