"""Bind independent node scope challenges to fixed public source receipts and candidate topology."""
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '3a14f5548af42c9dff40655c688a22359dc72e5e'
TREE = '02_taxonomy/m1/candidate_nodes.json'
CROSSWALK = '02_taxonomy/m1/crosswalk.json'
REVIEW = '02_taxonomy/science_review/'
TOPOLOGY = '11_validation/audit_reports/taxonomy_topology_audit_next/'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def read(path):
    return json.loads(raw(path))


def pointer(document, path):
    for part in path.strip('/').split('/'):
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def confirm_nodes(challenge, nodes, mappings):
    pair = tuple(challenge[track]['node'] for track in 'AE')
    position, mapping = mappings[pair]
    assert position + 1 == challenge['mapping_number']
    assert mapping['m1_disposition'] == 'phase03_conditional_carried'
    checked = []
    for track in 'AE':
        keys = challenge[track]
        i, child = nodes[keys['node']]
        j, parent = nodes[keys['parent']]
        k, neighbor = nodes[keys['neighbor']]
        assert child['scheme'] == parent['scheme'] == neighbor['scheme'] == track
        assert child['parent_id'] == neighbor['parent_id'] == parent['node_id']
        assert neighbor['node_id'] in child['peer_ids'] and child['node_id'] in neighbor['peer_ids']
        assert set((child['node_id'], neighbor['node_id'])) <= set(parent['child_ids'])
        assert all(node[field].strip() for node in (child, parent, neighbor)
                   for field in ('candidate_definition', 'candidate_inclusion', 'candidate_exclusion'))
        checked.append({'track': track, 'ids': keys,
                        'node_definition_pointers': {kind: f'/nodes/{order}/candidate_definition'
                                                     for kind, order in (('child', i), ('parent', j), ('neighbor', k))},
                        'child_inclusion_pointer': f'/nodes/{i}/candidate_inclusion',
                        'child_exclusion_pointer': f'/nodes/{i}/candidate_exclusion'})
    for contrast in challenge.get('cross_branch_contrast', []):
        contrast_node = nodes[contrast][1]
        source_parent = challenge[contrast_node['scheme']]['parent']
        assert contrast_node['parent_id'] != source_parent
    return {'mapping_pointer': f'/mappings/{position}', 'candidate_relation': mapping['a_to_e'],
            'candidate_mapping_state': mapping['m1_disposition'], 'verified_graph_context': checked}


def check_archived_cases(challenge):
    directory = f"{REVIEW}g2_batch{challenge['batch']}/"
    audit = read(directory + 'review.json')
    assert audit['asset_payloads_fetched'] == 0 and audit['formal_acceptance'] is False and audit['automatic_conversion'] is False
    assert audit.get('mapping', audit.get('mapping_row')) == challenge['mapping_number']
    examples = {entry['id']: (i, entry) for i, entry in enumerate(audit['metadata_cases'])}
    lookup = {entry['id']: (i, entry) for i, entry in enumerate(read(directory + 'source_receipts.json')['sources'])}
    subjects = [challenge[track]['node'] for track in 'AE']
    neighbors = [challenge[track]['neighbor'] for track in 'AE']
    results = []
    for example in challenge['cases']:
        index, official_case = examples[example['id']]
        assert official_case[example['role_field']] == example['role'], example['id']
        checked_fields = {field: pointer(official_case, field) for field in example['checks']}
        assert checked_fields == example['checks'], example['id']
        archived_paths = official_case.get('paths', official_case.get('candidate_paths'))
        if example['use'] in ('bounded_support', 'component_scoped_support_and_pending_competition', 'candidate_scope_tension'):
            assert archived_paths == subjects, example['id']
        elif example['use'] == 'neighboring_scientific_purpose':
            assert archived_paths == neighbors, example['id']
        else:
            assert archived_paths == [], example['id']
        sources = []
        for key in official_case['source_ids']:
            p, receipt = lookup[key]
            digest = receipt.get('sha256') or receipt.get('metadata_sha256')
            assert receipt['http_status'] == 200 and re.fullmatch('[a-f0-9]{64}', digest), key
            sources.append({'source_id': key, 'receipt_pointer': f'/sources/{p}',
                            'url': receipt.get('requested_url', receipt.get('url')), 'response_sha256': digest})
        assert sources and all(item['url'] for item in sources)
        source_identity = {field: official_case[field] for field in ('doi', 'stable_doi', 'version', 'edition', 'release_label', 'date', 'issued')
                           if field in official_case}
        results.append({'sample_id': example['id'], 'degree': example['use'], 'source_role': example['role'],
                        'source_release_identity': source_identity, 'checked_fields': checked_fields, 'prior_case_pointer': f'/metadata_cases/{index}',
                        'prior_candidate_paths': archived_paths, 'sources': sources})
    blocked_examples = []
    if challenge['batch'] == 35:
        for key in ('NCHS_DELAYED_CARE_DOI_OWNER', 'NCHS_UNMET_CARE_DOI_OWNER'):
            index, blocked = lookup[key]
            assert blocked['http_status'] == 404
            blocked_examples.append({'source_id': key, 'pointer': f'/sources/{index}', 'status': 404,
                                     'url': blocked.get('requested_url', blocked.get('url'))})
    return {'review_path': directory + 'review.json', 'source_receipts_path': directory + 'source_receipts.json',
            'source_cases': results, 'blocked_owner_urls': blocked_examples}


