"""Replay life-stage scope against fixed candidates and original source receipts."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "ba93acc0241adab029fa39d63a191a3f1f374402"


def pinned(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT))


def classify(*, stage_specific, organ_defined, population_output, eligible):
    if population_output:
        return "population_summary_stage_reference" if stage_specific else "population_summary"
    if stage_specific:
        return "stage_specific_scope"
    if organ_defined:
        return "organ_disease_with_demographic_context" if eligible else "organ_disease"
    return "insufficient_for_specialty"


def response_text(raw):
    decoded = raw.decode("utf-8", errors="replace")
    markup = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", decoded, flags=re.S | re.I)
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", markup)).split())


def verify_source(entry, cache):
    source_file = cache / f"{entry['id']}.raw"
    raw = source_file.read_bytes()
    assert len(raw) == entry["bytes"] and sha256(raw).hexdigest() == entry["sha256"]
    if entry["id"] == "cric-nct":
        record = json.loads(raw)["protocolSection"]
        assert record["identificationModule"]["nctId"] == "NCT00304148"
        assert record["designModule"]["studyType"] == "OBSERVATIONAL"
        eligibility = record["eligibilityModule"]
        assert (eligibility["minimumAge"], eligibility["maximumAge"]) == ("21 Years", "79 Years")
        assert "primary outcome" in record["outcomesModule"]["primaryOutcomes"][0]["measure"]
        assert record["statusModule"]["lastUpdatePostDateStruct"]["date"] == "2026-10-14"
        return
    if entry["id"] == "child-2024-brief":
        extracted = subprocess.check_output(["pdftotext", "-raw", source_file, "-"]).decode()
        text = " ".join(extracted.split())
    else:
        text = response_text(raw)
    for anchor in entry["anchors"]:
        assert anchor in text, (entry["id"], anchor)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    options = parser.parse_args()
    report = json.loads((HERE / "review.json").read_text())
    evidence = json.loads((HERE / "source_receipts.json").read_text())
    assert report["baseline"] == evidence["baseline"] == BASELINE
    assert report["limits"]["g2"] == "open"
    assert not report["limits"]["formal_acceptance"] and not report["limits"]["apply_to_tree"]
    assert report["limits"]["assets_admitted"] == 0
    assert evidence["metadata_only"]
    tree = pinned("02_taxonomy/m1/candidate_nodes.json")
    target = next(node for node in tree["nodes"] if node["node_id"] == report["target"])
    assert target["scientific_containment_status"] == "open_boundary_conflict"
    assert target[report["parent_field"]] == report["before"]
    prior = pinned(report["prior_refinement"])
    assert any(row["id"] == report["target"] and row["field"] == [report["parent_field"]]
               and row["before"] == report["before"] for row in prior["changes"])
    issue = next(row for row in pinned("02_taxonomy/m1/conflict_review.json")["items"] if row["issue_id"] == report["issue"])
    assert report["target"] in issue["nodes"].split("|") and report["companion"] in issue["nodes"].split("|")
    authorities = [row for row in pinned("02_taxonomy/m1/authority_audit.json")["mappings"]
                   if row["node_id"] == report["target"]]
    assert authorities and {row["relation"] for row in authorities} == {report["authority_relation"]}
    crosswalk = pinned("02_taxonomy/m1/crosswalk.json")["mappings"]
    mapped = [crosswalk[number - 1] for number in report["protected_mapping_rows"]]
    assert [row["a_node_id"] for row in mapped] == ["A07.06.01", "A07.06.02", "A07.06.03", "A07.09.01"]
    sources = {item["id"]: item for item in evidence["source_receipts"]}
    assert len(sources) == len(evidence["source_receipts"]) == 7
    assert all(s["status"] == 200 and re.fullmatch(r"[\da-f]{64}", s["sha256"]) for s in sources.values())
    if options.source_cache:
        for source in sources.values():
            verify_source(source, options.source_cache)
    fields = ("stage_specific", "organ_defined", "population_output", "eligible")
    actual = {}
    for case in report["cases"]:
        assert case["sources"] and set(case["sources"]) <= sources.keys()
        actual[case["id"]] = classify(**{key: case[key] for key in fields})
        assert actual[case["id"]] == case["delivery"]
    assert len(actual) == 5
    assert set().union(*(set(case["sources"]) for case in report["cases"])) == sources.keys()
    for case, expected in (
        ((False, False, False, True), "insufficient_for_specialty"),
        ((False, True, False, True), "organ_disease_with_demographic_context"),
        ((True, True, True, True), "population_summary_stage_reference"),
        ((True, True, False, True), "stage_specific_scope"),
        ((False, True, True, True), "population_summary"),
    ):
        assert classify(**dict(zip(fields, case))) == expected
    print(json.dumps({"baseline": BASELINE, "target": report["target"],
                      "direct_role_contrasts": actual, "source_receipts": len(sources),
                      "excluded_attempts": len(evidence["excluded_attempts"]),
                      "synthetic_cases": 5, "protected_mapping_rows": report["protected_mapping_rows"],
                      "authorities_remain_related": len(authorities), "limits": report["limits"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
