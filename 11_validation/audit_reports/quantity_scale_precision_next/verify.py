"""Verify exact scale quantity semantics using the frozen and current normal CLI."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import tarfile
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HISTORICAL_REPLAY = HERE.parent / "quantity_semantic_recheck_next/verify.py"
SHARED = runpy.run_path(str(HISTORICAL_REPLAY))
CLI = SHARED["CLI"]
QUANTITY = CLI.with_name("quantity_semantics.py")


def make_fixture(case, profile):
    # Use the established specimen builder for evidence and change only the scale row.
    bundle, context = SHARED["build_fixture"](dict(case, metric="records"), profile)
    scale = bundle["records"]["dataset"][0]["scale"][0]
    scale["metric"] = case["metric"]
    scale["method"] = case["method"]
    for proof in bundle["records"]["evidence"]:
        field = proof["target"]["pointer"].rsplit("/", 1)[-1]
        if field in ("metric", "method"):
            proof["raw"] = proof["normalized"] = scale[field]
    if case.get("dimension"):
        context["quantities"]["/records/dataset/0/scale/0/quantity"] = {"dimension": case["dimension"]}
    return bundle, context


def result_shape(return_code, response):
    assert "runner_error" not in response, response
    audit = response["quantity_audit"]
    assert audit["formal_adoption"] is False
    return {"state": audit["status"], "exit": return_code,
            "codes": sorted({item["code"] for item in audit["findings"]}),
            "native_codes": SHARED["error_codes"](response)}


def run_case(job, baseline, work, baseline_only):
    case, profile = job
    bundle, context = make_fixture(case, profile)
    fixture = work / f'{case["id"]}-{profile}.json'
    sidecar = fixture.with_suffix(".context.json")
    for path, document in ((fixture, bundle), (sidecar, context)):
        path.write_text(SHARED["literal_json"](document) + "\n", encoding="utf-8")
    raw = SHARED["call"](baseline, [fixture])
    args = [fixture, "--quantity-context", sidecar]
    before = result_shape(*SHARED["call"](baseline, args))
    if "native_code" in case:
        assert case["native_code"] in SHARED["error_codes"](raw[1])
    assert before["state"] == case["before"], (case["id"], profile, before)
    row = {"case": case["id"], "profile": profile, "before": before,
           "fixture_sha256": sha256(fixture.read_bytes()).hexdigest()}
    if not baseline_only:
        assert raw == SHARED["call"](ROOT, [fixture]), (case["id"], profile, "default changed")
        after = result_shape(*SHARED["call"](ROOT, args))
        assert after["state"] == case["after"], (case["id"], profile, after)
        if "code" in case:
            assert case["code"] in after["codes"], (case["id"], profile, after)
        if "native_code" in case:
            assert case["native_code"] in after["native_codes"]
        assert after["exit"] == int(after["state"] not in {"bounded_check_passed", "not_applicable"})
        row.update(default_comparison_unchanged=True, after=after)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-only", action="store_true")
    selected = parser.parse_args()
    spec = json.loads((HERE / "cases.json").read_text(), parse_float=Decimal)
    cases = spec["cases"]
    profiles = ("internal", "release")
    jobs = [(case, profile) for case in cases for profile in profiles]
    metrics = json.loads((ROOT / CLI.with_name("dataset.schema.json")).read_bytes())
    accepted_metrics = metrics["properties"]["scale"]["items"]["properties"]["metric"]["enum"]
    if not selected.baseline_only:
        current = runpy.run_path(str(ROOT / QUANTITY))
        assert set(current["METRIC_KINDS"]) == set(accepted_metrics)
    with TemporaryDirectory(prefix="ai4s-scale-qa-") as scratch:
        baseline = Path(scratch) / "baseline"
        baseline.mkdir()
        files = (*SHARED["BASE_FILES"], QUANTITY)
        data = subprocess.check_output(["git", "archive", spec["baseline"], *map(str, files)], cwd=ROOT)
        with tarfile.open(fileobj=BytesIO(data)) as archive:
            archive.extractall(path=baseline, filter="data")
        old_hash = sha256((baseline / QUANTITY).read_bytes()).hexdigest()
        with ThreadPoolExecutor(max_workers=6) as pool:
            replay = list(pool.map(lambda job: run_case(job, baseline, Path(scratch), selected.baseline_only), jobs))
    new_hash = None if selected.baseline_only else sha256((ROOT / QUANTITY).read_bytes()).hexdigest()
    print(json.dumps({"baseline": spec["baseline"], "baseline_quantity_sha256": old_hash,
                      "candidate_quantity_sha256": new_hash, "profiles": profiles, "cases": len(cases),
                      "assertions_passed": len(replay), "formal_profile_released": False,
                      "real_assets_checked": 0, "g2": "open", "schema_scale_metrics": accepted_metrics,
                      "replay": replay},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
