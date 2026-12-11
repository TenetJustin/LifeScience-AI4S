"""Verify openability of selected internal working outputs at a pinned Git revision."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import ast
import csv
import gzip
import hashlib
import io
import json
import posixpath
import re
import subprocess
import sys

from browser_check import ROOT, run_browser_checks


DIRECTORY = Path(__file__).resolve().parent
INVENTORY = json.loads((DIRECTORY / 'inventory.json').read_text())
COMMIT = INVENTORY['baseline']
LINK_RE = re.compile(r'!?\[([^]\n]+)\]\(\s*(?:<([^>\n]+)>|([^\s)]+))')
FENCE_RE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def read_baseline(path):
    return git('show', f'{COMMIT}:{path}')


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def decode(payload):
    return payload.decode('utf-8-sig')


def object_entry(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON object key')
    return result


def read_json(text):
    return json.loads(text, object_pairs_hook=object_entry)


def summarize_jsonl(stream):
    count = 0
    size = 0
    sha256 = hashlib.sha256()
    for row in stream:
        assert row.strip() and isinstance(read_json(row), dict), count + 1
        count += 1
        size += len(row)
        sha256.update(row)
    assert count
    return {'rows': count, 'uncompressed_size_bytes': size, 'uncompressed_sha256': sha256.hexdigest()}


def unfenced_lines(source):
    fence = None
    for line in source.splitlines():
        marker = FENCE_RE.match(line)
        if marker:
            run = marker[1]
            if fence is None:
                fence = run
            elif run.startswith(fence):
                fence = None
        elif fence is None:
            yield line


def resolve_link(source_path, target, baseline_paths, baseline_dirs, additions):
    parsed = urlsplit(target)
    if parsed.scheme in ('http', 'https') or parsed.netloc:
        return 'external_pointer'
    if parsed.scheme:
        return 'other_pointer'
    location = unquote(parsed.path)
    if not location:
        return 'fragment_pointer' if parsed.fragment else 'empty_pointer'
    if location.startswith('/'):
        return 'root_relative_pointer'
    normalized = posixpath.normpath(posixpath.join(posixpath.dirname(source_path), location))
    if normalized in baseline_paths or normalized in baseline_dirs:
        return 'fixed_git_target'
    if normalized in additions:
        return 'working_tree_target'
    return 'missing_repository_target'


def summarize_links(source_path, links, baseline_paths, baseline_dirs, additions):
    counts = Counter()
    missing = []
    fragments = 0
    for label, destination in links:
        status = resolve_link(source_path, destination, baseline_paths, baseline_dirs, additions)
        counts[status] += 1
        fragments += bool(urlsplit(destination).fragment)
        if status == 'missing_repository_target':
            missing.append({'label': label, 'target': destination})
    return {'counts': dict(sorted(counts.items())), 'fragments_not_checked': fragments, 'missing': missing}


class AnchorLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        target = dict(attrs).get('href')
        if tag == 'a' and target is not None:
            self.links.append(('href', target))


def inspect(artifact, baseline_paths, baseline_dirs, storage_manifest):
    path, kind = artifact['path'], artifact['format']
    raw = read_baseline(path)
    result = {**artifact, 'size_bytes': len(raw), 'sha256': digest(raw)}
    if kind == 'jsonl.gz':
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            result.update(summarize_jsonl(stream))
        record = next(entry for entry in storage_manifest['normalized_tables'] if entry['git_path'] == path)
        assert result['uncompressed_size_bytes'] == record['size_bytes'], path
        assert result['uncompressed_sha256'] == record['sha256'], path
        result['uncompressed_manifest_match'] = True
        result['open_status'] = 'opened_gzip_all_lines_checked'
        return result
    if kind == 'json':
        obj = read_json(decode(raw))
        assert isinstance(obj, dict) and obj, path
        if key_path := artifact.get('count'):
            records = obj
            for key in key_path:
                records = records[key]
            assert isinstance(records, (dict, list)), path
            result['entries'] = len(records)
        if artifact['role'] == 'synthetic_catalogue_fixture':
            assert obj['synthetic'] is True, path
            result['synthetic'] = True
    elif kind == 'markdown':
        lines = list(unfenced_lines(decode(raw)))
        assert any(line.startswith('# ') for line in lines), path
        links = [(match[1], match[2] or match[3]) for line in lines for match in LINK_RE.finditer(line)]
        result['links'] = summarize_links(path, links, baseline_paths, baseline_dirs, set())
    elif kind in ('tsv', 'csv'):
        table = csv.reader(io.StringIO(decode(raw), newline=''), delimiter='\t' if kind == 'tsv' else ',', strict=True)
        headings = next(table)
        assert headings and len(set(headings)) == len(headings) and all(headings), path
        row_count = 0
        for record in table:
            assert len(record) == len(headings), (path, row_count + 1)
            row_count += 1
        assert row_count, path
        result.update(columns=len(headings), rows=row_count)
    elif kind == 'jsonl':
        result.update(summarize_jsonl(io.BytesIO(raw)))
    elif kind == 'python':
        ast.parse(decode(raw), filename=path)
        result['open_status'] = 'parsed_as_python_source'
        return result
    else:
        raise ValueError(f'unhandled format {kind}')
    result['open_status'] = 'opened_and_parsed'
    return result


def replay_working_reports(artifacts):
    results = []
    for item in artifacts:
        if item['format'] != 'python':
            continue
        path = item['path']
        directory = PurePosixPath(path).parent
        receipt_path = str(directory / 'verification.json')
        for sibling in ('README.md', 'verify.py', 'verification.json'):
            local = directory / sibling
            assert (ROOT / local).read_bytes() == read_baseline(str(local)), local
        index = directory / 'index.json'
        if (ROOT / index).is_file():
            assert (ROOT / index).read_bytes() == read_baseline(str(index)), index
        observed = subprocess.check_output([sys.executable, '-B', path], cwd=ROOT)
        assert observed == read_baseline(receipt_path), path
        results.append({'command_path': path, 'reference_receipt': receipt_path,
                        'matches_fixed_receipt': True, 'sha256': digest(observed)})
    return results


def run():
    baseline_paths = {name for name in decode(git('ls-tree', '-rz', '--name-only', COMMIT)).split('\0') if name}
    baseline_dirs = {str(parent) for path in baseline_paths for parent in PurePosixPath(path).parents}
    storage_manifest = read_json(read_baseline('07_evidence/storage_manifest.json'))
    artifacts = [inspect(item, baseline_paths, baseline_dirs, storage_manifest) for item in INVENTORY['artifacts']]
    external = storage_manifest['external_evidence']
    assert all(row['placement'] == 'external' and row.get('retained_copy') for row in external)
    tracker = read_json(read_baseline('TASK_TRACKER.json'))
    tasks = {task['id']: task['status'] for task in tracker['tasks']}
    official_expected = []
    for formal in INVENTORY['formal_outputs_expected_later']:
        paths = sorted(path for path in baseline_paths if path.startswith('13_deliverables/') and path.lower().endswith(formal['format']))
        official_expected.append({**formal, 'tracker_status': tasks[formal['task']], 'deliverable_paths_at_baseline': paths})
    local_browser = run_browser_checks(INVENTORY)
    added_entry = INVENTORY['entry_path']
    allowed_additions = {added_entry, str(PurePosixPath(added_entry).with_name('README.md'))}
    current_additions = {path for path in allowed_additions if path not in baseline_paths and (ROOT / path).is_file()}
    assert added_entry in current_additions
    entry_markup = AnchorLinks()
    entry_markup.feed(decode((ROOT / added_entry).read_bytes()))
    local_browser['entry']['anchored_links'] = summarize_links(added_entry, entry_markup.links, baseline_paths,
                                                              baseline_dirs, current_additions)
    assert local_browser['entry']['anchored_links']['counts'].get('working_tree_target') == 1
    for path, sha256 in local_browser['served_sha256'].items():
        if path == added_entry:
            continue
        assert path in baseline_paths and sha256 == digest(read_baseline(path)), path
    local_browser['prototypes_and_loaded_dependencies_match_fixed_git'] = True
    local_browser['entry']['source'] = 'separately_fingerprinted_working_tree_addition'
    synthetic_link_check = resolve_link(added_entry, 'synthetic-missing-fixture.md', baseline_paths,
                                        baseline_dirs, current_additions)
    assert synthetic_link_check == 'missing_repository_target'
    all_link_counts = Counter(local_browser['entry']['anchored_links']['counts'])
    for artifact in artifacts:
        all_link_counts.update(artifact.get('links', {}).get('counts', {}))
    return {'task': INVENTORY['task'], 'fixed_git_commit': COMMIT,
            'scope': INVENTORY['scope'], 'recommendation': INVENTORY['formal_acceptance'], 'g5': INVENTORY['g5'],
            'artifact_count': len(artifacts), 'artifact_formats': dict(sorted(Counter(a['format'] for a in artifacts).items())),
            'artifact_results': artifacts, 'link_counts_including_entry': dict(sorted(all_link_counts.items())),
            'working_report_replays': replay_working_reports(artifacts),
            'synthetic_missing_link_self_check': synthetic_link_check,
            'external_storage': {'pointer_records': len(external), 'original_files_opened': 0,
                                 'remote_urls_visited': 0, 'reuse_rights_verified_in_this_audit': False},
            'formal_deliverables': official_expected, 'browser': local_browser}


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
