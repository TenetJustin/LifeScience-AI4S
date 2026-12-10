#!/usr/bin/env python3
"""Verify the saved S2ORC and BioASQ identity and rights boundaries offline."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify():
    s = read("source_receipts.json")
    report = read("review.json")
    s2 = report["cases"]["S2ORC"]
    bio = report["cases"]["BioASQ-13b"]
    older = s2["legacy_release"]
    current = s2["official_replacement"]
    barriers = {"S2-06": 401, "S2-07": 401, "BQ-02": 302, "BQ-03": 302}
    checks = {
        "public_document_and_access_headers": len(s) == 11 and all(
            row["status"] == barriers.get(name, 200) for name, row in s.items()
        ),
        "historical_s2orc_release_coverage_and_rights": (
            all(s["S2-01"]["locators_found"].values()) and all(s["S2-02"]["locators_found"].values())
            and s["S2-03"]["locators_found"]["proceedings_doi"]
            and older["history_document_commit"] in s["S2-01"]["url"]
            and older["id"] == "20200705v1" and older["release_date"] == "2020-07-05"
            and older["document_coverage_through"] == "2020-04-14"
            and older["rights"] == "CC-BY-NC-2.0"
            and older["historical_public_file_locator"] is None
        ),
        "replacement_has_fixed_public_index_but_not_manifest": (
            s["S2-04"]["release_id"] == s["S2-05"]["release_id"] == current["release_id"]
            and all(s[ident]["asset_name"] == current["asset_id"]
                    and s[ident]["indicates_parsed_full_text"] and s[ident]["indicates_odc_by"]
                    and s[ident]["records_source_licence"] and not s[ident]["has_file_manifest"]
                    for ident in ("S2-04", "S2-05"))
            and current["rights"] == "ODC-BY-1.0" and current["exact_shard_uri"] is None
            and current["legacy_release_equivalence"] is False and current["document_coverage_through"] is None
        ),
        "bioasq_training_count_access_and_licence": (
            s["BQ-01"]["official_edition_row"] == "BioASQ13 2025 Training 13b 5389 13b golden enriched"
            and bio["reported_training_questions"] == 5389 and all(s["BQ-01"]["catalogue_anchors"].values())
            and bio["catalogue_level_rights"] == "CC-BY-2.5"
            and s["BQ-02"]["auth_path"] == s["BQ-03"]["auth_path"] == "/accounts/login/"
            and s["BQ-02"]["after_auth_destination"] == bio["training_locator"]
            and s["BQ-03"]["after_auth_destination"] == bio["gold_locator"]
            and all(s["BQ-04"]["locators_found"].values())
            and bio["verified_archive_locator_or_hash"] is None
        ),
        "no_inferred_standalone_life_science_corpus": (
            s2["standalone_life_science_corpus_release"] is None and bio["standalone_life_science_corpus_release"] is None
            and report["actual_life_science_scope_and_decomposition_validated"] is False
            and report["cross_track_mapping_approved"] is False
        ),
        "no_payload_or_gate_state_change": (
            all(row["method"] == "HEAD" for ident, row in s.items() if ident in barriers)
            and not s2["file_payload_requested"] and not bio["file_payload_requested"]
            and report["formal_admission"] is False and report["g2_approved"] is False
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    raise SystemExit(int(not outcome["passed"]))
