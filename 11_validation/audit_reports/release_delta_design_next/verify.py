"""Stage a release delta against two pinned manifests without modifying either one."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re


DIGEST = re.compile(r"[a-f0-9]{64}")


def manifest_sha256(manifest):
    serialized = json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(serialized.encode()).hexdigest()


def valid_manifest(manifest):
    for field in ("asset_id", "release_id"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            return False
    if not isinstance(manifest.get("files"), dict):
        return False
    for path, item in manifest["files"].items():
        if not isinstance(path, str) or "\\" in path or any(
            part in {"", ".", ".."} for part in path.split("/")
        ):
            return False
        if not isinstance(item, dict) or type(item.get("bytes")) is not int or item["bytes"] < 0:
            return False
        if not isinstance(item.get("sha256"), str) or not DIGEST.fullmatch(item["sha256"]):
            return False
    return True


def stage_update(current, target, change):
    if not valid_manifest(current) or not valid_manifest(target):
        return {"status": "manifest_invalid_or_incomplete"}
    if current["asset_id"] != target["asset_id"] or change.get("asset_id") != target["asset_id"]:
        return {"status": "asset_mismatch"}
    if change.get("target_release") != target["release_id"]:
        return {"status": "target_release_mismatch"}
    if change.get("target_manifest_sha256") != manifest_sha256(target):
        return {"status": "target_manifest_mismatch"}

    if current["release_id"] == target["release_id"]:
        status = "already_applied" if current == target else "mutated_release_identity"
        return {"status": status}
    if change.get("base_release") != current["release_id"]:
        return {"status": "stale_base_release"}
    if change.get("base_manifest_sha256") != manifest_sha256(current):
        return {"status": "base_manifest_mismatch"}
    if change.get("predecessor_evidence_verified") is not True:
        return {"status": "predecessor_unverified"}

    before, after = current["files"], target["files"]
    kinds = {
        "add": sorted(after.keys() - before.keys()),
        "remove": sorted(before.keys() - after.keys()),
        "replace": sorted(path for path in before.keys() & after.keys() if before[path] != after[path]),
    }
    if change.get("operations") != kinds:
        return {"status": "delta_operations_mismatch"}
    staged = dict(before)
    for path in kinds["remove"]:
        del staged[path]
    for path in kinds["add"] + kinds["replace"]:
        staged[path] = after[path]
    candidate = {**target, "files": staged}
    if manifest_sha256(candidate) != change["target_manifest_sha256"]:
        return {"status": "replayed_manifest_mismatch"}
    return {
        "status": "manifest_update_ready",
        "file_verification": "pending_release_scoped_fixity",
        "counts": {kind: len(paths) for kind, paths in kinds.items()},
    }


def run_checks():
    checks = {}

    def check(name, status, current, target, change):
        originals = deepcopy((current, target, change))
        result = stage_update(current, target, change)
        if result["status"] != status or (current, target, change) != originals:
            raise ValueError(f"{name}: {result}")
        checks[name] = result

    def file_entry(data):
        return {"bytes": len(data), "sha256": sha256(data).hexdigest()}

    first = {"asset_id": "fixture-land-cover", "release_id": "fixture-a", "files": {
        "north.csv": file_entry(b"abc"), "old.csv": file_entry(b"old"), "notes.txt": file_entry(b"doc"),
    }}
    second = {"asset_id": first["asset_id"], "release_id": "fixture-b", "files": {
        "north.csv": file_entry(b"xyz"), "south.csv": file_entry(b"new"), "notes.txt": file_entry(b"doc"),
    }}
    update = {
        "asset_id": first["asset_id"],
        "base_release": first["release_id"], "target_release": second["release_id"],
        "base_manifest_sha256": manifest_sha256(first), "target_manifest_sha256": manifest_sha256(second),
        "predecessor_evidence_verified": True,
        "operations": {"add": ["south.csv"], "remove": ["old.csv"], "replace": ["north.csv"]},
    }
    check("add_remove_replace", "manifest_update_ready", first, second, update)
    check("idempotent_retry", "already_applied", second, second, update)
    check("stale_current_pointer", "stale_base_release", {**first, "release_id": "fixture-c"}, second, update)
    check("unexpected_base_content", "base_manifest_mismatch", {**first, "files": {}}, second, update)
    check("unexpected_target_content", "target_manifest_mismatch", first, {**second, "files": {}}, update)
    check("cross_asset", "asset_mismatch", first, {**second, "asset_id": "other"}, update)
    check("target_version_mismatch", "target_release_mismatch", first, second, {**update, "target_release": "other"})
    check("same_id_changed_content", "mutated_release_identity", {**second, "files": {}}, second, update)
    check("series_membership_alone", "predecessor_unverified", first, second,
          {**update, "predecessor_evidence_verified": False})
    check("omitted_removal", "delta_operations_mismatch", first, second, {**update, "operations": {
        **update["operations"], "remove": [],
    }})
    check("repeated_replace", "delta_operations_mismatch", first, second, {**update, "operations": {
        **update["operations"], "replace": ["north.csv", "north.csv"],
    }})
    check("unsafe_logical_path", "manifest_invalid_or_incomplete", first, {**second, "files": {
        "../north.csv": file_entry(b"xyz"),
    }}, update)
    check("incomplete_file_fixity", "manifest_invalid_or_incomplete", first, {**second, "files": {
        "north.csv": {"bytes": 3},
    }}, update)
    metadata_update = {**second, "files": first["files"]}
    check("metadata_only_release", "manifest_update_ready", first, metadata_update, {
        **update, "target_manifest_sha256": manifest_sha256(metadata_update),
        "operations": {"add": [], "remove": [], "replace": []},
    })

    receipts = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    if len(receipts) != 4 or not all(r["status"] == 200 and DIGEST.fullmatch(r["sha256"]) for r in receipts):
        raise ValueError("source receipt count, status or digest format is invalid")
    return {"verified_source_receipts": len(receipts), "synthetic_checks": len(checks),
            "cases": checks, "real_asset_files_read": 0, "registry_changes": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
