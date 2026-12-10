"""Replay scientific source locators and evidence-boundary examples for Phase 04.01."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from functools import cache
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
REGISTER = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
BASELINE = REGISTER["baseline"]


def require(condition, description):
    if not condition:
        raise ValueError(description)


@cache
def artifact(path):
    candidate = Path(path)
    require(not candidate.is_absolute() and ".." not in candidate.parts, path)
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def data(path):
    return json.loads(artifact(path))


def source_receipts():
    located = {}
    fields = 0
    for receipt in REGISTER["prior_source_receipts"]:
        entry = data(receipt["path"])
        for key in receipt["pointer"]:
            entry = entry[key]
        for key, expected in receipt["fields"].items():
            require(entry[key] == expected, f"{receipt['id']}/{key}")
            fields += 1
        require(any(re.fullmatch(r"[a-f0-9]{64}", value)
                    for key, value in entry.items() if key.endswith("sha256")), receipt["id"])
        require(receipt["id"] not in located, "duplicate source identifier")
        located[receipt["id"]] = entry
    return located, fields


def milestones(sources):
    rows = REGISTER["milestones"]
    ids = {row["id"] for row in rows}
    years = sorted({year for row in rows for year in row["years"]})
    require(len(ids) == len(rows) and years == [2018, 2020, 2021, 2022, 2023, 2024, 2025],
            "milestone identifiers and calendar range")
    available = sources.keys() | {REGISTER["current_acquisition"]["id"]}
    for row in rows:
        require(set(row["sources"]) and set(row["sources"]) <= available, row["id"])
        require(row["research_need"] and row["result"] and row["limit"], row["id"])
        require(row["validation_role"] and row["domain"], row["id"])

    issued = [sources[name]["observed"]["dates"][0]["date"]
              for name in ("WORLDCOVER-V100", "WORLDCOVER-V200")]
    require(issued == ["2021-10-20", "2022-10-28"], "actual data issuance versus reference year")
    reference = data("11_validation/asset_pilot_precheck_next/reference_review.json")
    require(reference["tile"] == "N00E006" and
            reference["candidate"]["distribution"]["access"] == "not_public_per_publisher" and
            not reference["dataset_payload_fetched"] and not reference["g3_accepted"],
            "WorldCover evidence boundary")
    glc = data("11_validation/audit_reports/g2_asset_identity_batch11/source_receipts.json")
    require(glc["GLC-06"]["status"] == 401 and glc["GLC-01"]["locators_found"]["presence_only"]
            and glc["GLC-01"]["locators_found"]["presence_absence"], "GeoLifeCLEF labels versus roles")
    bio = data("11_validation/audit_reports/phase04_model_cards_next/model_evidence.json")
    require(bio["publication"]["doi_published_date"] == [2025, 1, 1] and
            bio["evaluation_disclosure"]["reported_holdout_pairs"] == 725739 and
            bio["blocked_attempt"]["http"] == 403, "author split disclosure and publication evidence")
    require(not bio["verification"]["corpus_assets_acquired"], "source corpus not an actual trial")
    return {
        "milestone_groups": len(rows), "publication_or_release_years": years,
        "worldcover_archived_issue_dates": issued,
        "worldcover_independent_tile_reference_available": False,
        "competition_file_api_recorded_http": glc["GLC-06"]["status"],
        "author_disclosed_biomedical_holdout_pairs": bio["evaluation_disclosure"]["reported_holdout_pairs"],
    }


def classify_claim(kind, observed):
    verified_roles = {
        "reported_cross_sectional_metric": {"author_test", "study_denominator", "matched_task"},
        "clinical_deployment": {"actual_use", "outcome_reference", "target_setting"},
        "independent_tile_score": {"tile_payload", "independent_ref", "alignment"},
        "competition_score": {"scoring_release", "task_labels", "fixed_metric"},
        "established_scientific_claim": {"primary_evidence", "same_scope", "scientific_review"},
        "software_rule_demonstration": {"synthetic_check", "expected_output", "fixed_program"},
    }
    return "within_evidence_scope" if verified_roles[kind] <= observed else "pending"


def scope_examples():
    examples = [
        ("reported_cross_sectional_metric", {"author_test", "study_denominator", "matched_task"},
         "within_evidence_scope"),
        ("clinical_deployment", {"author_test", "target_setting"}, "pending"),
        ("independent_tile_score", {"tile_head", "product_validation_summary"}, "pending"),
        ("competition_score", {"organizer_description", "test_metadata"}, "pending"),
        ("established_scientific_claim", {"retrieved_abstract", "synthetic_check"}, "pending"),
        ("software_rule_demonstration", {"synthetic_check", "expected_output", "fixed_program"},
         "within_evidence_scope"),
    ]
    for name, observed, expected in examples:
        require(classify_claim(name, observed) == expected, name)
    return {"passed": len(examples), "total": len(examples), "resource_type": "synthetic_assertions"}


def check_publisher(path):
    receipt = REGISTER["current_acquisition"]
    if path is None:
        return {"http_status_at_capture": receipt["http_status"],
                "version": receipt["publisher_date"], "raw_article_checked_in_replay": False}
    body = path.read_bytes()
    require(len(body) == receipt["source_bytes"] and
            hashlib.sha256(body).hexdigest() == receipt["source_sha256"], "PLOS captured bytes")
    text = body.decode("utf-8")
    for anchor, text_fragment in receipt["locators"]:
        pattern = rf'id="{re.escape(anchor)}".*?(?:</li>|</p>)'
        located = re.search(pattern, text, flags=re.DOTALL)
        require(located is not None, anchor)
        extracted = html.unescape(re.sub(r"<[^>]+>", " ", located.group(0)))
        require(text_fragment in " ".join(extracted.split()), f"{anchor}: {text_fragment}")
    return {"http_status_at_capture": receipt["http_status"], "version": receipt["publisher_date"],
            "raw_article_checked_in_replay": True, "source_bytes": len(body),
            "raw_article_locators_verified": len(receipt["locators"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher-html", type=Path, help="Existing exact PLOS article snapshot")
    args = parser.parse_args()
    sources, fields = source_receipts()
    result = {
        "baseline": BASELINE, "task": REGISTER["master_task"],
        "assessment": REGISTER["recommendation"],
        "primary_article": check_publisher(args.publisher_html),
        "prior_source_receipts_located": len(sources), "prior_receipt_fields_matched": fields,
        "literature_and_release_checks": milestones(sources),
        "synthetic_scope_examples": scope_examples(),
        "actual_model_runs": 0, "actual_asset_payloads": 0, "gates_approved": 0,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
