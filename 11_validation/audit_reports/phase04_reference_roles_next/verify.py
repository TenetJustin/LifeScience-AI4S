"""Replay publication, product and archive evidence for Dynamic World."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def normalized(value):
    return " ".join(value.split())


def xml_text(node):
    return normalized("".join(node.itertext()))


def claim_result(evidence, claim, value):
    roles = evidence["reference_roles"]
    if claim in evidence["releases"]:
        return "confirmed_scope" if value == evidence["releases"][claim]["doi"] else "scope_mismatch"
    if claim == "author_holdout":
        heldout = roles["training_holdout"]
        known = ["image", "other_images_same_locations"]
        return "confirmed_scope" if value == known and all(heldout[k] for k in known) else "scope_mismatch"
    if claim == "agreement":
        actor, result, n = value
        supported = {
            "model": roles["author_model_to_consensus_pct"],
            "non_expert": roles["author_non_expert_to_consensus_pct"],
        }
        return "confirmed_scope" if supported[actor] == result and n == roles["test_tiles"] else "scope_mismatch"
    if claim == "annual_comparison":
        comparator = roles["annual_comparator"]
        keys = ("agreement_pct", "native_resolution_m", "same_examples")
        return "confirmed_scope" if value == [comparator[k] for k in keys] else "scope_mismatch"
    if claim == "participant_rule_confirmed":
        assert not roles["consensus_operational_definition_fully_reconciled"]
        return "unresolved_conflict"
    if claim == "population_score":
        assert "not design-based" in roles["confusion_matrix_scope"]
        return "unsupported_scope"
    pending = {
        "external_reproduction": roles["training_holdout"]["external_independent_replication_verified"],
        "exact_time_overlap": roles["annual_comparator"]["identical_observation_window"],
        "annual_aggregate_score": roles["arbitrary_temporal_aggregate_accuracy_verified"],
        "exact_runtime_match": roles["catalog"]["paper_exact_per_image_algorithm_and_qa_revisions_verified"],
    }
    assert not pending[claim], claim
    return "unverified"


def source_replay(evidence, directory):
    snapshots = {}
    for source in evidence["sources"]:
        raw = (directory / source["cache_name"]).read_bytes()
        assert len(raw) == source["bytes"], source["id"]
        assert sha256(raw).hexdigest() == source["sha256"], source["id"]
        snapshots[source["id"]] = raw.decode()
    xml = ElementTree.fromstring(snapshots["publisher_archive"])
    paper = evidence["article"]
    archive_paper = xml.find("./front/article-meta")
    assert archive_paper.findtext("./article-id[@pub-id-type='doi']") == paper["doi"]
    assert archive_paper.findtext("./article-id[@pub-id-type='pmcid-ver']") == paper["xml_id"]
    published = archive_paper.find("./pub-date[@pub-type='epub']")
    date = f"{published.findtext('year')}-{int(published.findtext('month')):02d}-{int(published.findtext('day')):02d}"
    assert date == paper["published"]
    checks = ["article_identifier", "article_archive_revision", "publisher_epublication_date"]
    html = snapshots["publisher"]
    assert all(f'id="{marker}"' in html for marker in ("Sec11", "Sec12", "Sec17", "Tab10"))
    checks.append("publisher_evaluation_anchors")

    markers = {
        "training_support_pair": ("Sec5", "Annotations created using Sentinel-2 Level 2 A Surface Reflectance imagery are paired with masked and normalized Sentinel-2 Level 1 C Top of Atmosphere imagery"),
        "validation_excluded": ("Sec9", "these tiles were excluded from training and online validation"),
        "validation_same_location_excluded": ("Sec11", "Neither the validation images, nor other images from the same locations were available to the model during training"),
        "model_reference_agreement": ("Sec11", "Overall agreement between these single-image Dynamic World model outputs and the expert labels was observed to be 73.8%"),
        "human_reference_agreement": ("Sec11", "non-expert to expert agreement of 77.8%"),
        "caption_consensus_minimum_two": ("Tab7", "where at least two experts labeled and all agreed"),
        "prose_consensus_single_case": ("Sec9", "where one expert had an opinion and the other two did not"),
        "comparison_resampling": ("Sec12", "upsampled the data to 10 m using nearest-neighbor resampling"),
        "comparison_crosswalking": ("Sec12", "cross-walking was necessary"),
        "population_accuracy_scope": ("Sec17", "our confusion matrices are not population confusion matrices"),
        "derived_product_sampling": ("Sec17", "Reference sample design should reflect user-specified temporal aggregation"),
        "test_doi_in_article": ("Sec8", evidence["releases"]["test"]["doi"]),
        "train_doi_in_article": ("Sec8", evidence["releases"]["training"]["doi"]),
    }
    for name, (section_id, marker) in markers.items():
        node = xml.find(f".//*[@id='{section_id}']")
        assert marker.casefold() in xml_text(node).casefold(), name
        checks.append(name)

    table = xml.find(".//table-wrap[@id='Tab10']")
    table_rows = [[xml_text(cell) for cell in row] for row in table.findall(".//tbody/tr")]
    assert ["Dynamic World (NRT)", "Yes", "Yes", "73.8%", "10", "409"] in table_rows
    assert ["ESA CGLS ProbaV 2019", "No", "Yes", "66.3%", "100", "409"] in table_rows
    checks += ["comparison_dynamic_world_row", "comparison_annual_product_row"]

    catalog_raw = snapshots["catalog"]
    catalog = normalized(unescape(re.sub(r"<[^>]+>", " ", catalog_raw)))
    for key, marker in {
        "catalog_single_scene_role": "Each image in the Dynamic World collection corresponds to an individual Sentinel-2 L1C asset",
        "catalog_label_semantics": "Index of the band with the highest estimated probability",
        "catalog_nine_classes": "class probabilities and label information for nine classes",
        "catalog_data_namespace": evidence["reference_roles"]["catalog"]["id"],
    }.items():
        assert marker in catalog, key
        checks.append(key)
    for field in evidence["reference_roles"]["catalog"]["per_image_version_fields"]:
        assert field in catalog, field
        checks.append(field)

    training = json.loads(snapshots["training_registry"])["data"]["attributes"]
    testing = json.loads(snapshots["test_registry"])["data"]["attributes"]
    zenodo = json.loads(snapshots["test_archive"])
    releases = evidence["releases"]
    for key, doc in (("training", training), ("test", testing)):
        release = releases[key]
        assert doc["doi"] == release["doi"] and doc["version"] == release["version"]
        assert doc["rightsList"][0]["rightsIdentifier"] == release["license"]
        checks += [f"{key}_doi_and_version", f"{key}_license"]
    assert zenodo["doi"] == testing["doi"] and zenodo["conceptdoi"] == releases["test"]["concept_doi"]
    assert zenodo["metadata"]["version"] == testing["version"]
    checks += ["zenodo_release_and_concept", "zenodo_version"]
    return {"verified_source_hashes": len(snapshots), "source_checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    evidence = json.loads((HERE / "evidence.json").read_text())
    plan = subprocess.check_output(["git", "show", f"{evidence['baseline']}:MASTER_PLAN.md"], cwd=ROOT, text=True)
    assert "| 04.15 | 识别传统科学数据体系对 AI 需求的覆盖缺口 |" in plan
    results = {}
    for fixture in json.loads((HERE / "fixtures.json").read_text()):
        result = claim_result(evidence, fixture["claim"], fixture["value"])
        assert result == fixture["expected"], fixture["id"]
        results[fixture["id"]] = result
    outcome = {
        "baseline": evidence["baseline"],
        "task": evidence["task"],
        "fixture_results": results,
        "source_receipts": len(evidence["sources"]),
        "source_failures_recorded": len(evidence["failed_attempts"]),
        "source_replay": source_replay(evidence, args.source_cache) if args.source_cache else None,
        "scientific_rerun_performed": False,
    }
    print(json.dumps(outcome, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