def scientific_fixture(outputs):
    """Classify four fully specified edge cases without applying global or formal node rules."""
    if {'registered_prevalence', 'service_performance'} <= outputs:
        return 'retain_cross_purpose_component_candidates'
    if 'net_exchange_only' in outputs and 'independent_biotic_process' not in outputs:
        return 'hold_ecological_process_evidence'
    if 'group_behavior_event' in outputs and 'identifiable_individual_repeats' not in outputs:
        return 'hold_individual_trajectory_inference'
    if 'population_mortality' in outputs and 'documented_care_exposure' not in outputs:
        return 'hold_care_effect_inference'
    raise ValueError('case outside tested comparison scope')


def replay(challenges):
    directories = [TOPOLOGY, *(f"{REVIEW}g2_batch{case['batch']}/" for case in challenges)]
    assert not git('diff', '--name-only', BASE, '--', TREE, CROSSWALK, '02_taxonomy/phase_03/baseline', *directories)
    checks = []
    for directory in directories:
        script = directory + 'verify.py'
        historical = directory + 'verification.json'
        out = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
        assert out == raw(historical), historical
        checks.append({'script': script, 'receipt': historical, 'matched': True, 'stdout_sha256': sha256(out).hexdigest()})
    topology = read(TOPOLOGY + 'verification.json')['snapshots']['m1_candidate']
    return {'prior_replays': checks, 'candidate_tree_topology': topology}


def main():
    inputs = json.loads((HERE / 'challenges.json').read_text())
    assert inputs['fixed_commit'] == BASE
    targets = inputs['challenges']
    nodes = {row['node_id']: (i, row) for i, row in enumerate(read(TREE)['nodes'])}
    original = read(CROSSWALK)['mappings']
    mappings = {(row['a_node_id'], row['e_node_id']): (i, row) for i, row in enumerate(original)}
    results = []
    graph = replay(targets)
    for item in targets:
        results.append({'mapping_number': item['mapping_number'], **confirm_nodes(item, nodes, mappings),
                        **check_archived_cases(item), 'open_challenge': item['open_challenge']})
    use_counts = Counter(case['degree'] for group in results for case in group['source_cases'])
    fixtures = []
    for item in inputs['synthetic_cross_checks']:
        state = scientific_fixture(set(item['declared_outputs']))
        assert state == item['expected']
        fixtures.append({'id': item['id'], 'result': state})
    assert len({case['mapping_number'] for case in results}) == 4
    gates = read('TASK_TRACKER.json')['gates']
    assert gates['G2'] == gates['G4'] == 'open'
    print(json.dumps({'task': '14.03', 'fixed_commit': BASE, 'recommendation': 'partial',
                      'candidate_graph_inputs': {path: sha256(raw(path)).hexdigest() for path in (TREE, CROSSWALK)},
                      'gates': {key: gates[key] for key in ('G2', 'G4')}, **graph,
                      'sample_groups': results, 'source_case_counts': dict(sorted(use_counts.items())),
                      'synthetic_cross_checks': fixtures, 'formal_scientific_approvals': 0,
                      'formal_panel_metrics': None}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
