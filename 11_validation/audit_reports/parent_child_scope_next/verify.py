"""Independently reconstruct taxonomy inheritance and replay six scoped inclusion edges."""
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = 'f9e5a9112345180d4f1115c71a9680a7bbe7130b'
TREE = '02_taxonomy/m1/candidate_nodes.json'
HISTORY = '02_taxonomy/m1/node_history.json'
P03 = '02_taxonomy/phase_03/baseline/'
REVIEW = '02_taxonomy/science_review/'
TOPOLOGY = '11_validation/audit_reports/taxonomy_topology_audit_next/'
SAMPLES = json.loads((HERE / 'cases.json').read_text())
ID_RE = re.compile(r'[AE](?:-ROOT|[0-9]{2}(?:\.[0-9]{2})*)')


class StructureError(ValueError):
    pass


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def parse(path):
    return json.loads(raw(path))


def require(predicate, reason):
    if not predicate:
        raise StructureError(reason)


def by_id(rows, selected_tracks):
    result = {}
    for node in rows:
        code, track = node['node_id'], node['scheme']
        require(code not in result, 'duplicate_node_id')
        require(track in selected_tracks and ID_RE.fullmatch(code) and code.startswith(track), 'invalid_research_id')
        result[code] = node
    roots = {code for code, node in result.items() if not node['parent_id']}
    require(roots == {track + '-ROOT' for track in selected_tracks}, 'missing_or_unexpected_root')
    return result


def trace_to_root(key, nodes):
    """Follow each child's direct link, then check the ID prefix against that independent path."""
    ancestry = []
    seen = set()
    track = nodes[key]['scheme']
    current = key
    while current:
        require(current in nodes, 'missing_parent')
        require(current not in seen, 'cycle')
        require(nodes[current]['scheme'] == track, 'cross_track_parent')
        seen.add(current)
        ancestry.append(current)
        current = nodes[current]['parent_id']
    path = list(reversed(ancestry))
    require(path[0] == f'{track}-ROOT', 'wrong_root')
    if len(path) == 2:
        require('.' not in key, 'invalid_inherited_id_prefix')
    if len(path) > 2:
        require(key.rpartition('.')[0] == path[-2], 'invalid_inherited_id_prefix')
    return path


def snapshot(rows, tracks, historical=False):
    nodes = by_id(rows, tracks)
    edges = []
    children = {key: set() for key in nodes}
    for key in sorted(nodes):
        row = nodes[key]
        path = trace_to_root(key, nodes)
        # Check path caches structurally. The index emits IDs only.
        human = ' > '.join(nodes[code]['name_zh'] for code in path)
        if historical:
            require(row['path_ids'] == ' > '.join(path), 'historical_id_path_cache_mismatch')
            require(row['path_zh'] == human and row['level'] == len(path) - 1, 'historical_path_cache_mismatch')
        else:
            require(row['path'] == human, 'candidate_path_cache_mismatch')
        if len(path) > 1:
            parent = path[-2]
            children[parent].add(key)
            edges.append({'track': row['scheme'], 'parent_id': parent, 'child_id': key,
                          'ancestor_path': path, 'depth': len(path) - 1})
    for key, row in nodes.items():
        if historical:
            require(row['child_count'] == len(children[key]) and row['is_leaf'] == (not children[key]), 'historical_child_cache_mismatch')
        else:
            require(set(row['child_ids']) == children[key] and len(row['child_ids']) == len(children[key]), 'candidate_child_cache_mismatch')
    return nodes, edges, {
        track: {'nodes_including_root': sum(row['scheme'] == track for row in rows),
                'direct_edges': sum(edge['track'] == track for edge in edges),
                'ancestor_pairs_including_direct': sum(edge['depth'] for edge in edges if edge['track'] == track),
                'maximum_depth': max(edge['depth'] for edge in edges if edge['track'] == track)}
        for track in tracks
    }


