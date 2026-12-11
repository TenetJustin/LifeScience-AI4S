"""Replay independent counterexamples to a dated direct reproductive status type."""

import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE = "f9b63038907b83980ac9e41fffe893c5195e274a"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def git(name):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{name}"], cwd=REPOSITORY)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def plain(text):
    return " ".join(re.sub(r"<[^>]+>", " ", unescape(text)).lower().split())


def desc(attributes):
    return plain(" ".join(item["description"] for item in attributes["descriptions"]))


def verify_originals(cases, bodies):
    index, bloom, crop = cases
    modeled = json.loads(bodies["TU_FIXED_INDEX"])["data"]["attributes"]
    require(modeled["doi"] == index["doi"] and modeled["version"] == index["version"] == "1", "fixed modeled issue")
    require(any(date["dateType"] == "Issued" and date["date"] == index["published"] for date in modeled["dates"]),
            "fixed issue date")
    scope = desc(modeled)
    require("models" in scope and "first leaf and first bloom" in scope and "validated with ground phenological observations" in scope,
            "modeled output and separate ground validation")
    publisher = plain(bodies["TU_PUBLISHER_V1"].decode("utf8"))
    require(index["doi"] in publisher and "2024-03-19 first online, published, posted" in publisher, "actual publisher")
    noaa = json.loads(bodies["NOAA_BLOOM_ARCHIVE"])["data"]["attributes"]
    require(noaa["doi"] == bloom["doi"] and noaa["version"] is None and
            noaa["publicationYear"] == bloom["publication_year_registry"], "archive register")
    require("modelled and actual lilac phenological data" in desc(noaa), "associated research uses mixed inputs")
    noaa_catalog = plain(bodies["NOAA_BLOOM_PROVIDER"].decode("utf8"))
    require(bloom["doi"] in noaa_catalog and "yearly date of first leaf and first bloom" in noaa_catalog,
            "annual archive rather than visit records")
    issue = bodies["NASS_CROP_PROGRESS_PERIOD"].decode("utf8")
    require(f'datetime="{crop["fixed_issue_day"]}T' in issue and "crop progress" in plain(issue), "official issue")
    program = plain(bodies["NASS_CROP_PROGRESS_PROGRAM"].decode("utf8"))
    require("estimate the percent of a particular crop that is at or beyond a specified stage of development" in program,
            "published aggregate product rather than an individual observation")


def verify_receipts(review, register, response_dir):
    sources = {source["id"]: source for source in register["sources"]}
    require(len(sources) == len(register["sources"]) == 6, "six official counterexample responses")
    bodies = {}
    for key, source in sources.items():
        require(source["http_status"] == 200 and source["response_bytes"] > 0 and
                len(bytes.fromhex(source["response_sha256"])) == 32, key)
        require(not source["response_committed"] and not source["scientific_payload_loaded"], key)
        if response_dir:
            body = (response_dir / f"{key}.raw").read_bytes()
            require(len(body) == source["response_bytes"] and hashlib.sha256(body).hexdigest() == source["response_sha256"], key)
            bodies[key] = body
    require({source for case in review["exclusion_cases"] for source in case["source_ids"]} == sources.keys(),
            "complete evidence links")
    if response_dir:
        verify_originals(review["exclusion_cases"], bodies)
    return sources


def verify_state(review):
    for name, digest in review["prior_sha256"].items():
        require(hashlib.sha256(git(name)).hexdigest() == digest, name)
    prior_path = next(path for path in review["prior_sha256"] if path.endswith("/verification.json"))
    prior = json.loads(git(prior_path))
    require(prior["narrow_status_scope_ready_for_independent_review"] and not prior["exact_onset_peak_end_scope_admitted"],
            "materials assessed against the actual earlier scope")
    registry = {entry["demand_id"]: entry for entry in map(json.loads, git(review["registry"]).splitlines())}
    for key, fields in review["preserved_neighbor_demands"].items():
        require({field: registry[key][field] for field in fields} == fields, key)
        require(registry[key]["admission"] == "candidate_only", key)
    mappings = (json.loads(line) for line in git(review["mapping_registry"]).splitlines())
    row, = (item for item in mappings if item["row"] == 52)
    require({key: row[key] for key in review["preserved_mapping_52"]} == review["preserved_mapping_52"], "preserved row 52")
    require(row["proposed_relation"] == "broader_than_candidate" and row["usable_for_automatic_conversion"] is False,
            "candidate whole-organism subset guard")
    boundary = review["neighbor_boundary"]
    require(not boundary["duplicates_proven"] and not boundary["merge_dreq_ids"], "scientific scope comparison only")


def classify(case):
    if case["output"] != "visit_status":
        return {"modeled_grid": "derived_index_no_direct_observation",
                "annual_marker": "annual_marker_no_reconstructable_visits",
                "production_progress_aggregate": "aggregate_no_plant_or_plot_time_series"}[case["output"]]
    if not case["unit_bound"]:
        return "hold_direct_unit"
    if not case["explicit_visit_status"]:
        return "status_unknown"
    return "review_crop_neighbor" if case["production_scope"] else "refer_limited_direct_status"


def run(response_dir):
    review = load("review.json")
    register = load("source_receipts.json")
    require(review["baseline"] == register["baseline"] == BASELINE and review["g2"] == "open", "pinned baseline")
    verify_state(review)
    receipts = verify_receipts(review, register, response_dir)
    require(review["qualified_for_independent_review"] and not any(case["fits_direct_status"] for case in review["exclusion_cases"]),
            "counterexamples leave bounded direct role intact")
    referral = review["referral_scope"]
    require(all(referral[field] for field in ("by_subject", "by_actual_observation_date",
                                              "named_reproductive_stage", "explicit_visited_status")),
            "precise independent referral")
    require(not (referral["full_dreq_0190_acceptance"] or referral["applied_formal_classification"]),
            "independent referral is not approval")
    fixtures = {}
    for case in review["fixtures"]:
        result = classify(case)
        require(result == case["expected"] and case["id"] not in fixtures, case["id"])
        fixtures[case["id"]] = result
    require(not any(review[field] for field in ("science_payloads_fetched", "live_classification_edits",
                                               "formal_type_admissions", "g2_signed")), "no scientific payload or decision")
    return {
        "result": "passed_independent_scope_challenge_for_direct_reproductive_status",
        "baseline": BASELINE, "dreq": "DREQ-0190", "neighbor": "DREQ-0389",
        "official_counterexample_endpoints": len(receipts),
        "actual_distinct_counterexamples": [case["id"] for case in review["exclusion_cases"]],
        "limited_scope_can_be_referred_for_independent_review": True,
        "type_merged_or_admitted": False,
        "exact_onset_or_release_missingness_verified": False,
        "synthetic_fixtures": fixtures, "g2": "open",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response-dir", type=Path, help="verify original public metadata bytes")
    print(json.dumps(run(parser.parse_args().response_dir), ensure_ascii=False, indent=2))
