#!/usr/bin/env python3
"""Replay documented identity and boundary assertions without network or data access."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def from_main(receipt):
    return next(branch["targetCommit"] for branch in receipt["maintainer_branches"] if branch["name"] == "main")


def verify():
    report = read("review.json")
    evidence = read("source_receipts.json")
    hest = report["cases"]["P03-12"]
    tree = report["cases"]["P03-17"]
    science = hest["science_asset"]
    bench = hest["benchmark_asset"]
    science_receipt = evidence["HEST-01"]
    bench_receipt = evidence["HEST-05"]
    doi = evidence["TOL-06"]
    checks = {
        "known_access_boundaries": all(
            row.get("status") == (401 if ident in {"HEST-02", "HEST-03"} else 200)
            for ident, row in evidence.items()
        ),
        "maintainer_documentation_anchors": all(
            all(evidence[ident]["locators_found"].values()) for ident in ("HEST-04", "HEST-07", "TOL-05")
        ),
        "hest_science_identity": (
            science_receipt["id"] == science["id"] and science_receipt["sha"] == science["repository_commit"]
            and science_receipt["card_license"].casefold() == science["published_license"].casefold()
            and science["listed_version_index"] in science_receipt["listed_version_indexes"]
            and science_receipt["listed_observation_metadata_count"] == science["documented_current_count"]
            and science["original_paper_count"] != science["documented_current_count"]
            and science_receipt["gated"] == "auto"
        ),
        "independent_hest_benchmark_catalogue": (
            bench_receipt["id"] == bench["id"] and bench_receipt["id"] != science["id"]
            and bench_receipt["sha"] == bench["repository_commit"] == from_main(evidence["HEST-06"])
            and not evidence["HEST-06"]["maintainer_tags"]
            and len(bench_receipt["split_names"]) == bench["listed_split_csv_count"]
            and not bench_receipt["score_named_paths"]
            and bench_receipt["card_license"] is None and bench["host_card_license"] is None
            and bench_receipt["gated"] is False
        ),
        "tree_doi_cites_a_distinct_repository_snapshot": (
            doi["doi"] == tree["registered_dataset_doi"] and doi["types"]["resourceTypeGeneral"] == "Dataset"
            and doi["version"] == tree["registered_version"]
            and evidence["TOL-03"]["id"] == tree["id"]
            and evidence["TOL-03"]["sha"] == tree["cited_repository_commit"]
            and tree["cited_repository_commit"].startswith(doi["version"])
            and evidence["TOL-01"]["sha"] == tree["observed_default_repository_commit"] == from_main(evidence["TOL-02"])
            and evidence["TOL-04"]["sha"] == tree["original_bioclip_training_repository_commit"]
            and len({evidence[ident]["sha"] for ident in ("TOL-01", "TOL-03", "TOL-04")}) == 3
        ),
        "tree_compilation_rights_and_item_rights_distinct": (
            evidence["TOL-03"]["card_license"].casefold() == tree["compilation_waiver"].casefold()
            and "metadata/licenses.csv" in evidence["TOL-03"]["catalogue_paths"]
            and not doi["rightsList"] and tree["rights_audited_per_item"] is False
        ),
        "no_payload_access_or_certification": (
            report["formal_admission"] is False and report["datasets_downloaded"] is False
            and report["g2_approved"] is False
            and science["payload_or_actual_item_scope_verified"] is False
            and bench["actual_item_scope_verified"] is False and bench["evaluation_execution_verified"] is False
            and tree["evaluation_release_verified"] is False
        ),
    }
    return {"checks": checks, "passed": all(checks.values())}


if __name__ == "__main__":
    output = verify()
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(int(not output["passed"]))
