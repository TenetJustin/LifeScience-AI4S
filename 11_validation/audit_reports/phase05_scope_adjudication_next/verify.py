"""Replay the sampled Phase 05 scientific sufficiency and exclusion decisions."""

import argparse
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from html import unescape
from io import StringIO
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PHASE = "01_research/phase_05"
SUPPORTED = "focused_scope_candidate"
PENDING = "limited_evidence_pending"
INDEPENDENT = "independent_data_type_candidate"
SPLIT = "split_by_observation_unit_or_evidence"


def check_case(case, original, adjudication):
    verdict = case["result"]
    evidence = adjudication["evidence_state"]
    disposition = original["type_disposition"]
    eligible = {
        "type_boundary_supported": evidence == SUPPORTED and disposition == INDEPENDENT,
        "split_subscope_supported": evidence == SUPPORTED and disposition == SPLIT,
        "hold": evidence == PENDING,
    }
    if not eligible.get(verdict, False):
        raise ValueError("Scientific status conflicts with scoped evidence and original type disposition")
    if adjudication["type_disposition"] != disposition or original["admission"] != "candidate_only":
        raise ValueError("Original candidate status or type disposition changed")
    if not case["accepted_scope"] or not case["evidence_limit"]:
        raise ValueError("Scientific scope and remaining exclusion required")


def fixed(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def check_new_source(entry, cache):
    item = entry["extracted"]
    if entry["id"].startswith("CEN-"):
        assert item["measure_heading"].endswith("(umol/L)")
        assert item["comment_heading"].endswith("comment code")
        assert "imputed fill value" in item["analysis_note_quote"]
    elif entry["id"].startswith("MARINE-"):
        assert item["type"] == "Dataset" and item["relation"]["relationType"] == "IsSupplementTo"
    elif entry["id"] == "GROUP-RECORD":
        assert item["doi"] == "10.5281/zenodo.6989253" and item["version_field"] is None
    elif entry["id"] == "SERUM-ARTICLE":
        assert item["doi"] == "10.1111/j.1600-0897.1998.tb00389.x" and item["pmid"] == "9689362"
        assert "longitudinal study" in item["abstract_quote"]
    else:
        raise ValueError("Unexpected source identifier")
    if cache is None:
        return

    raw = (cache / entry["id"]).read_bytes()
    assert len(raw) == entry["response_bytes"] and sha256(raw).hexdigest() == entry["response_sha256"]
    if entry["id"].startswith("CEN-"):
        text = " ".join(unescape(re.sub(r"<[^>]+>", " ", raw.decode())).split())
        assert all(fragment in text for fragment in item.values())
    elif entry["id"].startswith("MARINE-"):
        metadata = json.loads(raw)["data"]["attributes"]
        assert item["doi"] == metadata["doi"] and item["relation"] in metadata["relatedIdentifiers"]
        assert item["year"] == metadata["publicationYear"]
    elif entry["id"] == "GROUP-RECORD":
        registry = json.loads(raw)
        assert registry["id"] == item["record_id"] and registry["doi"] == item["doi"]
        assert registry["metadata"].get("version") == item["version_field"]
        assert registry["metadata"]["publication_date"] == item["date"]
    else:
        matches = json.loads(raw)["resultList"]["result"]
        article, = [record for record in matches if record.get("doi") == item["doi"]]
        assert article["pmid"] == item["pmid"] and item["abstract_quote"] in article["abstractText"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    review = json.loads((HERE / "review.json").read_text())
    commit = review["baseline"]
    originals = {row["demand_id"]: row for row in (
        json.loads(line) for line in fixed(commit, f"{PHASE}/specialist/registry.jsonl").splitlines()
    )}
    source_list = json.loads((HERE / "source_receipts.json").read_text())["source_receipts"]
    sources = {entry["id"]: entry for entry in source_list}
    assert len(sources) == len(source_list) == 6
    for entry in sources.values():
        assert entry["status_code"] == 200 and entry["response_bytes"] > 0
        assert datetime.fromisoformat(entry["retrieved_at_utc"]).utcoffset() is not None
        assert re.fullmatch("[0-9a-f]{64}", entry["response_sha256"])
        assert entry["url"].startswith("https://") and entry["effective_url"].startswith("https://")
        check_new_source(entry, args.source_cache)

    cases = {item["demand_id"]: item for item in review["cases"]}
    assert len(cases) == len(review["cases"]) == 13
    assert {source for case in cases.values() for source in case["fresh_sources"]} == set(sources)
    inherited_anchors = set()
    samples = {}
    for number in sorted({case["batch"] for case in cases.values()}):
        directory = f"{PHASE}/specialist_batch{number}"
        table = fixed(commit, f"{directory}/adjudications.psv").decode()
        raw = json.loads(fixed(commit, f"{directory}/evidence_receipts.json"))
        anchors = {anchor["id"]: anchor for anchor in raw["anchors"]}
        registered_sources = {entry["source_id"] for entry in raw["sources"]}
        adjudications = {row["demand_id"]: row for row in csv.DictReader(StringIO(table), delimiter="|")}
        local_ids = {key for key, case in cases.items() if case["batch"] == number}
        assert local_ids == set(adjudications)
        for key in local_ids:
            adjudication = adjudications[key]
            check_case(cases[key], originals[key], adjudication)
            anchor_ids = adjudication["source_anchor_ids"].split(",")
            assert all(anchors[aid]["source_id"] in registered_sources and anchors[aid]["locator"]
                       for aid in anchor_ids)
            inherited_anchors.update((number, aid) for aid in anchor_ids)
            samples[key] = adjudication

    demand_pairs = set()
    for row in review["reviewed_comparisons"]:
        keys = tuple(sorted(row["demand_ids"]))
        assert 2 <= len(keys) == len(set(keys)) and set(keys) <= set(cases)
        assert keys not in demand_pairs and row["relation"] and row["boundary"]
        demand_pairs.add(keys)
    assert len(demand_pairs) == 5
    diagnoses = Counter(case["result"] for case in cases.values())
    assert diagnoses == {"type_boundary_supported": 6, "split_subscope_supported": 2, "hold": 5}
    assert review["limits"] == {"formal_type_admissions": 0, "real_row_verifications": 0,
                                "registry_changed": False, "g2": "open"}
    negatives = {
        "promote_pending_to_type": ("DREQ-0587", {"result": "type_boundary_supported"}),
        "promote_split_to_complete_type": ("DREQ-0608", {"result": "type_boundary_supported"}),
        "discard_scope_limit": ("DREQ-0088", {"evidence_limit": ""}),
    }
    for name, (key, patch) in negatives.items():
        try:
            check_case({**cases[key], **patch}, originals[key], samples[key])
        except ValueError:
            continue
        raise AssertionError(f"Invalid scientific admission passed: {name}")
    print(json.dumps({
        "baseline": commit,
        "reviewed_demands": len(cases),
        "independent_review_dispositions": dict(sorted(diagnoses.items())),
        "original_source_anchors_rechecked": len(inherited_anchors),
        "fresh_official_receipts": len(sources),
        "comparisons_rechecked": len(demand_pairs),
        "rejected_synthetic_controls": list(negatives),
        "limits": review["limits"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
