#!/usr/bin/env python3
"""Replay the archived findings with inputs and validators from the original commit."""

import subprocess
import sys
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "a43124bd50640c6975553c278853c1aa532300f5"
INPUTS = (
    "01_research/phase_07a/phase07a_v0.1.0",
    "01_research/phase_07a/m1",
    "02_taxonomy/m1/candidate_nodes.json",
    "02_taxonomy/phase_03/review/definitions.json",
    "04_standards/m1/formal_classification_registry.json",
)


def main():
    archive = subprocess.check_output(["git", "archive", BASELINE, "--", *INPUTS], cwd=ROOT)
    with TemporaryDirectory(prefix="phase07-relation-baseline-") as path:
        snapshot = Path(path)
        subprocess.run(["tar", "-x", "-C", str(snapshot)], input=archive, check=True)
        report = snapshot / HERE.relative_to(ROOT)
        report.mkdir(parents=True)
        for name in ("verify.py", "relation_rules.json", "source_receipts.json"):
            copyfile(HERE / name, report / name)
        output = subprocess.check_output([sys.executable, "-B", str(report / "verify.py")], cwd=snapshot)
    if output != (HERE / "verification.json").read_bytes():
        raise ValueError("Replayed result differs from the historical receipt")
    sys.stdout.buffer.write(output)


if __name__ == "__main__":
    main()
