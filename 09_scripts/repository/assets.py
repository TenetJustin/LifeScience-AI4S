"""Prepare a public repository payload or restore digest-checked local evidence."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path("07_evidence/storage_manifest.json")
REGISTRY = Path("07_evidence/evidence_registry.json")
NORMALIZED = Path("01_research/classification_standards/normalized")
EXTERNAL_PREFIXES = (
    "07_evidence/official_documents/", "07_evidence/api_responses/",
    "07_evidence/derived_documents/", "07_evidence/phase_02/snapshots/",
    "07_evidence/phase_03/snapshots/", "07_evidence/project_inputs/",
    "12_logs/gpt_research/",
)
EXTERNAL_FILES = {"07_evidence/phase_03/codex-sync.numbers", "11_validation/audit_reports/cloud-status.json"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def data(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def checked(root, rel):
    path = (root / rel).resolve()
    if Path(rel).is_absolute() or not path.is_relative_to(root):
        raise ValueError(f"Invalid path: {rel}")
    return path


def copy_verified(source, target, size, sha256, *, encoded=False):
    target.parent.mkdir(exist_ok=True, parents=True)
    temporary = target.with_suffix(target.suffix + ".materializing")
    try:
        opener = gzip.open if encoded else Path.open
        with opener(source, "rb") as original, temporary.open("wb") as stream:
            shutil.copyfileobj(original, stream)
        if temporary.stat().st_size != size or digest(temporary) != sha256:
            raise ValueError(f"External asset differs from registry: {source}")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def manifest():
    external = []
    for row in data(ROOT / REGISTRY)["evidence"]:
        rel = row["path"]
        if rel not in EXTERNAL_FILES and not rel.startswith(EXTERNAL_PREFIXES):
            continue
        original = checked(ROOT, rel)
        if original.stat().st_size != row["stored_bytes"] or digest(original) != row["stored_sha256"]:
            raise ValueError(f"Captured original changed: {row['id']}")
        personal = (rel.startswith(("07_evidence/project_inputs/", "12_logs/gpt_research/"))
                    or rel in EXTERNAL_FILES)
        external.append({
            **{k: row.get(k) for k in ("id", "path", "version", "version_basis", "publisher", "role",
                                       "source_url", "effective_url", "locator", "retrieved_at", "source_sha256",
                                       "source_bytes", "stored_sha256", "stored_bytes", "storage_encoding")},
            "placement": "external",
            "publication_review": (
                "Original conversation, user input, workbook or environment record retained in controlled workspace."
                if personal else "Third-party captured source or reproduction. Publication rights are assessed per source."
            ),
            "retained_copy": {
                "kind": "codex_cloud_workspace",
                "path_at_migration": str(original),
                "access": "workspace access only",
            },
        })
    normalized = []
    for filename in ("nodes.jsonl", "edges.jsonl"):
        rel = NORMALIZED / filename
        path = ROOT / rel
        normalized.append({"path": rel.as_posix(), "git_path": f"{rel.as_posix()}.gz",
                           "sha256": digest(path), "size_bytes": path.stat().st_size})
    return {"schema_version": 1, "external_evidence": external, "normalized_tables": normalized}


def export(destination):
    if destination.exists() and any(path.name != ".git" for path in destination.iterdir()):
        raise ValueError("Export into a fresh checkout or empty directory.")
    plan = manifest()
    save(ROOT / MANIFEST, plan)
    external = {item["path"] for item in plan["external_evidence"]}
    normalized = {item["path"] for item in plan["normalized_tables"]}
    candidates = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    ).decode().split("\0")
    for rel in sorted(set(candidates) | {MANIFEST.as_posix()}):
        if not rel or rel in external or rel in normalized:
            continue
        if rel.startswith(EXTERNAL_PREFIXES) and Path(rel).name != ".gitkeep":
            raise ValueError(f"Unexpected unregistered source in export: {rel}")
        source = checked(ROOT, rel)
        if not source.is_file() or (ROOT / rel).is_symlink():
            raise ValueError(f"Unexpected export input: {rel}")
        target = checked(destination, rel)
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copy2(source, target)
    for item in plan["normalized_tables"]:
        path = destination / item["git_path"]
        with (ROOT / item["path"]).open("rb") as stream, path.open("wb") as stored:
            with gzip.GzipFile(filename="", fileobj=stored, mode="wb", mtime=0) as compressed:
                shutil.copyfileobj(stream, compressed)
    print(f"Prepared repository. {len(external)} evidence payloads retained outside Git.")


def materialize(evidence_root):
    plan = data(ROOT / MANIFEST)
    for item in plan["normalized_tables"]:
        target = checked(ROOT, item["path"])
        if target.exists():
            if target.stat().st_size != item["size_bytes"] or digest(target) != item["sha256"]:
                raise ValueError(f"Local normalized table differs: {target}")
            continue
        copy_verified(checked(ROOT, item["git_path"]), target, item["size_bytes"], item["sha256"], encoded=True)
    if evidence_root:
        missing = []
        for item in plan["external_evidence"]:
            source = checked(evidence_root, item["path"])
            if not source.exists():
                missing.append(item["id"])
                continue
            copy_verified(source, checked(ROOT, item["path"]), item["stored_bytes"], item["stored_sha256"])
        if missing:
            raise ValueError(f"Missing evidence in mirror: {', '.join(missing)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    transfer = commands.add_parser("export")
    transfer.add_argument("destination", type=Path)
    unpack = commands.add_parser("materialize")
    unpack.add_argument("--evidence-root", type=Path,
                        help="local authorized mirror with original project-relative paths")
    args = parser.parse_args()
    if args.command == "export":
        export(args.destination.resolve())
    else:
        materialize(args.evidence_root.resolve() if args.evidence_root else None)


if __name__ == "__main__":
    main()
