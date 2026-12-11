#!/usr/bin/env python3
"""Evaluate preregistered N00E006 reference eligibility from documentary assertions only."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALLOWED_METHODS = {"expert_interpretation", "field_observation"}
ALLOWED_ACCESS = {"documented_public", "documented_pilot_permission"}


def audit(candidate, target_year):
    labels = candidate["label_provenance"]
    scope = candidate["scope"]
    distribution = candidate["distribution"]
    matching_year = (
        scope["observation_year"] == target_year
        and scope["time_qualification"] == "observed_target_year"
    ) or (
        type(scope["observation_year"]) is int
        and scope["observation_year"] < target_year
        and scope["time_qualification"] == "documented_stable_through_target_year"
    )
    checks = {
        "method_and_roles": candidate["role"] == "external_reference"
        and candidate["label_method"] in ALLOWED_METHODS
        and labels["map_labels_used_as_reference"] is False,
        "no_training_leakage": labels["training_disjoint_confirmed"] is True,
        "sample_selection_independence": labels["uses_candidate_map_for_sample_selection"] is False
        or scope["sample_design_independence_confirmed"] is True,
        "reference_release_identified": bool(candidate["reference_release_id"]),
        "lawful_access_and_exact_asset": distribution["access"] in ALLOWED_ACCESS
        and distribution["rights_verified"] is True
        and bool(distribution["exact_asset_locator"]),
        "tile_intersection_by_labelled_unit": scope["tile_overlap"] is True
        and bool(scope["unit_ids_or_geometry"]),
        "target_year_supported": matching_year,
        "legend_crosswalk_checked": scope["legend_crosswalk_audited"] is True,
    }
    return {
        "checks": checks,
        "eligible_for_review": all(checks.values()),
        "g3_accepted": False,
        "scope": "documentation_only",
    }


def self_test(candidate, target_year):
    synthetic = deepcopy(candidate)
    synthetic["reference_release_id"] = "synthetic-controlled-release"
    synthetic["label_provenance"].update(
        training_disjoint_confirmed=True,
        uses_candidate_map_for_sample_selection=False,
    )
    synthetic["scope"].update(
        tile_overlap=True,
        unit_ids_or_geometry=["synthetic-unit"],
        observation_year=target_year,
        time_qualification="observed_target_year",
        legend_crosswalk_audited=True,
    )
    synthetic["distribution"].update(
        access="documented_public",
        rights_verified=True,
        exact_asset_locator="synthetic-coordinate-manifest",
    )
    outcomes = {"synthetic_eligible": audit(synthetic, target_year)["eligible_for_review"]}
    cases = [
        ("map_as_truth", "label_provenance", "map_labels_used_as_reference", True, "method_and_roles"),
        ("training_leakage_unverified", "label_provenance", "training_disjoint_confirmed", None, "no_training_leakage"),
        ("map_conditioned_selection", "label_provenance", "uses_candidate_map_for_sample_selection", True,
         "sample_selection_independence"),
        ("release_unidentified", None, "reference_release_id", None, "reference_release_identified"),
        ("private_undistributed", "distribution", "access", "not_public_per_publisher", "lawful_access_and_exact_asset"),
        ("no_labelled_unit", "scope", "unit_ids_or_geometry", None, "tile_intersection_by_labelled_unit"),
        ("prior_year_no_stability", "scope", "observation_year", target_year - 1, "target_year_supported"),
        ("legend_mismatch_unverified", "scope", "legend_crosswalk_audited", None, "legend_crosswalk_checked"),
    ]
    for name, group, key, value, check in cases:
        mutated = deepcopy(synthetic)
        section = mutated[group] if group else mutated
        section[key] = value
        result = audit(mutated, target_year)
        outcomes[name] = not result["checks"][check] and not result["eligible_for_review"]
    earlier_year = deepcopy(synthetic)
    earlier_year["scope"].update(
        observation_year=target_year - 1,
        time_qualification="documented_stable_through_target_year",
    )
    outcomes["documented_stability"] = audit(earlier_year, target_year)["eligible_for_review"]
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((HERE / "reference_review.json").read_text(encoding="utf-8"))
    candidate = manifest["candidate"]
    year = manifest["reference_year"]
    if args.self_test:
        outcomes = self_test(candidate, year)
        output = {"tests": outcomes, "passed": all(outcomes.values())}
    else:
        output = audit(candidate, year)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return int(args.self_test and not output["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
