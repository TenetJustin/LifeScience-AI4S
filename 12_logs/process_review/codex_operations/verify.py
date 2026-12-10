"""Replay selected process assertions and inventory fixed public repository logs."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "c72b4a9adca94504c29cc4ef2cc481d89ecc9165"
STAGES = {"source_retrieval", "data_processing", "engineering", "collaboration"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def point(value, pointer):
    for segment in pointer.split("/")[1:]:
        segment = segment.replace("~1", "/").replace("~0", "~")
        value = value[int(segment)] if isinstance(value, list) else value[segment]
    return value


def sources(event, known, blobs):
    if event["stage"] not in STAGES or not set(event["tool_ids"]) <= known:
        raise ValueError("undeclared process stage or tool identity")
    found = {}
    for ref in event["checks"]:
        path = ref["path"]
        if path not in blobs:
            blobs[path] = git("show", f"{BASELINE}:{path}")
        raw = blobs[path]
        matched = (point(json.loads(raw), ref["pointer"]) == ref["equals"] if "pointer" in ref
                   else ref["contains"] in raw.decode("utf-8"))
        if not matched:
            raise ValueError(f"{event['id']} does not match its fixed process evidence: {path}")
        found[path] = sha256(raw).hexdigest()
    return found


def run():
    inventory = json.loads((HERE / "events.json").read_text())
    if inventory["baseline"] != BASELINE:
        raise ValueError("process chronology must use the registered Git snapshot")
    tools = {name: 0 for name in inventory["tools"]}
    results = {}
    assertion_count = 0
    blobs = {}
    for event in inventory["events"]:
        key = event["id"]
        if key in results or not event["checks"] or not event["scope_limit"] or not event["operation"]:
            raise ValueError("process case has no traceable assertion and scope")
        for tool in event["tool_ids"]:
            tools[tool] += 1
        assertion_count += len(event["checks"])
        results[key] = {"stage": event["stage"], "source_sha256": sources(event, tools.keys(), blobs)}
    if not all(tools.values()):
        raise ValueError("tool declared without an observed process anchor")

    listing = git("ls-tree", "-r", "-z", BASELINE, "--", "12_logs").split(b"\0")
    log_index = {}
    for entry in filter(None, listing):
        meta, path = entry.decode("utf-8").split("\t", 1)
        _, kind, object_id = meta.split()
        if kind == "blob":
            log_index[path] = object_id
    registry = json.loads(git("show", f"{BASELINE}:TASK_TRACKER.json"))
    task_logs = {task["id"]: task["execution_log"] for task in registry["tasks"] if task["execution_log"]}
    tree_paths = set(git("ls-tree", "-r", "-z", "--name-only", BASELINE).decode("utf-8").split("\0"))
    absent = {task: source for task, source in task_logs.items() if source not in tree_paths}
    return {"baseline": BASELINE, "observed_process_events": len(results),
            "events_by_stage": dict(sorted(Counter(row["stage"] for row in results.values()).items())),
            "distinct_documented_tools": len(tools), "tool_event_counts": tools,
            "tested_assertions": assertion_count, "process_source_bindings": results,
            "tracked_log_paths": len(log_index), "tracked_log_blob_ids": log_index,
            "task_log_links": len(task_logs), "task_log_paths": task_logs,
            "task_log_links_not_in_baseline_tree": absent,
            "unlogged_activity_inferred": False, "efficiency_estimated": False,
            "data_collection_or_external_operation_performed": False}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
