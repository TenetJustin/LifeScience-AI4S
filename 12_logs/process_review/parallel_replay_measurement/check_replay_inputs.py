"""Test that audit replay rejects changed dependencies and tolerates unrelated additions."""

from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[3]
BASE = "ba6d353547d67dd23fc73e53667c8ff580265b0b"
AUDIT = "11_validation/audit_reports"
FOLDERS = ("training_selection_preflight_next", "knowledge_linkage_preflight_next")


def git(repository, *args):
    return subprocess.check_output(["git", "-C", str(repository), *args])


@contextmanager
def temporary_change(path):
    original = path.read_bytes()
    try:
        path.write_bytes(original + b"\n")
        yield
    finally:
        path.write_bytes(original)


def replay(repo, folder, blocked):
    relative = f"{AUDIT}/{folder}"
    run = subprocess.run([sys.executable, "-B", f"{relative}/verify.py"], cwd=repo,
                         capture_output=True, check=False, timeout=45)
    target = (repo / relative / "verification.json").read_bytes()
    if blocked:
        is_guard_rejection = (
            b"inherited executable inputs differ from baseline" in run.stderr
            or b"assert not git('diff', '--name-only', BASE," in run.stderr
        )
        assert run.returncode != 0 and is_guard_rejection, run.stderr.decode()
    else:
        assert run.returncode == 0 and not run.stderr and run.stdout == target, run.stderr.decode()
    return {"expected": "blocked" if blocked else "matched_saved_receipt",
            "byte_equal_receipt": run.stdout == target,
            "blocked_by_dependency_guard": blocked}


def main():
    result = {"baseline": BASE, "cases": {}}
    with TemporaryDirectory(prefix="ai4s-audit-regression-") as area:
        repo = Path(area) / "research"
        subprocess.run(["git", "clone", "--shared", "--quiet", "--no-checkout",
                        str(ROOT), str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "--quiet", "--detach", BASE], check=True)
        result["cases"]["historical_guards_on_later_commit"] = {
            folder: replay(repo, folder, True) for folder in FOLDERS
        }
        for folder in FOLDERS:
            relative = Path(AUDIT) / folder / "verify.py"
            (repo / relative).write_bytes((ROOT / relative).read_bytes())

        new_file = Path(AUDIT) / "unrelated_audit_regression_fixture" / "fixture.json"
        (repo / new_file).parent.mkdir()
        (repo / new_file).write_text("{}\n")
        git(repo, "add", "--", str(new_file))
        result["cases"]["unrelated_added_audit"] = {
            folder: replay(repo, folder, False) for folder in FOLDERS
        }
        mutations = {
            "shared_catalogue_input": ("10_prototype/dataset_catalog/catalog.fixture.json", set(FOLDERS)),
            "training_only_input": (f"{AUDIT}/ai_ready_workflow_next/workflow.py", {FOLDERS[0]}),
            "knowledge_only_input": (f"{AUDIT}/metadata_entity_relations_next/verify_revision.py", {FOLDERS[1]}),
        }
        for name, (path, blocked) in mutations.items():
            with temporary_change(repo / path):
                result["cases"][name] = {folder: replay(repo, folder, folder in blocked) for folder in FOLDERS}

    result["updated_script_sha256"] = {
        folder: sha256((ROOT / AUDIT / folder / "verify.py").read_bytes()).hexdigest() for folder in FOLDERS
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
