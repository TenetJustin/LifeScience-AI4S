"""Verify official metadata and replay scoped use assessments."""

from hashlib import sha256
import json
from pathlib import Path
import re

from collect import SOURCES
from replay import INBO_RELEASE, NEON_DOIS, REUSE_ACTIONS, replay


HERE = Path(__file__).resolve().parent


def read_sources(manifest):
    records = {}
    for key, reference in manifest.items():
        raw = (HERE.parent / reference["path"]).read_bytes()
        if sha256(raw).hexdigest() != reference["sha256"]:
            raise ValueError(f"Source receipt changed for {key}")
        records[key] = json.loads(raw)
    return records


def neon_facts(sources):
    for release, doi in NEON_DOIS.items():
        year = release.split("-")[-1]
        registry = sources[f"N55-REGISTRY-{year}"]
        portal = sources[f"N55-PAGE-{year}"]
        if registry["status"] != 200 or portal["status"] != 200:
            return False
        if (registry["observed"]["doi"] != doi or registry["observed"]["version"] != release
                or registry["observed"]["rightsList"][0]["rightsIdentifier"] != "cc0 1.0"):
            return False
        rows = portal["observed"]["dataset_rows"]
        if not any(row["identifier"] == f"https://doi.org/{doi}" and row["version"] == release
                   and row["license"].endswith("/CC-BY-4.0") for row in rows):
            return False
    policy = sources["N55-POLICY"]
    prior = sources["N55-PRIOR-COPY"]
    return (policy["status"] == prior["status"] == 200
            and all(policy["observed"][tag] is True for tag in ("published_date_june_30_2026",
                            "sign_in_or_token_for_download", "change_from_cc0_to_cc_by"))
            and prior["observed"]["older_downloaded_copies_retain_cc0"] is True
            and prior["observed"]["new_downloads_require_attribution"] is True)


def inbo_facts(sources):
    release, doi = INBO_RELEASE
    registry = sources["I56-GBIF-API"]
    return (registry["status"] == 200
            and (registry["observed"]["version"], registry["observed"]["doi"]) == (release, doi)
            and registry["observed"]["license"].endswith("/by-nc/4.0/legalcode")
            and all(sources[f"I56-EML-{version}"]["status"] == 200
                    and item["package_id"].endswith(f"/v{version}")
                    and "Creative Commons Zero waiver" in item["cc0_abstract_claim"]
                    and any(uri.endswith("/by-nc/4.0/legalcode") for uri in item["structured_rights_uris"])
                    for version in ("1.5", "1.6", release)
                    for item in (sources[f"I56-EML-{version}"]["observed"],)))


def verify():
    review = json.loads((HERE / "review.json").read_text())
    sources = read_sources(review["sources"])
    real = review["actual_cases"]
    synthetic = review["synthetic_cases"]
    results = {row["id"]: replay(row) for row in real + synthetic}
    products = {(row["publisher"], row["release"], row["doi"]) for row in real}
    checks = {
        "official_legal_texts_and_anchors": set(sources["license"]) == set(SOURCES) and all(
            source["status"] == 200 and source["url"] == uri and source["anchors"] == list(anchors)
            and re.fullmatch(r"[0-9a-f]{64}", source["sha256"]) and source["bytes"] > 0
            for key, (uri, anchors) in SOURCES.items() for source in (sources["license"][key],)),
        "neon_exact_release_evidence_and_actual_acquisition_condition": neon_facts(sources["neon"]),
        "inbo_frozen_three_version_internal_conflict": inbo_facts(sources["inbo"]),
        "all_actual_releases_and_intended_actions_covered": (
            products == {("NEON", release, doi) for release, doi in NEON_DOIS.items()} | {("INBO", *INBO_RELEASE)}
            and len(real) == len({(row["doi"], row["action"]) for row in real}) == len(products) * 4
            and {row["action"] for row in real} == REUSE_ACTIONS | {"new_acquisition"}
            and all(row["copy_evidence"] is None for row in real)),
        "all_actual_and_synthetic_cases_match_recorded_dispositions": (
            len(results) == len(real + synthetic) and all(results[row["id"]] == row["expected"] for row in real + synthetic)),
        "no_scientific_payload_or_action_approval": (
            review["actual_acquisitions"] == review["account_operations"] == 0
            and not review["actions_approved"] and review["gates"] == dict.fromkeys(("G2", "G3", "G4", "G5"), "open")
            and all(results[row["id"]].startswith("unresolved_") for row in real if row["action"] in REUSE_ACTIONS)),
    }
    return {"passed": all(checks.values()), "actual_case_count": len(real), "synthetic_case_count": len(synthetic),
            "checks": checks, "results": results}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
