import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = '528cf064b0522b27aa2b0218fec2d728a93b795c'
EVIDENCE = '07_evidence/evidence_registry.json'
STORAGE = '07_evidence/storage_manifest.json'
SUPPLEMENTAL = '07_evidence/README.md'
TASKS = 'TASK_TRACKER.json'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def files_at_baseline():
    files = {}
    for item in git('ls-tree', '-r', '-z', BASELINE).split(b'\0')[:-1]:
        attributes, name = item.decode('utf-8').split('\t', 1)
        mode, kind, oid = attributes.split()
        if kind == 'blob' and mode in {'100644', '100755'}:
            files[name] = oid
    return files


def select_unique(rows):
    positions = {}
    for offset, row in enumerate(rows):
        if row['id'] in positions:
            raise ValueError(f'Duplicate record {row["id"]}')
        positions[row['id']] = (offset, row)
    return positions


def original_evidence(registry, placement, files):
    entries = []
    originals = select_unique(registry['evidence'])
    external = select_unique(placement['external_evidence'])
    assert external.keys() <= originals.keys(), 'External record lacks original evidence ID'
    for eid, (offset, original) in sorted(originals.items()):
        path = original['path']
        assert original['run_log'] in files, (eid, original['run_log'])
        record = {key: original[key] for key in (
            'id', 'system', 'role', 'version', 'retrieved_at', 'source_sha256', 'run_log',
        )}
        record['original_record'] = f'{EVIDENCE}#/evidence/{offset}'
        if eid in external:
            position, storage = external[eid]
            assert path not in files and storage['placement'] == 'external', eid
            assert all(storage[key] == original[key] for key in (
                'path', 'version', 'source_sha256', 'source_bytes', 'stored_sha256', 'stored_bytes',
            )), eid
            record['availability'] = 'external_pointer'
            record['storage_record'] = f'{STORAGE}#/external_evidence/{position}'
        else:
            assert path in files, (eid, path)
            raw = git('cat-file', 'blob', files[path])
            assert (len(raw), sha256(raw).hexdigest()) == (
                original['stored_bytes'], original['stored_sha256'],
            ), eid
            record['availability'] = 'git_original'
            record['git_path'] = path
            record['git_blob'] = files[path]
        entries.append(record)
    return entries


def bind_activity(tracker, evidence, files):
    logs = defaultdict(lambda: {'evidence_ids': [], 'task_ids': [], 'autonomous_uses': []})
    for path in sorted(files):
        if path.startswith('12_logs/') and not path.endswith('/.gitkeep'):
            logs[path]
    for row in evidence:
        logs[row['run_log']]['evidence_ids'].append(row['id'])

    task_citations = {}
    registered = {row['id'] for row in evidence}
    for task in tracker['tasks']:
        task_id = task['id']
        cited = task['evidence_ids']
        assert set(cited) <= registered, task_id
        if cited:
            task_citations[task_id] = cited
        path = task['execution_log']
        if path is not None:
            assert path in files, (task_id, path)
            logs[path]['task_ids'].append(task_id)

    for round_id, round_data in tracker['autonomous_execution'].items():
        if not round_id.endswith('_goal_continuation'):
            continue
        for key, value in round_data.items():
            if isinstance(value, str) and '/' in value and PurePosixPath(value).suffix:
                assert value in files, (round_id, key, value)
                logs[value]['autonomous_uses'].append(f'{round_id}/{key}')

    return task_citations, [
        {'path': path, 'git_blob': files[path], **references}
        for path, references in sorted(logs.items())
    ]


def supplemental_paths(contents, files):
    directories = {str(parent) for name in files for parent in PurePosixPath(name).parents}
    result = []
    section = None
    for line in contents.decode('utf-8').splitlines():
        if line.startswith('## '):
            section = line.removeprefix('## ')
        for label, target in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', line):
            if target.startswith(('https://', 'http://')):
                continue
            path = posixpath.normpath(posixpath.join('07_evidence', target.partition('#')[0]))
            assert path in files or path in directories, path
            result.append({'label': label, 'section': section, 'git_path': path,
                           'kind': 'file' if path in files else 'directory'})
    return result


def build():
    files = files_at_baseline()
    inputs = {path: git('cat-file', 'blob', files[path]) for path in (EVIDENCE, STORAGE, TASKS, SUPPLEMENTAL)}
    registry, placement, tracker = (json.loads(inputs[path]) for path in (EVIDENCE, STORAGE, TASKS))
    evidence = original_evidence(registry, placement, files)
    task_citations, logs = bind_activity(tracker, evidence, files)
    supplemental = supplemental_paths(inputs[SUPPLEMENTAL], files)
    index = {
        'baseline': BASELINE,
        'input_sha256': {path: sha256(data).hexdigest() for path, data in inputs.items()},
        'registered_evidence': evidence,
        'task_evidence_ids': task_citations,
        'log_and_receipt_files': logs,
        'supplemental_source_index': SUPPLEMENTAL,
        'supplemental_source_paths': supplemental,
    }
    summary = {
        'baseline': BASELINE,
        'evidence_by_availability': dict(Counter(row['availability'] for row in evidence)),
        'evidence_systems': len({row['system'] for row in evidence}),
        'primary_acquisition_logs': len({row['run_log'] for row in evidence}),
        'task_evidence_citations': sum(map(len, task_citations.values())),
        'unique_log_and_receipt_files': len(logs),
        'task_log_references': sum(len(row['task_ids']) for row in logs),
        'autonomous_log_references': sum(len(row['autonomous_uses']) for row in logs),
        'supplemental_source_links': len(supplemental),
        'external_originals_accessed': 0,
        'scope': 'fixed public Git evidence, mapped external pointers, task and execution references',
    }
    return index, summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--summary', action='store_true')
    args = parser.parse_args()
    index, summary = build()
    print(json.dumps(summary if args.summary else index, ensure_ascii=False, indent=2))
