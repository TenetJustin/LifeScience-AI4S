#!/usr/bin/env python3
"""Replay the HCAP historical-source distinction from downloaded public documentation."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"))


def verify():
    metadata = load("source_receipts.json")
    report = load("review.json")
    past = report["historical_analysis_input"]
    current = report["later_2024_published_release"]
    checks = {
        "eleven_responses_and_migration_exercised": (
            len(metadata) == 11 and all(row["status"] == (301 if key == "HC-05" else 200)
                                        for key, row in metadata.items())
        ),
        "original_publication_and_legacy_reference_roles": (
            all(metadata["HC-03"]["locators_found"].values())
            and metadata["HC-04"]["locators_found"]["publisher_migration_alias"]
            and metadata["HC-05"]["redirect_target"].endswith("hcap-respondent-and-informant-data")
        ),
        "official_correction_tables_distinguish_early_and_late": (
            all(metadata["HC-01"]["locators_found"].values())
            and all(metadata["HC-02"]["locators_found"].values())
            and past["provider_confirmed_wave"] == 2016 and past["provider_confirmed_stage"] == "early version"
            and current["identical_to_historical_input"] is False
            and current["authors_state_weighted_key_findings_unchanged"] and current["independently_recomputed"] is False
        ),
        "public_code_refs_distinct_from_unresolved_old_dataset": (
            all(
                metadata[repo]["repository"] == binding["id"]
                and metadata[repo]["license"] == binding["listed_license"] == "MIT"
                and metadata[ref]["commit_sha"] == binding["head_observed_sha"]
                and metadata[ref]["object_type"] == "commit" and metadata[ref]["ref"] == "refs/heads/main"
                for binding, repo, ref in zip(
                    report["public_code_repository_refs"], ("HC-06", "HC-07"), ("HC-08", "HC-09"), strict=True
                )
            )
            and report["analysis_code_historical_execution_sha_confirmed"] is False
            and all(past[field] is None for field in (
                "exact_release_id", "historical_file_locator", "scientific_file_checksum", "reuse_permission"
            ))
        ),
        "head_sizes_for_docs_not_research_data": all(
            metadata[head]["method"] == "HEAD"
            and metadata[head]["headers"]["Content-Type"] == "application/pdf"
            and metadata[head]["headers"]["Content-Length"] == str(metadata[body]["bytes"])
            and "sha256" not in metadata[head]
            for head, body in (("HC-10", "HC-01"), ("HC-11", "HC-02"))
        ),
        "documentation_only_without_admission": all(
            report[field] is False for field in ("scientific_payload_requested",
                                                  "account_or_analysis_workflow_performed",
                                                  "formal_admission", "g2_approved")
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(not result["passed"]))
