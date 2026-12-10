"""Verify the proposed scope for row 226 and its preserved evidence."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess


BATCH = Path(__file__).resolve().parent
REPO = BATCH.parents[2]


def read(name):
    return json.loads((BATCH / name).read_text(encoding="utf-8"))


def at_commit(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:02_taxonomy/{path}"],
        cwd=REPO, encoding="utf-8",
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify_conditions(review, patch, mapping):
    check(review["baseline_mapping"] == mapping, "row snapshot")
    change, = patch["changes"]
    check((change["registry"], change["row"], change["field"]) ==
          ("mapping_proposals", 226, "scope_condition"), "edit location")
    check(change["before"] == mapping["scope_condition"] != change["after"], "patch precondition")
    after = deepcopy(mapping)
    after[change["field"]] = change["after"]
    check({key for key in after if after[key] != mapping[key]} == {"scope_condition"}, "edited fields")
    check(after["base_relation"] == "equivalent" and after["proposed_relation"] == "overlap_candidate", "relation history")
    check(after["status"] == "under_scientific_review", "status")
    check(after["usable_for_automatic_conversion"] is after["exact_match_authorized"] is False, "code guard")
    for previous in patch["neighbors"]:
        relative = (BATCH / previous["batch"]).resolve().relative_to(BATCH.parents[1])
        neighbor = json.loads(at_commit(review["baseline"], relative.as_posix()))
        check(previous["same_field"] is False, previous["batch"])
        for item in neighbor["changes"]:
            check(item.get("row") != 226, "no old row proposal")
            check(item.get("id") not in {mapping["a"], mapping["e"]}, "no old node proposal")


def verify_receipts(source_data, review, nodes):
    sources = {item["id"]: item for item in source_data["sources"]}
    check(len(sources) == len(source_data["sources"]), "unique source receipts")
    selected = {key for key, row in sources.items() if row["used"]}
    cases = {item["id"]: item for item in review["cases"]}
    check(len(cases) == len(review["cases"]), "unique real cases")
    check(set.union(*(set(case["sources"]) for case in cases.values())) == selected, "trace receipt usage")
    for row in sources.values():
        if row["used"]:
            check(row["http_status"] == 200 and row["bytes"] > 0, row["id"])
            check(re.fullmatch("[a-f0-9]{64}", row["sha256"]) is not None, row["id"])
        else:
            check(row["http_status"] in {403, 404} and row["error"], row["id"])
        check(row["locator"] and row["observed"]["scope"], row["id"])

    report = cases["IPBES_NEXUS_V5"]
    native = sources["IPBES_VERSION_NATIVE"]["observed"]
    version_doi = sources["IPBES_SPECIFIC"]["observed"]
    concept = sources["IPBES_CONCEPT"]["observed"]
    check(report["concept_doi"] == concept["doi"] == version_doi["parent_doi"], "IPBES concept and version relation")
    check(report["version"]["doi"] == native["doi"] == version_doi["doi"] != concept["doi"], "version DOI")
    check(report["version"]["version"] == native["version"] == "v5" and version_doi["version"] is None, "specific edition source")
    check(report["version"]["issued"] == native["issued"] == version_doi["issued"] == "2025-06-16", "release date")
    check(int(native["issued"][:4]) != native["suggested_citation_year"], "citation year remains separate")
    old, = report["other_versions"]
    check(old["doi"] != report["version"]["doi"] and {old["doi"], report["version"]["doi"]} <= set(concept["version_dois"]), "versions")
    check(old["version"] == sources["IPBES_PREVIOUS_NATIVE"]["observed"]["version"] == "v1", "early edition")
    for scheme, assessment in report["track_scope"].items():
        check(all(nodes[root]["parent_id"] == f"{scheme}-ROOT" for root in assessment["candidate_roles"]), scheme)
        check(assessment["verified_qualifying_roots"] is None and
              assessment["conclusion_evidence_trace"] is None and
              assessment["division_recovery_result"] is None, "unverified real evidence")

    handbook = cases["NAP_DRI_ENERGY"]
    check(handbook["version"]["doi"] == sources["NAP_DRI_DOI"]["observed"]["doi"], handbook["id"])
    check(handbook["version"]["number"] is None and handbook["role"] == "thematic_expert_consensus_synthesis", handbook["id"])
    checklist = cases["CHINA_CHECKLIST_2023"]
    gbif = sources["COL_GBIF_RECORD"]["observed"]
    checklistbank = sources["COL_VERSIONED"]["observed"]
    check(checklist["version"] == {key: gbif[key] for key in ("doi", "version")}, checklist["id"])
    check(checklist["separate_registration"] == {key: checklistbank[key] for key in ("doi", "version")}, "separate registration")
    check(checklist["version"]["doi"] != checklist["separate_registration"]["doi"], "no registry ID inheritance")
    graph = cases["OPENBIODIV_GRAPH"]
    check(graph["version"] is None and graph["evidence_doi"] == sources["OPENBIODIV_PUBLISHER"]["observed"]["doi"], graph["id"])
    check(cases["CENTRAL_INDEX"]["version"] is None and cases["CENTRAL_INDEX"]["role"] == "bibliographic_index", "CENTRAL index")
    check(all(case["disposition"] != "qualified" for case in cases.values()), "real dual-track match not demonstrated")
    return len(sources), len(selected)


def replay_fixtures(rows, nodes):
    outputs = {}
    for row in rows:
        result = {}
        for scheme, roots in row["scope"].items():
            check(all(nodes[root]["parent_id"] == f"{scheme}-ROOT" for root in roots), row["id"])
            result[scheme] = (
                len(set(roots)) >= 2
                and row["release_verified"]
                and row["synthesis_deliverable"]
                and row["claims_and_traceable_evidence"]
                and not row["restorable_after_split"]
            )
        check(result == row["expected"], row["id"])
        outputs[row["id"]] = result
    check(len(outputs) == len(rows), "unique fixtures")
    return outputs


def run():
    review = read("review.json")
    patch = read(review["patch"])
    source_data = read("source_receipts.json")
    baseline = review["baseline"]
    check(baseline == patch["baseline"] == source_data["baseline"], "baseline")
    check(review["g2"] == "open" and patch["status"] == "proposed_not_applied", "review state")
    check(review["formal_acceptance"] is review["automatic_conversion"] is False, "candidate only")
    check(review["asset_payloads_fetched"] == source_data["asset_payloads_fetched"] == 0, "metadata only")
    rows = at_commit(baseline, "science_review/mapping_proposals.jsonl").splitlines()
    mapping = next(row for row in map(json.loads, rows) if row["row"] == 226)
    verify_conditions(review, patch, mapping)
    tree = json.loads(at_commit(baseline, "m1/candidate_nodes.json"))
    check(tree["g2"] == "open", "baseline G2")
    nodes = {node["node_id"]: node for node in tree["nodes"]}
    sources, used = verify_receipts(source_data, review, nodes)
    return {
        "result": "passed_candidate_scope_version_and_boundary_replay",
        "baseline": baseline, "row": 226, "candidate_relation": mapping["proposed_relation"],
        "candidate_fields_replayed": len(patch["changes"]), "patch_on_repository": "not_applied",
        "published_boundary_cases": len(review["cases"]),
        "empirically_qualified_mapping_cases": 0,
        "synthetic_fixtures": replay_fixtures(review["synthetic_fixtures"], nodes),
        "source_receipts": sources, "used_source_receipts": used, "asset_payloads_fetched": 0,
        "formal_acceptance": False, "g2": review["g2"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
