"""Check structural sibling groups and replay scoped natural-ecology criteria evidence."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import json
import re
import subprocess
import sys
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '1810b2fb54ee49c1b11b1025b86486a59a20442c'
TREE = '02_taxonomy/m1/candidate_nodes.json'
REVIEW = '02_taxonomy/science_review/'
TOPOLOGY = '11_validation/audit_reports/taxonomy_topology_audit_next/'
SAMPLES = json.loads((HERE / 'cases.json').read_text())
FIELDS = ('name_zh', 'name_en', 'candidate_definition', 'definition_original', 'candidate_inclusion', 'candidate_exclusion', 'family_boundary')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def parse(path):
    return json.loads(raw(path))


def digest(path):
    return sha256(raw(path)).hexdigest()


def normalized(value):
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split()) if value else ''


def buckets(rows, field):
    groups = defaultdict(list)
    for row in rows:
        value = normalized(row.get(field))
        if value:
            groups[value].append(row['node_id'])
    return [sorted(ids) for ids in groups.values() if len(ids) > 1]


def inspect_family(track, parent, rows):
    ids = sorted(row['node_id'] for row in rows)
    basis = {normalized(row['classification_basis']) for row in rows}
    repeated = {field: clusters for field in FIELDS if (clusters := buckets(rows, field))}
    return {'scheme': track, 'parent_id': parent, 'children': ids,
            'pair_count': len(ids) * (len(ids) - 1) // 2, 'recorded_basis_variants': len(basis - {''}),
            'blank_recorded_basis': sorted(row['node_id'] for row in rows if not normalized(row['classification_basis'])),
            'existing_issue_marked_children': sorted(row['node_id'] for row in rows if row.get('sibling_basis_issues')),
            'duplicate_normalized_field_clusters': repeated}


def group_tree():
    tree = parse(TREE)
    assert tree['version'] == 'm1-draft.1' and tree['g2'] == 'open'
    rows = tree['nodes']
    nodes = {row['node_id']: row for row in rows}
    assert len(nodes) == len(rows)
    groups = defaultdict(list)
    roots = {}
    for row in rows:
        track, node_id, parent = row['scheme'], row['node_id'], row['parent_id']
        if parent is None:
            assert track not in roots and not row['peer_ids'], node_id
            roots[track] = node_id
        else:
            assert parent in nodes and nodes[parent]['scheme'] == track
            groups[(track, parent)].append(row)
    assert roots.keys() == {'A', 'E'}
    families = []
    for (track, parent), group in sorted(groups.items()):
        family = inspect_family(track, parent, group)
        ids = set(family['children'])
        assert set(nodes[parent]['child_ids']) == ids and len(nodes[parent]['child_ids']) == len(ids)
        assert all(set(row['peer_ids']) == ids - {row['node_id']} and len(row['peer_ids']) == len(ids) - 1 for row in group), parent
        families.append(family)
    assert sum(len(family['children']) for family in families) + len(roots) == len(nodes)
    return nodes, {'fixed_commit': BASE, 'tree_path': TREE, 'tree_sha256': digest(TREE), 'tree_version': tree['version'],
                   'roots': roots, 'families': families,
                   'definition_comparison': 'within immediate family; Unicode NFKC, whitespace collapse and casefold only; raw text excluded'}


def statistics(nodes, indexed):
    totals = {}
    for track in 'AE':
        groups = [family for family in indexed['families'] if family['scheme'] == track]
        comparable = [family for family in groups if family['pair_count']]
        dups = Counter(field for family in groups for field in family['duplicate_normalized_field_clusters'])
        totals[track] = {'nodes_including_root': sum(row['scheme'] == track for row in nodes.values()),
                         'immediate_parent_groups': len(groups), 'comparable_groups': len(comparable),
                         'single_child_groups': len(groups) - len(comparable), 'sibling_pairs': sum(f['pair_count'] for f in groups),
                         'mixed_recorded_basis_groups': [f['parent_id'] for f in comparable if f['recorded_basis_variants'] > 1],
                         'missing_recorded_basis_children': sum(len(f['blank_recorded_basis']) for f in groups),
                         'groups_with_prior_issue_flags': sum(bool(f['existing_issue_marked_children']) for f in groups),
                         'members_with_prior_issue_flags': sum(len(f['existing_issue_marked_children']) for f in groups),
                         'duplicate_field_group_counts': {field: dups[field] for field in FIELDS}}
    return totals


def evaluate_roles(primary_roles, nodes):
    roles = SAMPLES['scientific_roles']
    assert len(primary_roles) == len(set(primary_roles))
    active = {track: sorted(roles[role][track] for role in primary_roles) for track in 'AE'}
    same_parent = {track: [list(pair) for pair in combinations(active[track], 2)
                           if nodes[pair[0]]['parent_id'] == nodes[pair[1]]['parent_id']] for track in 'AE'}
    if not primary_roles:
        state = 'insufficient_for_sampled_primary_role'
    elif len(primary_roles) == 1:
        state = 'one_role_supported'
    elif all(same_parent.values()):
        state = 'same_family_axis_conflict'
    else:
        state = 'cross_family_competition'
    return {'verdict': state, 'candidate_nodes': active, 'same_family_competing_pairs': same_parent}


def replay_published(nodes):
    results = []
    reviewed = SAMPLES['scientific_roles']
    for role in reviewed.values():
        if (family := role.get('family')) is not None:
            assert all(nodes[role[track]]['parent_id'] == SAMPLES['families'][family][track] for track in 'AE')
    for case in SAMPLES['publication_cases']:
        directory = f"{REVIEW}g2_batch{case['batch']}/"
        path = directory + 'review.json'
        historic = parse(path)
        assert historic['asset_payloads_fetched'] == 0 and historic['formal_acceptance'] is False
        listed = historic[case['collection']]
        evidence_record = next(item for item in listed if item['id'] == case['id'])
        assert case['published_role'] == evidence_record.get('role', evidence_record.get('asset_role'))
        observed = evaluate_roles(case['primary_roles'], nodes)
        assert observed['verdict'] == case['verdict']
        expected_paths = evidence_record.get('paths', evidence_record.get('candidate_paths'))
        prior_paths = set(expected_paths) | set(evidence_record.get('competition', []))
        assert set(observed['candidate_nodes']['A'] + observed['candidate_nodes']['E']) == prior_paths, case['id']
        receipt_path = directory + 'source_receipts.json'
        receipt_rows = {entry['id']: entry for entry in parse(receipt_path)['sources']}
        sources = []
        for source_id in evidence_record.get('source_ids', evidence_record.get('sources')):
            row = receipt_rows[source_id]
            assert row['http_status'] == 200 and row['bytes'] > 0 and re.fullmatch('[a-f0-9]{64}', row['sha256']), source_id
            sources.append({'id': source_id, 'url': row['requested_url'], 'response_sha256': row['sha256']})
        assert sources
        results.append({'id': case['id'], 'source_scope': 'pinned_recorded_publication_metadata', 'prior_review_path': path,
                        'prior_review_pointer': f"/{case['collection']}/{listed.index(evidence_record)}",
                        'source_receipt_path': receipt_path, 'sources': sources, **observed})
    return results


def replay_synthetic(nodes):
    cases = []
    for case in SAMPLES['synthetic_cases']:
        result = evaluate_roles(case['primary_roles'], nodes)
        assert result['verdict'] == case['verdict'], case['id']
        active = set(result['candidate_nodes']['A'] + result['candidate_nodes']['E'])
        assert not any(SAMPLES['scientific_roles'][aux][track] in active for aux in case['auxiliary_roles'] for track in 'AE')
        cases.append({'id': case['id'], **result})
    test = [dict(node_id='demo-1', name_zh='Ａ 组', name_en='Habitat', candidate_definition='Same  question?', classification_basis='Outcome'),
            dict(node_id='demo-2', name_zh='a 组', name_en='Area', candidate_definition='same question?', classification_basis='Area')]
    sample = inspect_family('A', 'demo-parent', test)
    assert sample['duplicate_normalized_field_clusters'] == {'name_zh': [['demo-1', 'demo-2']], 'candidate_definition': [['demo-1', 'demo-2']]}
    assert sample['recorded_basis_variants'] == 2 and sample['pair_count'] == 1
    return {'scoped_role_cases': cases, 'structural_detector_fixture': sample}


def prior_replays():
    files = [TOPOLOGY, *(f'{REVIEW}g2_batch{batch}/' for batch in sorted({row['batch'] for row in SAMPLES['publication_cases']}))]
    assert not git('diff', '--name-only', BASE, '--', '02_taxonomy/m1', *files), 'Tracked dependency differs from the pinned Git baseline'
    runs = []
    for directory in files:
        script = directory + 'verify.py'
        reference = directory + 'verification.json'
        result = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
        assert result == raw(reference), reference
        runs.append({'script': script, 'reference': reference, 'matches_expected_bytes': True,
                     'stdout_sha256': sha256(result).hexdigest()})
    return runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--families', action='store_true', help='emit the index of immediate siblings')
    args = parser.parse_args()
    nodes, index = group_tree()
    if args.families:
        result = index
    else:
        assert index == json.loads((HERE / 'families.json').read_text()), 'family index differs from pinned records'
        stats = statistics(nodes, index)
        assert len(nodes) == 646 and len(index['families']) == 199
        result = {'task': '14.05', 'fixed_commit': BASE, 'tree_sha256': index['tree_sha256'], 'recommendation': 'partial',
                  'g2': 'open', 'scientific_checks_scope': SAMPLES['sample_scope'], 'scoped_families': SAMPLES['families'],
                  'structural_counts': stats, 'real_case_checks': replay_published(nodes),
                  'synthetic_case_checks': replay_synthetic(nodes), 'prior_offline_replays': prior_replays(),
                  'formal_verdicts_on_unsampled_groups': 0}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
