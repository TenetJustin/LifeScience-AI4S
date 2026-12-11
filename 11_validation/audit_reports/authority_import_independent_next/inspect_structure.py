"""Audit original ABS workbook structure, keeping only scoped names and structural observations."""

import hashlib
import io
import json
import re
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from openpyxl import load_workbook


BASELINE = "0bc80a715e31709b5e26daa6e50b83fb62ab3d00"
ABS = "https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/"
SOURCES = {
    "crosswalk": ABS + "anzsrc2020for_ford_correspondence.xlsx",
    "current_for": ABS + "anzsrc2020_for.xlsx",
}
SCOPED_CODES = {"410103", "410401", "450901"}
FORD_CODE = re.compile(r"([1-6]\.\d+)\s+.+")
GROUP_CODE = re.compile(r"(\d{4})\s+.+")
FIELD_CODE = re.compile(r"(\d{6})\s+(.+)")


def fetch(item):
    key, url = item
    request = urllib.request.Request(url, headers={"User-Agent": "LifeScience-AI4S independent source audit"})
    with urllib.request.urlopen(request, timeout=18) as response:
        raw = response.read()
        receipt = {
            "url": url,
            "effective_url": response.url,
            "http_status": response.status,
            "retrieved_at": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    return key, (receipt, load_workbook(io.BytesIO(raw), data_only=False))


def normalize(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def current_fields(sheet):
    result = {}
    parent = None
    for row in sheet.iter_rows(min_col=2, max_col=4):
        group, code, label = row
        if isinstance(group.value, int) and 1000 <= group.value <= 9999:
            parent = str(group.value)
        if isinstance(code.value, int) and 100000 <= code.value <= 999999 and isinstance(label.value, str):
            result[str(code.value)] = (label.value, parent, code.coordinate)
    return result


def scan(table):
    active = None
    blocks = []
    resets = []
    tails = []
    groups = set()
    observations = []
    errors = []
    for row in table.iter_rows(min_row=9, max_col=7):
        a, b, _, d, e, f, _ = row
        if a.value is not None:
            active = None
            resets.append(a.row)
        if b.value is not None:
            matched = FORD_CODE.fullmatch(str(b.value).strip())
            active = (matched[1], b.coordinate) if matched else None
            if active is not None:
                blocks.append(list(active))
            else:
                tails.append(b.coordinate)
        if d.value is not None:
            group = GROUP_CODE.fullmatch(str(d.value).strip())
            if group and active:
                groups.add((active[0], group[1]))
        for cell in (e, f):
            value = cell.value
            if value is None:
                continue
            parsed = FIELD_CODE.fullmatch(value.strip()) if isinstance(value, str) and cell.data_type == "s" else None
            if not parsed or not active:
                errors.append({"cell": cell.coordinate, "data_type": cell.data_type, "has_block": bool(active)})
                continue
            observations.append((active, cell, parsed[1], parsed[2], d.value is not None))
    return blocks, resets, tails, groups, observations, errors


def compare(observations, current, groups):
    counter_ids = {}
    recorded = []
    for (target, block), cell, code, raw_label, has_group_here in observations:
        token = counter_ids.setdefault(code, f"K{len(counter_ids) + 1:03d}")
        current_entry = current.get(code)
        if current_entry is None:
            endpoint_status = "code_missing"
            current_parent_listed = None
            current_locator = None
        else:
            current_label, parent, current_locator = current_entry
            endpoint_status = "label_matched" if normalize(raw_label) == normalize(current_label) else "label_changed"
            current_parent_listed = (target, parent) in groups
        entry = {
            "field_key": token,
            "cell": cell.coordinate,
            "source_data_type": cell.data_type,
            "block": block,
            "ford": target,
            "direction": "include" if cell.column_letter == "E" else "exclude",
            "group_cell_nonempty": has_group_here,
            "padded": cell.value != cell.value.strip(),
            "current_endpoint": endpoint_status,
            "current_parent_in_same_block": current_parent_listed,
        }
        if endpoint_status != "label_matched" or code in SCOPED_CODES:
            entry["field_code"] = code
        if code in SCOPED_CODES:
            entry["source_label"] = raw_label
            entry["current_label_locator"] = current_locator
        recorded.append(entry)
    return recorded


def main():
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        documents = dict(pool.map(fetch, SOURCES.items()))
    original = documents["crosswalk"][1]
    table = original["Table 1"]
    current = documents["current_for"][1]
    blocks, resets, tails, groups, observations, errors = scan(table)
    print(json.dumps({
        "baseline": BASELINE,
        "sources": {key: receipt for key, (receipt, _) in documents.items()},
        "crosswalk_version_label": original["Contents"]["A3"].value,
        "partial_rule_text": original["Contents"]["B10"].value,
        "current_for_version_label": current["Contents"]["A4"].value,
        "table": table.title,
        "headers": {cell.coordinate: cell.value for cell in table[8][:7]},
        "merged_ranges": sorted(str(span) for span in table.merged_cells.ranges),
        "note_text_locations": [cell[0].coordinate for cell in table.iter_rows(min_row=9, min_col=7, max_col=7) if cell[0].value],
        "dimensions_reported": table.calculate_dimension(),
        "ford_blocks": blocks,
        "section_start_rows": resets,
        "nontrackable_b_footer": tails,
        "field_cells": compare(observations, current_fields(current["Table 3"]), groups),
        "unparsed_field_cells": errors,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
