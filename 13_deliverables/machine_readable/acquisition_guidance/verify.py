"""Check the acquisition index and saved offline replays against the fixed Git tree."""

from collections import Counter
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649"
INDEX = json.loads((HERE / "script_index.json").read_text())
RUN = json.loads((HERE / "offline_execution.json").read_text())


def repository_relative(text):
    if not isinstance(text, str) or not text:
        return False
    path = PurePosixPath(text)
    return (not path.is_absolute() and all(part not in {"..", ".git"} for part in path.parts)
            and path.as_posix() == text and path.parts[0] in {"11_validation"})


@lru_cache(maxsize=None)
def fixed_bytes(text):
    if not repository_relative(text) or not (ROOT / text).resolve().is_relative_to(ROOT):
        raise ValueError(f"Not an audited repository path: {text}")
    return subprocess.check_output(["git", "show", f"{BASELINE}:{text}"], cwd=ROOT)


def command_scope_matches(row):
    offline, live = row["offline"], row["live"]
    if len(offline) != 3 or offline[:2] != ["python", "-B"] or not repository_relative(offline[2]):
        return False
    folder = PurePosixPath(offline[2]).parent
    if folder != PurePosixPath(row["guide"]).parent:
        return False
    if row["kind"] == "offline_schema_and_fixtures":
        return live is None and PurePosixPath(offline[2]).name == "verify.py"
    if row["kind"] != "public_metadata_and_head":
        return False
    if row["id"] == "worldcover_precheck":
        return PurePosixPath(offline[2]).name == "precheck.py" and live == offline + ["--online"]
    return PurePosixPath(offline[2]).name == "verify.py" and live == ["python", "-B", str(folder / "collect.py")]


def statuses_match(row):
    if row["kind"] == "offline_schema_and_fixtures":
        return row["history"]["status_counts"] is None
    original = json.loads(fixed_bytes(row["historical_sources"]))
    entries = original.values() if row["id"] == "worldcover_precheck" else original["sources"]
    counts = Counter(str(entry.get("status", entry.get("http_status"))) for entry in entries)
    return counts == row["history"]["status_counts"]


def execution_matched(row, result):
    expected = fixed_bytes(row["expected"])
    return (
        result["argv"] == row["offline"]
        and result["return_code"] == result["stderr_bytes"] == 0
        and result["byte_equal_to_git_snapshot"]
        and sha256(expected).hexdigest() == result["expected_sha256"] == result["stdout_sha256"]
        and len(expected) == result["stdout_bytes"]
    )


def scope_closed(index, run):
    return (
        index["g3"] == "open"
        and not index["formal_payload_acquisition_executed"]
        and not index["catalogue_is_complete_inventory_of_future_acquisition"]
        and run["run_mode"] == "existing_offline_entry_points"
        and run["live_commands_executed"] == run["payload_transfers"] == 0
    )


def verify():
    items = INDEX["scripts"]
    executed = {result["id"]: result for result in RUN["commands"]}
    all_paths = set()
    for row in items:
        all_paths.update((row["guide"], row["expected"], row["historical_sources"], row["offline"][2]))
        all_paths.update(row["extra_immutable_inputs"])
        if row["live"] is not None:
            all_paths.add(row["live"][2])
    first, offline_only = items[0], items[-1]
    wrong_offline = deepcopy(first)
    wrong_offline["offline"].append("--online")
    wrong_script = deepcopy(offline_only)
    wrong_script["offline"][2] = "../outside.py"
    wrong_counts = deepcopy(first)
    wrong_counts["history"]["status_counts"] = {"200": 4}
    wrong_mode = deepcopy(RUN)
    wrong_mode["live_commands_executed"] = 1
    checks = {
        "fixed_baseline_and_unique_index_entries": (
            INDEX["baseline"] == RUN["baseline"] == BASELINE
            and INDEX["schema_version"] == "acquisition-script-index-1" and INDEX["task_id"] == "16.10"
            and len(items) == len(executed) == len({row["id"] for row in items}) == 7
            and Counter(row["kind"] for row in items) == {"public_metadata_and_head": 5, "offline_schema_and_fixtures": 2}
        ),
        "repository_paths_and_worktree_bytes_match_git": all(
            repository_relative(text) and (ROOT / text).read_bytes() == fixed_bytes(text) for text in sorted(all_paths)
        ),
        "separate_fixed_online_and_offline_commands": all(command_scope_matches(row) for row in items),
        "archive_http_counts_match_original_receipts": all(statuses_match(row) for row in items),
        "all_actual_offline_replays_match_the_pinned_expected_bytes": all(execution_matched(row, executed[row["id"]]) for row in items),
        "negative_inputs_reject_live_switch_escape_wrong_status_or_scope": (
            not command_scope_matches(wrong_offline) and not command_scope_matches(wrong_script)
            and not statuses_match(wrong_counts) and not scope_closed(INDEX, wrong_mode)
        ),
        "g3_and_payload_boundaries_explicit": scope_closed(INDEX, RUN),
    }
    return {"checks": checks, "fixed_paths_checked": len(all_paths), "offline_commands_evidenced": len(executed),
            "passed": all(checks.values())}


if __name__ == "__main__":
    output = verify()
    print(json.dumps(output, indent=2))
    raise SystemExit(0 if output["passed"] else 1)
