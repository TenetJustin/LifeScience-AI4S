"""Replay BBS version identities and limits for the Fink historical comparison."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def classify(evidence, claim, value):
    releases = evidence["separate_releases"]
    binding = evidence["binding"]
    other = evidence["online_archive"]
    if claim == "raw_2016_exists":
        assert binding["historical_2016_raw_release_exists"]
        return "confirmed_scope"
    if claim == "registered_version":
        key, requested = value
        return "confirmed_scope" if requested == releases[key]["title_version"] else "scope_mismatch"
    if claim == "analysis_end_year":
        key, year = value
        return "confirmed_scope" if year == releases[key]["period"][1] else "scope_mismatch"
    if claim == "input_link":
        return "confirmed_scope" if value == releases["analysis_2017"]["references_observations"] else "scope_mismatch"
    if claim == "author_contribution":
        assert evidence["article_context"]["acknowledged_sauer_provided_bbs_results"]
        return "confirmed_scope"
    if claim == "archive_available_listing":
        return "confirmed_scope" if value == other["viewer_2017_capture"] else "scope_mismatch"
    if claim == "archive_body_readable":
        assert not other["archive_body_available_to_this_audit"]
        return "blocked"
    if claim == "absence_of_2016_edition":
        assert not binding["search_is_exhaustive"]
        return "unsupported_scope"
    pending = {
        "fink_used_raw_2016": binding["publication_binding_to_2016_raw_verified"],
        "new_archive_binds_paper": binding["publication_binding_to_2025_analysis_verified"],
        "supplied_table_identity": evidence["article_context"]["exact_provided_result_archive_or_table"],
        "country_cutoff_solution": binding["country_subseries_explains_cutoff_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def replay(evidence, directory):
    sources = {}
    for receipt in evidence["sources"]:
        raw = (directory / receipt["cache_name"]).read_bytes()
        assert len(raw) == receipt["bytes"] and sha256(raw).hexdigest() == receipt["sha256"], receipt["id"]
        sources[receipt["id"]] = raw.decode()
    article = plain(sources["fink_primary"])
    checks = []
    for key, marker in {
        "fink_historical_scope": "BBS range‐wide trend estimate for Wood Thrush from 2007 to 2016",
        "fink_reference_has_end_year_and_title_version": "results and analysis 1966–2015 , version 2.07. 2017",
        "fink_thanks_sauer_for_results": "John Sauer for contributing BBS results",
        "fink_legacy_public_locator": "https://www.mbr-pwrc.usgs.gov/",
    }.items():
        assert marker.casefold() in article.casefold(), key
        checks.append(key)
    releases = evidence["separate_releases"]
    doc = {}
    for key, expected in releases.items():
        registered = json.loads(sources[key])["data"]["attributes"]
        title = registered["titles"][0]["title"]
        years = f"{expected['period'][0]} - {expected['period'][1]}"
        assert registered["doi"] == expected["doi"] and years in title
        if "title_version" in expected:
            assert expected["title_version"] in title and registered["version"] is None
        doc[key] = registered
        checks.append(f"{key}_official_identity")
    assert {"date": "1966/2016", "dateType": "Collected"} in doc["observations_2016"]["dates"]
    checks.append("observation_2016_collected_dates")
    assert doc["analysis_2017"]["relatedIdentifiers"] == [
        {"relationType": "References", "relatedIdentifier": releases["observations_2017"]["doi"], "relatedIdentifierType": "DOI"}
    ]
    checks.append("analysis_2017_explicit_count_source")
    assert doc["analysis_2015"]["url"] == "https://www.mbr-pwrc.usgs.gov/bbs/bbs.html"
    checks.append("analysis_2015_legacy_destination")
    alternate = doc["additional_2015_registry"]
    assert alternate["publisher"] == releases["additional_2015_registry"]["publisher"]
    assert "the United States and Canada" in alternate["descriptions"][0]["description"]
    checks.append("alternate_registration_country_scope")
    assert doc["analysis_2025"]["publicationYear"] == releases["analysis_2025"]["registry_year"]
    checks.append("latest_candidate_publication_year")
    query = json.loads(sources["analytic_title_search"])
    titles = [item["attributes"]["titles"][0]["title"] for item in query["data"]]
    assert query["meta"]["total"] == len(titles) == 10
    assert not any("1966 - 2016" in title for title in titles)
    checks.append("bounded_analysis_title_query")
    for year in (2017, 2018):
        tag = f"availability_{year}"
        index = json.loads(sources[tag])["archived_snapshots"]["closest"]
        assert index["timestamp"] == evidence["online_archive"][f"viewer_{year}_capture"] and index["available"]
        assert "connection timeout" in sources[f"archive_{year}_body"]
        checks.extend((f"archive_index_capture_{year}", f"archive_body_unavailable_{year}"))
    for name in ("legacy_body", "sciencebase_2016_metadata"):
        assert "request was blocked" in sources[name]
        checks.append(f"{name}_access_block")
    return {"verified_hashes": len(sources), "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    baseline = evidence["baseline"]
    plan = subprocess.check_output(["git", "show", f"{baseline}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.14 | 建立 AI 模型—科学问题—数据需求映射表 |" in plan
    prior = subprocess.check_output(["git", "show", f"{baseline}:{evidence['prior_review']}"], cwd=ROOT, text=True)
    assert json.loads(prior)["original"]["doi"] == evidence["article_context"]["doi"]
    results = {}
    for fixture in json.loads((HERE / "fixtures.json").read_text()):
        actual = classify(evidence, fixture["claim"], fixture["value"])
        assert actual == fixture["expected"], fixture["id"]
        results[fixture["id"]] = actual
    report = {"baseline": baseline, "task": evidence["task"], "fixtures": results,
              "source_replay": replay(evidence, args.source_cache) if args.source_cache else None,
              "point_count_records_or_analysis_payload_retrieved": False}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
