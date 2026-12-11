"""Verify source and prior-scope identity without reading scientific data payloads."""

import argparse
import csv
import hashlib
import html
import io
import json
import re
import subprocess
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
PREFIX = "01_research/phase_05/"
RECEIPTS = json.loads((DIRECTORY / "evidence_receipts.json").read_text(encoding="utf-8"))
BASELINE = RECEIPTS["baseline"]
SOURCES = {row["source_id"]: row for row in RECEIPTS["sources"]}
ANCHORS = {row["id"]: row for row in RECEIPTS["anchors"]}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def fixed(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def psv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="|"))


def historical_review(batch, identity):
    raw = fixed(f"{PREFIX}specialist_batch{batch}/adjudications.psv")
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="|")
    return next(row for row in rows if row["demand_id"] == identity)


def check_rows():
    baseline = {row["demand_id"]: row for row in map(json.loads, fixed(
        PREFIX + "specialist/registry.jsonl").splitlines())}
    require(len(baseline) == 698, "original DREQ identities")
    decisions = psv(DIRECTORY / "adjudications.psv")
    rechecks = psv(DIRECTORY / "independent_rechecks.psv")
    require(len(decisions) == 1 and len(rechecks) == 2, "consolidation scope")
    decision = decisions[0]
    require(decision["demand_id"] == "DREQ-0690" and
            decision["evidence_state"] == historical_review(54, "DREQ-0690")["evidence_state"]
            == "limited_evidence_pending", "preserve prior pending graph status")
    original = baseline[decision["demand_id"]]
    require(original["admission"] == "candidate_only" and
            original["evidence_state"] == "source_locator_with_bounded_scope" and
            original["type_disposition"] == decision["type_disposition"], "graph candidate baseline")
    rechecked = {row["demand_id"]: row for row in rechecks}
    require(rechecked["DREQ-0215"]["prior_evidence_state"] ==
            historical_review(50, "DREQ-0215")["evidence_state"] == "limited_evidence_pending",
            "recheck on previously pending fossil distance")
    require(rechecked["DREQ-0220"]["prior_evidence_state"] ==
            baseline["DREQ-0220"]["evidence_state"] == "focused_source_interpretation",
            "recheck not counted against original focused scope")
    require(all(row["counted_as_new_scope"] == "false" for row in rechecks),
            "rechecks outside scope tally")
    attached = set()
    for row in decisions + rechecks:
        source_ids = row["source_anchor_ids"].split(",")
        require(all(row.values()) and len(source_ids) == len(set(source_ids)) and
                set(source_ids) <= ANCHORS.keys(), row["demand_id"])
        attached.update(source_ids)
    require(attached == ANCHORS.keys(), "all supplied anchors are tied to the reviewed questions")
    previous = json.loads(fixed("11_validation/audit_reports/g2_scope_coverage_batch55.json"))
    require(previous["supplemental_scopes_verified_by_adjudications"] == 245 and
            previous["scopes_requiring_supplement"] == 204, "verified previous coverage baseline")
    return {
        "adjudication_ids": [decision["demand_id"]],
        "independent_unscored_rechecks": sorted(rechecked),
        "new_focused_evidence": 0, "prior_partial_scope_total": 245, "remaining_scope_evidence": 204,
        "formal_admissions": 0,
    }


def check_sources(cache):
    require(len(SOURCES) == len(RECEIPTS["sources"]) == 3, "unique sources")
    require(len(ANCHORS) == len(RECEIPTS["anchors"]) == 8 and
            {item["source_id"] for item in ANCHORS.values()} == SOURCES.keys(), "unique anchor IDs")
    bodies = {}
    for source_id, source in SOURCES.items():
        require(source["status_code"] == 200 and source["edition"] and
                re.fullmatch(r"[0-9a-f]{64}", source["sha256"]), source_id)
        if cache:
            raw = (cache / source["cache_name"]).read_bytes()
            require(len(raw) == source["bytes"] and
                    hashlib.sha256(raw).hexdigest() == source["sha256"], source_id)
            bodies[source_id] = raw
    if cache:
        for anchor in ANCHORS.values():
            source_id = anchor["source_id"]
            where = anchor["locator"]
            marker = anchor["nearby_text"]
            if source_id == "FIGSHARE-KWG":
                article = json.loads(bodies[source_id])
                if where == "files length":
                    require(str(len(article["files"])) == marker, anchor["id"])
                else:
                    require(article["doi"] == marker and
                            article["version"] == 1 and article["defined_type_name"] == "dataset", anchor["id"])
                continue
            text = bodies[source_id].decode("utf-8")
            start = text.find(f'id="{where}"')
            if start == -1:
                start = text.find(where)
            require(start >= 0, anchor["id"])
            extent = 6500 if where == "Sec7" else 4300
            window = text[start:start + extent]
            plain = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", window)).split())
            require(marker in plain, anchor["id"])

    notes = json.loads((DIRECTORY / "retrieval_notes.json").read_text(encoding="utf-8"))
    require(len(notes) == 3 and notes[0]["published_hits"] == 0 and
            notes[2]["status_code"] is None and
            set(notes[2]["substitute_anchor_ids"]) <= ANCHORS.keys(), "recorded discovery and request failure")
    return {
        "accepted_source_receipts": len(SOURCES), "registered_anchor_count": len(ANCHORS),
        "exact_raw_responses_replayed": len(bodies), "raw_anchor_matches": len(ANCHORS) if cache else 0,
        "recorded_discovery_or_blocked_responses": len(notes),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    result = {"baseline": BASELINE, "findings": check_rows(),
              "sources": check_sources(options.source_cache),
              "scientific_payloads_requested": 0, "g2": "open"}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
