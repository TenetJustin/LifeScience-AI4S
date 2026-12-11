"""Replay fixed release, manifest, citation and rights boundaries offline."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from collect import BASELINE, PAPER, SELECTED, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = json.loads((HERE / "review.json").read_text())
RECEIPTS = json.loads((HERE / "source_receipts.json").read_text())
ROWS = {item["id"]: item for item in RECEIPTS["sources"]}


def observed(source):
    return ROWS[source]["observed"]


def registered_relation(source, relation, doi):
    return any(
        entry["relationType"] == relation and entry["relatedIdentifier"] == doi
        for entry in observed(source)["relatedIdentifiers"]
    )


def published_archive(entry, name, parent, latest):
    metadata = observed("VECTOR_" + name)
    doi = observed("DOI_VECTOR_" + name)
    index = metadata["version_relation"]
    return (
        entry["record"] == metadata["id"] and entry["doi"] == metadata["doi"] == doi["doi"]
        and entry["version_index_zero_based"] == index["index"]
        and index["is_last"] == latest
        and entry["explicit_version_label"] is metadata["version_label"] is doi["version"] is None
        and entry["archive_created_date"] == metadata["created"].split("T")[0]
        and entry["issued_as_deposited"] == metadata["issued_in_metadata"] == doi["dates"][0]["date"]
        and entry["files"] == metadata["manifest_count"] and metadata["conceptdoi"] == parent
        and registered_relation("DOI_VECTOR_" + name, "IsVersionOf", parent)
        and registered_relation("DOI_VECTOR_CONCEPT", "HasVersion", entry["doi"])
    )


def archive_scope(case):
    old, new = case["earlier"], case["later"]
    parent = case["concept_doi"]
    history = observed("VECTOR_HISTORY")
    return (
        parent == observed("DOI_VECTOR_CONCEPT")["doi"] == "10.5281/zenodo.7646485"
        and published_archive(old, "V0", parent, False) and published_archive(new, "V1", parent, True)
        and [(row["id"], row["doi"]) for row in history["record_order"]] ==
        [(new["record"], new["doi"]), (old["record"], old["doi"])] and history["count"] == 2
        and case["difference_by_archive_metadata"] == RECEIPTS["manifest_difference"] == {
            "shared_name_size_and_archive_md5_match": 18,
            "shared_name_but_size_or_archive_md5_changed": 1, "earlier_only": 0, "later_only": 1,
        }
        and not any(case[key] for key in ("same_all_file_manifest", "all_atom_trajectory_verified",
                                          "selected_md5_computed_from_body", "component_or_code_specific_terms_independently_verified"))
    )


def paper_scope(case, prior):
    manifest = RECEIPTS["publisher_existing_public_evidence"]
    paper = observed("CROSSREF_ARTICLE")
    hints = manifest["scoped_links"]
    endpoint = ROWS["PUBLISHER_ENTRY"]
    return (
        manifest["prior_source_id"] == prior["source_id"] and manifest["source"] == prior["url"] == PAPER
        and manifest["metadata_sha256"] == prior["sha256"] and manifest["bytes"] == prior["bytes"]
        and endpoint["status"] == 303 and endpoint["method"] == "HEAD"
        and endpoint["headers"]["Location"].startswith("https://idp.nature.com/authorize?")
        and case["article_doi"] == paper["DOI"] and paper["type"] == "journal-article"
        and case["published"] == "2023-03-11" and paper["published"]["date-parts"] == [[2023, 3, 11]]
        and hints["data-availability-content"] == ["https://doi.org/" + case["data_availability_exact_archive"]]
        and hints["code-availability-content"] == ["https://doi.org/" + case["code_availability_exact_archive"]]
        and case["data_availability_exact_archive"] == case["code_availability_exact_archive"] == "10.5281/zenodo.7646486"
        and not case["article_directly_cites_later_version"]
    )


def asset_headers():
    earlier = {row["name"]: row for row in observed("VECTOR_V0")["selected_nonprogram_objects"]}
    later = {row["name"]: row for row in observed("VECTOR_V1")["selected_nonprogram_objects"]}
    if set(earlier) != set(later) or set(earlier) != set(SELECTED):
        return False
    for files, version in ((earlier, "V0"), (later, "V1")):
        for name, kind in ((SELECTED[0], "README_"), (SELECTED[1], "VECTOR_HEADER_")):
            record = ROWS[kind + version]
            if not (
                record["status"] == 200 and record["method"] == "HEAD"
                and record["url"] == files[name]["url"]
                and int(record["headers"]["Content-Length"]) == files[name]["bytes"]
                and record["headers"]["ETag"] is None
            ):
                return False
    return all(earlier[name]["archive_md5"] == later[name]["archive_md5"]
               and earlier[name]["bytes"] == later[name]["bytes"] for name in SELECTED)


def rights_and_trajectory(independent, vectors):
    original = observed("TRAJECTORY_RECORD")
    return (
        original["doi"] == independent["doi"] and original["conceptdoi"] == independent["concept_doi"]
        and original["manifest_count"] == 2 and independent["issued_as_deposited"] == original["issued_in_metadata"]
        and independent["concept_doi"] != vectors["concept_doi"] and not independent["article_supplement_or_same_release_chain"]
        and registered_relation("DOI_TRAJECTORY_RECORD", "IsVersionOf", independent["concept_doi"])
        and registered_relation("DOI_TRAJECTORY_CONCEPT", "HasVersion", independent["doi"])
        and vectors["archive_open_access"] and independent["archive_licence"] == vectors["archive_licence"] == "cc-by-4.0"
        and all(observed(key)["license"] == "cc-by-4.0" and observed(key)["access"] == "open"
                for key in ("VECTOR_V0", "VECTOR_V1", "TRAJECTORY_RECORD"))
        and all("cc-by-4.0" in {row.get("rightsIdentifier") for row in observed(key)["rightsList"]}
                for key in ("DOI_VECTOR_V0", "DOI_VECTOR_V1", "DOI_TRAJECTORY_RECORD"))
    )


def rejects(predicate, original, field, false_value, *extra):
    wrong = deepcopy(original)
    wrong[field] = false_value
    return not predicate(wrong, *extra)


def verify():
    phase05 = json.loads(subprocess.check_output(
        ["git", "show", f"{BASELINE}:{REVIEW['phase05_receipts']}"], cwd=ROOT, text=True))
    prior = next(row for row in phase05["sources"] if row["source_id"] == "WATER-BURST-NATURE-ARTICLE")
    vector, paper, trajectory, limits = (REVIEW[k] for k in ("vector_collection", "article_scope", "independent_trajectory", "limits"))
    return {
        "precise_requests_no_redirect_or_body": (
            REVIEW["baseline"] == RECEIPTS["baseline"] == BASELINE
            and not RECEIPTS["followed_redirects"] and not limits["followed_redirects"]
            and limits["file_body_requests"] == RECEIPTS["file_body_requests"] == 0
            and set(ROWS) == set(SOURCES) and Counter(row["status"] for row in ROWS.values()) == {200: 14, 303: 1}
            and all((ROWS[key]["method"], ROWS[key]["url"]) == source for key, source in SOURCES.items())
            and all(row["effective_url"] == row["url"]
                    and ("metadata_sha256" in row) == (row["method"] == "GET") for row in ROWS.values())
        ),
        "publisher_scoped_direct_archive_citations": paper_scope(paper, prior),
        "two_version_manifest_difference": archive_scope(vector),
        "selected_objects_and_headers_without_content_identity": asset_headers(),
        "independent_trajectory_and_archive_rights": rights_and_trajectory(trajectory, vector),
        "reject_later_article_citation_equal_manifests_and_payload_validation": (
            rejects(paper_scope, paper, "article_directly_cites_later_version", True, prior)
            and rejects(archive_scope, vector, "same_all_file_manifest", True)
            and rejects(archive_scope, vector, "selected_md5_computed_from_body", True)
            and rejects(rights_and_trajectory, trajectory, "article_supplement_or_same_release_chain", True, vector)
        ),
        "no_parameters_program_bodies_or_gates": (
            not any(limits[key] for key in ("sensitive_or_procedural_contents_retained", "formal_admission",
                                             "historical_mapping_changed"))
            and limits["g2"] == limits["g3"] == "open"
            and re.search(r'"(?:latitude|longitude|coordinates)"\s*:', json.dumps(RECEIPTS), re.I) is None
        ),
    }


if __name__ == "__main__":
    checks = verify()
    result = {"checks": checks, "passed": all(checks.values())}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
