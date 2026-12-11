"""Verify independent-admission screening of three macroscopic observation candidates."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "db7de5532c463cc47d5a8c5e5722845a694636cd"
REGISTRY = "01_research/phase_05/specialist/registry.jsonl"
MAPPINGS = "02_taxonomy/science_review/mapping_proposals.jsonl"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def verify_original(sources, cache):
    texts = {}
    for identifier, receipt in sources.items():
        raw = (cache / f"{identifier}.raw").read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"]
        texts[identifier] = raw.decode("utf-8", errors="replace")
    datasets = {name: json.loads(texts[name])["data"]["attributes"]
                for name in ("neon-doi", "npn-doi", "hf003", "cover-doi", "flux-doi")}
    landbird = datasets["neon-doi"]
    assert (landbird["doi"], landbird["version"]) == ("10.48443/3nka-yg96", "RELEASE-2025")
    assert any(row["dateType"] == "Issued" and row["date"] == "2025-01-28" for row in landbird["dates"])
    assert any("species identification" in row["description"] for row in landbird["descriptions"])
    product = json.loads(texts["neon-api"])["data"]
    assert product["productCode"] == "DP1.10003.001" and "Count" in product["productDescription"]
    release = next(row for row in product["releases"] if row["release"] == landbird["version"])
    assert release["productDoi"]["url"] == f'https://doi.org/{landbird["doi"]}'
    for term in ("dwc:eventID", "dwc:occurrenceStatus", "dwc:individualCount"):
        assert term in texts["dwc-event"], term
    assert "download customized datasets" in texts["npn-observation"] and "Data Documentation" in texts["npn-observation"]
    npn = datasets["npn-doi"]
    assert npn["version"] is None and any("customized, dynamic" in row["description"] for row in npn["descriptions"])
    report = json.loads(texts["npn-doc-crossref"])["message"]
    assert report["DOI"] == "10.3133/ofr20181060" and "observational data documentation" in report["title"][0]
    assert datasets["hf003"]["doi"] == "10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91"
    cover, flux = datasets["cover-doi"], datasets["flux-doi"]
    assert cover["version"] == flux["version"] == "RELEASE-2025"
    assert (cover["doi"], flux["doi"]) == ("10.48443/zp67-s364", "10.48443/r7zp-y487")
    assert {x["date"] for x in cover["dates"] if x["dateType"] == "Collected"} != {x["date"] for x in flux["dates"] if x["dateType"] == "Collected"}
    assert any("percent cover" in row["description"] for row in cover["descriptions"])
    assert any("surface-atmosphere exchange" in row["description"] for row in flux["descriptions"])


def narrow_screen(fixed_release, direct_observation_role, common_unit_verified, claimed_scope):
    if not fixed_release:
        return "fixed_release_pending"
    if not direct_observation_role:
        return "observation_role_pending"
    if claimed_scope == "paired_structure_and_function" and not common_unit_verified:
        return "paired_scope_pending"
    if claimed_scope == "published_matrix" and not common_unit_verified:
        return "matrix_scope_pending"
    return "independent_review_candidate"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    study = json.loads((HERE / "review.json").read_bytes())
    receipt = json.loads((HERE / "source_receipts.json").read_bytes())
    assert study["baseline"] == receipt["baseline"] == BASELINE
    assert study["g2"] == "open" and study["candidate_types_admitted"] == study["official_tree_changes"] == 0
    original = {row["demand_id"]: row for row in map(json.loads, pinned(REGISTRY).splitlines())}
    source_index = {entry["source_id"]: entry for entry in receipt["receipts"]}
    assert len(source_index) == len(receipt["receipts"]) == 9 and receipt["scientific_files_opened"] == 0
    assert all(s["status"] == 200 and s["bytes"] > 0 and len(bytes.fromhex(s["sha256"])) == 32 for s in source_index.values())
    assert {x["status"] for x in receipt["attempts_not_evidence"]} == {403, 404}
    if args.source_cache:
        verify_original(source_index, args.source_cache)
    rows = {r["demand_id"]: r for r in study["records"]}
    assert set(rows) == {"DREQ-0190", "DREQ-0234", "DREQ-0236"}
    assert set().union(*(set(row["sources"]) for row in rows.values())) == source_index.keys()
    assert all(original[key]["admission"] == "candidate_only" and original[key]["independent_scientific_acceptance"] == "pending"
               for key in rows)
    mapping = next(row for row in map(json.loads, pinned(MAPPINGS).splitlines()) if row["row"] == study["candidate_mapping_row"])
    assert [mapping["a"], mapping["e"]] == study["conditional_paths"]
    assert mapping["proposed_relation"] == "conditional_same_scope" and not mapping["usable_for_automatic_conversion"]
    case_results = {}
    for identifier, fixed, direct, paired, claim, expected in (
        ("dynamic_observation_portal", False, True, False, "reproductive_phenology", "fixed_release_pending"),
        ("fixed_but_not_exact_reproductive_scope", True, False, False, "reproductive_phenology", "observation_role_pending"),
        ("native_survey_record", True, True, False, "survey_event_species_record", "independent_review_candidate"),
        ("implied_matrix_delivery", True, True, False, "published_matrix", "matrix_scope_pending"),
        ("same_release_label_different_units", True, True, False, "paired_structure_and_function", "paired_scope_pending"),
        ("catalog_only", True, False, False, "survey_event_species_record", "observation_role_pending"),
    ):
        case_results[identifier] = narrow_screen(fixed, direct, paired, claim)
        assert case_results[identifier] == expected
    result = {key: row["disposition"] for key, row in rows.items()}
    assert [key for key, state in result.items() if state == "narrow_scope_ready_for_independent_review"] == ["DREQ-0234"]
    print(json.dumps({"baseline": BASELINE, "screened_dreq": result, "original_receipts": len(source_index),
                      "retained_access_failures": len(receipt["attempts_not_evidence"]), "routing_fixtures": case_results,
                      "mapping_row_unchanged": mapping["row"], "candidate_types_admitted": 0, "g2": "open"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
