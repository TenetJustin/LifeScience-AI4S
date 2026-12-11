"""Check candidate decisions and provenance; never retrieve the dataset payloads."""

import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
review = json.loads((HERE / "review.json").read_text(encoding="utf-8"))
receipt = json.loads((HERE / "source_receipts.json").read_text(encoding="utf-8"))
requests = {item["id"]: item for item in receipt["requests"]}
registry = {
    item["demand_id"]: item
    for line in (ROOT / "01_research/phase_05/specialist/registry.jsonl").read_text(encoding="utf-8").splitlines()
    for item in (json.loads(line),)
}

assert review["baseline"] == receipt["baseline"]
assert len(requests) == len(receipt["requests"]) == 5
assert all(row["status"] == 200 and row["bytes"] > 0 and re.fullmatch(r"[a-f0-9]{64}", row["sha256"])
           for row in requests.values())
ecg, oai = review["cases"]
assert registry[ecg["demand_id"]]["type_disposition"] == "linked_composite_if_independently_delivered"
assert registry[oai["demand_id"]]["admission"] == "candidate_only"
assert ecg["release"] == "1.0.3" and ecg["doi"] == "10.13026/kfzx-aw45"
assert requests["datacite-ptbxl-103"]["role"] == "version_registration"
assert ecg["candidate_disposition"] == "supports_narrow_linked_composite"
assert oai["release"] is None and oai["doi"] is None
assert oai["candidate_disposition"] == "modality_split_supported_release_linkage_unconfirmed"
assert "oai-nda-study" not in {source for case in review["cases"] for source in case["sources"]}
assert all(case["held"] and set(case["sources"]) <= requests.keys() for case in review["cases"])
assert {row["disposition"] for row in review["counterexamples"]} == {
    "reject_reference_truth", "reject_unknown_as_absence",
    "reject_unverified_pair", "reject_study_as_versioned_package",
}
assert review["G2"] == "open" and review["formal_admissions"] == review["data_payloads_fetched"] == 0
print(json.dumps({
    "baseline": review["baseline"],
    "candidate_cases": len(review["cases"]),
    "recorded_source_requests": len(requests),
    "counterexamples_checked": len(review["counterexamples"]),
    "payloads": 0,
    "formal_admissions": 0,
    "G2": "open",
    "passed": True,
}, ensure_ascii=False, indent=2))
