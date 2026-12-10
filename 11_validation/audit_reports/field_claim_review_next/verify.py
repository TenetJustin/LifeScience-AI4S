"""Replay exact source fields for a bounded independent review of claims."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "c72b4a9adca94504c29cc4ef2cc481d89ecc9165"
VERDICTS = {"supported_within_scope", "unsupported_inference", "unverified", "conflicting"}


def inspect(packet):
    if packet["baseline"] != BASELINE:
        raise ValueError("field audit baseline changed")
    cached = {}
    outcomes = {}
    for case in packet["cases"]:
        key = case["id"]
        if key in outcomes or case["verdict"] not in VERDICTS:
            raise ValueError("field review identity or disposition is invalid")
        if not all((case["field"], case["claim"], case["rationale"], case["observations"])):
            raise ValueError(f"missing claim evidence or scope: {key}")
        for obs in case["observations"]:
            path = obs["path"]
            if path not in cached:
                raw = subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)
                cached[path] = (sha256(raw).hexdigest(), json.loads(raw))
            value = cached[path][1]
            for token in obs["pointer"].split("/")[1:]:
                value = value[int(token)] if isinstance(value, list) else value[token]
            if type(value) is not type(obs["value"]) or value != obs["value"]:
                raise ValueError(f"claim binding did not replay: {key}:{obs['pointer']}")
        outcomes[key] = case["verdict"]
    return {"baseline": BASELINE, "states": dict(sorted(Counter(outcomes.values()).items())),
            "cases": outcomes, "source_sha256": {path: value[0] for path, value in cached.items()},
            "anchors_rechecked": sum(len(case["observations"]) for case in packet["cases"]),
            "scope": "selected real metadata cases; scientific dispositions reviewed separately from JSON replay",
            "formal_field_approval": False, "real_data_payloads_downloaded": 0}


if __name__ == "__main__":
    packet = json.loads((HERE / "cases.json").read_text())
    print(json.dumps(inspect(packet), ensure_ascii=False, indent=2))
