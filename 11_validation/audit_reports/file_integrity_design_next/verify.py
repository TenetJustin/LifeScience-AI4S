"""Check a local authorized file against a release-scoped byte and digest assertion."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory


def inspect_bytes(file, manifest):
    identity = {key: manifest.get(key) for key in ("asset_id", "release_id", "file_id")}
    expected_hash = manifest.get("expected_sha256")
    expected_bytes = manifest.get("expected_bytes")
    if not all(isinstance(value, str) and value.strip() for value in identity.values()):
        return {**identity, "status": "pending_release_file_identity"}
    if expected_hash is None or expected_bytes is None:
        return {**identity, "status": "pending_expected_digest_or_length"}
    if (not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash)
            or type(expected_bytes) is not int or expected_bytes < 0):
        return {**identity, "status": "invalid_expected_digest_or_length"}

    digest = sha256()
    size = 0
    try:
        with file.open("rb") as stream:
            while block := stream.read(1024 * 1024):
                size += len(block)
                digest.update(block)
    except FileNotFoundError:
        return {**identity, "status": "local_file_missing"}
    except OSError:
        return {**identity, "status": "local_file_unreadable"}

    observed = digest.hexdigest()
    # Match against the same physical byte stream used to count bytes.
    status = ("verified_byte_match" if size == expected_bytes and observed == expected_hash.lower()
              else "byte_or_digest_mismatch")
    return {**identity, "status": status, "observed_bytes": size, "observed_sha256": observed}


def verify_cases():
    manifest = {
        "asset_id": "fixture-asset", "release_id": "fixture-release-v1", "file_id": "fixture-file",
        "expected_bytes": 3,
        "expected_sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
    }
    results = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        file = root / "artifact"
        file.write_bytes(b"abc")
        changed = root / "modified"
        changed.write_bytes(b"xyz")
        scenarios = [
            ("pinned_bytes_and_sha256", file, manifest, "verified_byte_match"),
            ("same_size_different_bytes", changed, manifest, "byte_or_digest_mismatch"),
            ("declared_size_off_by_one", file, {**manifest, "expected_bytes": 4}, "byte_or_digest_mismatch"),
            ("manifest_without_sha256", file, {**manifest, "expected_sha256": None}, "pending_expected_digest_or_length"),
            ("manifest_without_fixed_release", file, {**manifest, "release_id": None}, "pending_release_file_identity"),
            ("invalid_digest_format", file, {**manifest, "expected_sha256": "fixture-md5"}, "invalid_expected_digest_or_length"),
            ("unreadable_object", root, manifest, "local_file_unreadable"),
            ("missing_local_object", root / "missing", manifest, "local_file_missing"),
        ]
        for name, path, spec, status in scenarios:
            observed = inspect_bytes(path, spec)["status"]
            if observed != status:
                raise ValueError(f"{name}: expected {status}, observed {observed}")
            results[name] = observed

    return {"cases": results, "synthetic_checks": len(results), "real_asset_files_read": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="Local file that is already authorized for reading")
    parser.add_argument("--manifest", type=Path, help="Previously verified reference metadata in JSON")
    args = parser.parse_args()
    if bool(args.file) != bool(args.manifest):
        parser.error("--file and --manifest are required together")
    if not args.file:
        print(json.dumps(verify_cases(), ensure_ascii=False, indent=2))
    else:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            parser.error("manifest must contain one JSON object")
        result = inspect_bytes(args.file, manifest)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(result["status"] != "verified_byte_match")
