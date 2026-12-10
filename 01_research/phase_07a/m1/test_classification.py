"""Run the inherited metadata fixtures and M1 classification fixtures."""

import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from build_schema import VERSION, build
from validate import HERE, UPSTREAM, M1Validator, original

A = dict(registry_id="fixture-a-v1", scheme_version="fixture-v1", code="TEST-A01")
E = dict(registry_id="fixture-e-v1", scheme_version="fixture-v1", code="TEST-E01")
OLD = dict(registry_id="fixture-a-v0", scheme_version="fixture-v0", code="TEST-A00")
CANDIDATE = dict(scheme="E", taxonomy_version="m1-draft.1", node_id="E05.02.03",
                 reason="M1 test fixture")
REGISTRY = dict(registry_version="1", publications=[
    dict(registry_id=slot["registry_id"], scheme=scheme, scheme_version=slot["scheme_version"],
         state=state, release_reference=f'urn:fixture:{slot["registry_id"]}', codes=[slot["code"]])
    for slot, scheme, state in [(A, "A", "published"), (E, "E", "published"), (OLD, "A", "retired")]
])


def run():
    original_suite = original.load_json(UPSTREAM / "validation_cases.json")
    historic = original.run_cases(original.BundleValidator(UPSTREAM), original_suite)
    adapted = deepcopy(original_suite)
    for bundle in adapted["fixtures"].values():
        for dataset in bundle["records"]["dataset"]:
            dataset["schema_version"] = VERSION
    if original.load_json(HERE / "dataset.schema.json") != build():
        raise AssertionError("M1 dataset schema needs to be rebuilt")
    project = M1Validator()
    test_registry = M1Validator(formal_registry=REGISTRY)
    inherited = original.run_cases(project, adapted)
    base = adapted["fixtures"]["openneuro_internal"]
    cases = []

    def check(case_id, expected, validator, **fields):
        bundle = deepcopy(base)
        bundle["records"]["dataset"][0].update(fields)
        actual = {issue["code"] for issue in validator.validate(bundle)}
        cases.append(dict(case_id=case_id, expected=sorted(expected), actual=sorted(actual),
                          passed=set(expected) == actual))

    check("one-primary-per-track", [], test_registry, classification={"A": A, "E": E})
    check("one-track-only", [], test_registry, classification={"A": A})
    check("no-primary-research-stage", [], project, classification_candidates=[CANDIDATE])
    check("split-research-history-and-references", [], test_registry, classification={"E": E},
          classification_candidates=[CANDIDATE],
          classification_history=[dict(kind="previous_candidate", scheme="E", node_id="E05.03.01.01",
                                       taxonomy_version="phase03-v1.0", reason="Prior research"),
                                  dict(kind="previous_formal", scheme="A", reason="Retired fixture", **OLD)],
          classification_references=[dict(CANDIDATE, relation="see_also")])
    check("legacy-array-repeats-track-with-different-codes", ["schema"], test_registry,
          classification=[dict(A, scheme="A"), dict(A, scheme="A", code="TEST-A02")])
    check("two-primary-values-in-same-track", ["schema"], test_registry,
          classification={"A": [A, dict(A, code="TEST-A02")]})
    check("unregistered-code", ["classification_code"], test_registry,
          classification={"A": dict(A, code="TEST-A02")})
    check("wrong-version", ["classification_version"], test_registry,
          classification={"A": dict(A, scheme_version="wrong")})
    check("wrong-track", ["classification_version"], test_registry, classification={"A": E})
    check("retired-primary", ["classification_inactive"], test_registry, classification={"A": OLD})
    check("unpublished-production-registry", ["classification_registry"], project, classification={"A": A})
    check("dreq-is-not-a-formal-code", ["schema"], test_registry,
          classification={"A": dict(A, code="DREQ-0001")})
    check("candidate-cannot-be-used-as-formal-shape", ["schema"], project, classification={"E": CANDIDATE})
    check("moved-id-absent-in-new-version", ["classification_research_path"], project,
          classification_candidates=[dict(CANDIDATE, node_id="E05.03.01.01")])
    check("new-id-absent-in-prior-version", ["classification_research_path"], project,
          classification_candidates=[dict(CANDIDATE, taxonomy_version="phase03-v1.0")])
    check("unsupported-classification-reference-type", ["schema"], project,
          classification_references=[dict(CANDIDATE, relation="official_primary")])
    with TemporaryDirectory() as directory:
        path = Path(directory) / "duplicate_key.json"
        item = original.json_text(A).strip()
        path.write_text('{"classification":{"A":' + item + ',"A":' + item + '}}')
        try:
            original.load_json(path)
        except ValueError as error:
            if "Duplicate JSON key 'A'" not in str(error):
                raise
            duplicate = True
        else:
            duplicate = False
        cases.append(dict(case_id="duplicate-json-key-refused", passed=duplicate))
    return dict(original_cases=historic["summary"], migrated_cases=inherited["summary"],
                classification_cases=cases, passed=historic["passed"] and inherited["passed"]
                and all(case["passed"] for case in cases))


if __name__ == "__main__":
    result = run()
    sys.stdout.write(original.json_text(result))
    raise SystemExit(not result["passed"])