def compute_structure():
    old_path = [P03 + 'taxonomy_a.json', P03 + 'taxonomy_e.json']
    historical = [row for path in old_path for row in parse(path)['nodes']]
    tree = parse(TREE)
    require(tree['version'] == 'm1-draft.1' and tree['g2'] == 'open', 'candidate_edition_changed')
    previous, _, prior_stats = snapshot(historical, 'AE', historical=True)
    current, all_edges, candidate_stats = snapshot(tree['nodes'], 'AE')
    history = parse(HISTORY)
    require(history['formal_migration'] is False and history['to_version'] == tree['version'], 'unexpected_formal_migration')
    prior_ids = set()
    candidate_ids = set()
    for retired in history['historical_paths']:
        old_id = retired['old_node_id']
        require(old_id not in prior_ids and previous[old_id]['path_zh'] == retired['old_path'], 'invalid_old_path')
        prior_ids.add(old_id)
        require(retired['targets'], 'empty_migration_candidate')
        for target in retired['targets']:
            key = target['node_id']
            require(current[key]['path'] == target['path'] and key[0] == old_id[0], 'invalid_migration_candidate_path')
            candidate_ids.add(key)
    require(prior_ids == previous.keys() and candidate_ids | set(history['added']) == current.keys(), 'candidate_migration_inventory_gap')
    index = {'fixed_commit': BASE, 'candidate_version': tree['version'],
             'input_sha256': {path: sha256(raw(path)).hexdigest() for path in (*old_path, TREE, HISTORY)},
             'structural_scope': 'candidate research IDs only, parent edges, root-to-node path cache and provenance of old paths',
             'historical_AE': prior_stats, 'candidate_AE': candidate_stats,
             'history': {'old_paths': len(prior_ids), 'new_candidate_nodes': len(history['added']), 'formal_migration': False},
             'candidate_direct_edges': all_edges}
    return current, index


def evaluate_case(case):
    scope = SAMPLES['scope_pairs'][case['scope']]
    facts = set(case['facts'])
    if case.get('unresolved'):
        return 'pending_scope_or_release_boundary'
    child_supported = set(scope['child_required']) <= facts
    parent_supported = bool(set(scope['parent_support_any']) & facts)
    if child_supported:
        return 'within_child_and_parent' if parent_supported else 'child_clause_without_independent_parent_evidence'
    if parent_supported:
        return 'parent_only'
    return 'outside_sampled_scopes'


def check_sample_edges(nodes):
    results = []
    for name, scope in SAMPLES['scope_pairs'].items():
        for track in 'AE':
            parent, child = scope[track]
            assert nodes[child]['parent_id'] == parent
            assert all(nodes[key][field].strip() for key in (parent, child)
                       for field in ('candidate_definition', 'candidate_inclusion', 'candidate_exclusion'))
            ids = [parent, child]
            positions = [next(i for i, row in enumerate(parse(TREE)['nodes']) if row['node_id'] == key) for key in ids]
            results.append({'scope': name, 'scheme': track, 'parent': parent, 'child': child,
                            'definition_pointers': [f'/nodes/{i}/candidate_definition' for i in positions],
                            'inclusion_pointers': [f'/nodes/{i}/candidate_inclusion' for i in positions],
                            'exclusion_pointers': [f'/nodes/{i}/candidate_exclusion' for i in positions],
                            'sampled_definitions_have_identical_exclusion_text': nodes[parent]['candidate_exclusion'] == nodes[child]['candidate_exclusion']})
    return results


def review_publications(nodes):
    results = []
    for case in SAMPLES['published_cases']:
        scope = SAMPLES['scope_pairs'][case['scope']]
        directory = f"{REVIEW}g2_batch{case['batch']}/"
        path = directory + 'review.json'
        archived = parse(path)
        assert archived['formal_acceptance'] is False and archived['asset_payloads_fetched'] == 0
        collection = next(key for key in ('metadata_cases', 'cases') if key in archived)
        candidates = archived[collection]
        item = next(item for item in candidates if item['id'] == case['id'])
        paths = set(item.get('paths', item.get('candidate_paths')))
        state = evaluate_case(case)
        assert state == case['expected']
        for track in 'AE':
            parent, child = scope[track]
            if state == 'within_child_and_parent':
                assert child in paths, case['id']
            else:
                assert child not in paths, case['id']
            if state == 'parent_only':
                assert any(nodes[key]['parent_id'] == parent for key in paths if nodes[key]['scheme'] == track), case['id']
            elif state == 'outside_sampled_scopes':
                assert not any(parent in trace_to_root(key, nodes) for key in paths if nodes[key]['scheme'] == track), case['id']
        receipt_path = directory + 'source_receipts.json'
        source_rows = {row['id']: row for row in parse(receipt_path)['sources']}
        receipts = []
        for source in item.get('source_ids', item.get('sources')):
            saved = source_rows[source]
            assert saved['http_status'] == 200 and saved['bytes'] > 0 and re.fullmatch('[a-f0-9]{64}', saved['sha256'])
            receipts.append({'source_id': source, 'official_url': saved['requested_url'], 'sha256_of_prior_response': saved['sha256']})
        assert receipts
        results.append({'case_id': case['id'], 'scope': case['scope'], 'sampled_verdict': state,
                        'published_candidate_ids': sorted(paths), 'review_path': path,
                        'asset_case_pointer': f'/{collection}/{candidates.index(item)}', 'receipt_file': receipt_path,
                        'sources': receipts, 'limit': case['limit']})
    return results


def reject_structural_counterexamples():
    def tree(node_id, parent_id, scheme):
        return {'node_id': node_id, 'parent_id': parent_id, 'scheme': scheme}

    a = tree('A-ROOT', None, 'A')
    p = tree('A90', 'A-ROOT', 'A')
    q = tree('A91', 'A-ROOT', 'A')
    e = tree('E-ROOT', None, 'E')
    e2 = tree('E99', 'E-ROOT', 'E')
    fixtures = [
        ('missing_parent', [a, tree('A90.01', 'A90', 'A')], 'A90.01'),
        ('cross_track_parent', [a, e, e2, tree('A90', 'E99', 'A')], 'A90'),
        ('invalid_inherited_id_prefix', [a, p, q, tree('A90.01', 'A91', 'A')], 'A90.01'),
        ('cycle', [a, tree('A90', 'A90.01', 'A'), tree('A90.01', 'A90', 'A')], 'A90.01'),
    ]
    results = []
    for expected, rows, key in fixtures:
        nodes = by_id(rows, {row['scheme'] for row in rows})
        try:
            trace_to_root(key, nodes)
        except StructureError as exc:
            assert str(exc) == expected, exc
            results.append(expected)
        else:
            raise AssertionError(f'accepted structural counterexample: {expected}')
    return results


def prior_replays():
    folders = [TOPOLOGY, *(f'{REVIEW}g2_batch{batch}/' for batch in sorted({row['batch'] for row in SAMPLES['published_cases']}))]
    assert not git('diff', '--name-only', BASE, '--', TREE, HISTORY, P03, *folders)
    results = []
    for directory in folders:
        script = directory + 'verify.py'
        expected = directory + 'verification.json'
        output = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
        assert output == raw(expected), expected
        results.append({'script': script, 'reference': expected, 'matched': True, 'stdout_sha256': sha256(output).hexdigest()})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--structure', action='store_true', help='emit candidate edges and validated ID paths')
    args = parser.parse_args()
    nodes, structure = compute_structure()
    if args.structure:
        result = structure
    else:
        assert structure == json.loads((HERE / 'structure.json').read_text())
        synthetic = [{'case_id': item['id'], 'sampled_verdict': evaluate_case(item)} for item in SAMPLES['synthetic_cases']]
        assert all(result['sampled_verdict'] == item['expected'] for result, item in zip(synthetic, SAMPLES['synthetic_cases'], strict=True))
        published = review_publications(nodes)
        result = {'task': '14.04', 'fixed_commit': BASE, 'recommendation': 'partial', 'g2': 'open',
                  'candidate_direct_edges': len(structure['candidate_direct_edges']),
                  'candidate_AE': structure['candidate_AE'], 'historical_AE': structure['historical_AE'],
                  'structural_negative_cases': reject_structural_counterexamples(), 'sampled_edges': check_sample_edges(nodes),
                  'published_verdict_counts': dict(sorted(Counter(row['sampled_verdict'] for row in published).items())),
                  'published_case_reviews': published, 'synthetic_scope_cases': synthetic,
                  'actual_replays': prior_replays(), 'unsampled_scientific_verdicts': 0}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
