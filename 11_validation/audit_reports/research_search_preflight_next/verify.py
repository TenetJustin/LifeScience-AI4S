"""Replay frozen public research-question evidence separately from local search tooling."""
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

from browser_checks import ROOT, run_browser


HERE = Path(__file__).resolve().parent
BASELINE = '9a815858aaa8d81b9b147bb6d9b4c5402e891561'
HISTORY = '02_taxonomy/science_review/historical_name_index_next/'
CATALOGUE = '10_prototype/dataset_catalog/'
EXPLORER = '10_prototype/taxonomy_explorer/'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def raw(path):
    return git('show', f'{BASELINE}:{path}')


def read(path):
    return json.loads(raw(path))


def pointer(document, label):
    for token in label.strip('/').split('/'):
        document = document[int(token)] if isinstance(document, list) else document[token]
    return document


def review_questions():
    questions = json.loads((HERE / 'questions.json').read_text())
    assert questions['fixed_commit'] == BASELINE
    nodes = {node['node_id']: node for node in read('02_taxonomy/m1/candidate_nodes.json')['nodes']}
    results = []
    for task in questions['questions']:
        review = read(task['review_path'])
        item_pointer = ''
        if row := task.get('review_row'):
            records = review[row['collection']]
            pos, review = next((i, entry) for i, entry in enumerate(records) if entry[row['key']] == row['value'])
            item_pointer = f"/{row['collection']}/{pos}"
        result = {label: pointer(review, label) for label in task['expected_pointers']}
        assert result == task['expected_pointers']
        for keys in task['distinct_object_groups']:
            assert len({pointer(review, key) for key in keys}) == len(keys)
        sources = {row['id']: row for row in read(task['source_receipts_path'])['sources']}
        pointers = []
        for key in task['source_ids']:
            receipt = sources[key]
            digest = receipt.get('metadata_sha256') or receipt.get('metadata_response_sha256') or receipt.get('sha256')
            http_status = receipt.get('http_status', receipt.get('status'))
            assert http_status == 200 and re.fullmatch('[a-f0-9]{64}', digest), key
            assert receipt.get('method', 'GET') == 'GET', key
            pointers.append({'id': key, 'official_url': receipt['url'], 'prior_response_sha256': digest})
        assert all(node in nodes for node in task['candidate_paths_for_discovery'])
        results.append({'id': task['id'], 'review_path': task['review_path'], 'review_record_pointer': item_pointer,
                        'review_sha256': sha256(raw(task['review_path'])).hexdigest(), 'field_results': result,
                        'sources': pointers, 'source_receipts': task['source_receipts_path'],
                        'source_receipts_sha256': sha256(raw(task['source_receipts_path'])).hexdigest(),
                        'asserted_taxonomy_paths_for_discovery_only': task['candidate_paths_for_discovery'],
                        'bound_to_new_real_catalogue': False, 'lookup_mode': 'offline archival reuse'})
    return results


def execute_cli(directory, script, *args):
    return subprocess.check_output([sys.executable, '-B', directory + script, *args], cwd=ROOT)


def historical_lookup():
    index_bytes = execute_cli(HISTORY, 'lookup.py', '--build')
    assert index_bytes == raw(HISTORY + 'index.json')
    expected = execute_cli(HISTORY, 'lookup.py', '--verify')
    assert expected == raw(HISTORY + 'verification.json')
    probes = []
    for label, targets in [('Taxonomy and Systematics', ['A06.01', 'E02.01.01']),
                           ('Landscape and spatial ecology', ['A06.04.04', 'E02.03.01.04'])]:
        for track in (None, 'A', 'E'):
            result = json.loads(execute_cli(HISTORY, 'lookup.py', '--term', label, *(['--track', track] if track else [])))
            matched = sorted(row['node_id'] for row in result['current_preferred_matches'])
            assert matched == [key for key in targets if track is None or key.startswith(track)]
            assert result['formal_mapping'] is False
            probes.append({'query': label, 'track': track, 'matched_preferred_ids': matched})
    index = json.loads(index_bytes)
    multipath = next(row for row in index['entries'] if 'multiple_migration_candidates' in row['lookup_reasons'])
    historical_doc = read(multipath['historical_name']['path'])
    older = pointer(historical_doc, multipath['historical_name']['pointer'])
    response = json.loads(execute_cli(HISTORY, 'lookup.py', '--term', older, '--track', multipath['track']))
    matched = next(item for item in response['historical_entries'] if item['historical_name'] == multipath['historical_name'])
    assert len(matched['candidate_migration']['target_ids']) > 1 and matched['automatic_assignment'] is False
    no_asset = json.loads(execute_cli(HISTORY, 'lookup.py', '--term', '10.5281/zenodo.15222193'))
    assert no_asset['current_preferred_matches'] == no_asset['historical_entries'] == []
    return {'build_and_previous_verification_match_bytes': True, 'recorded_historical_occurrences': len(index['entries']),
            'probes': probes, 'real_asset_identifier_gives_no_name_match': True,
            'historical_conflict_fixture': {'opaque_query_hash': multipath['normalized_sha256'],
                                            'historical_node_id': matched['historical_node_id'],
                                            'candidate_targets': matched['candidate_migration']['target_ids'],
                                            'auto_assignment': matched['automatic_assignment']}}


def paper_and_receipt_replays():
    directories = ['11_validation/audit_reports/g2_asset_identity_batch' + str(batch) + '/' for batch in (22, 26, 29)]
    results = []
    for directory in directories:
        observed = execute_cli(directory, 'verify.py')
        assert observed == raw(directory + 'verification.json')
        results.append({'path': directory + 'verify.py', 'sha256': sha256(observed).hexdigest(), 'historical_reference_reproduced': True})
    return results


def main():
    assert not git('diff', '--name-only', BASELINE, '--', HISTORY, CATALOGUE, EXPLORER, '07_evidence/m1/source_observations.json',
                   '11_validation/audit_reports/g2_asset_identity_batch22', '11_validation/audit_reports/g2_asset_identity_batch26',
                   '11_validation/audit_reports/g2_asset_identity_batch29')
    gates = read('TASK_TRACKER.json')['gates']
    assert gates['G3'] == gates['G4'] == 'open'
    fixture = read(CATALOGUE + 'catalog.fixture.json')
    assert fixture['synthetic'] is True and len(fixture['records']) == 7
    surfaces = (EXPLORER + 'index.html', HISTORY + 'index.json', HISTORY + 'lookup.py',
                *(CATALOGUE + name for name in ('index.html', 'catalog.fixture.json', 'catalog.css', 'catalog.mjs', 'catalog-core.mjs')))
    result = {'task': '14.17', 'fixed_commit': BASELINE, 'recommendation': 'partial',
              'gates_at_reference': {'G3': gates['G3'], 'G4': gates['G4']}, 'research_questions': review_questions(),
              'questions_sha256': sha256((HERE / 'questions.json').read_bytes()).hexdigest(),
              'pinned_surface_sha256': {path: sha256(raw(path)).hexdigest() for path in surfaces},
              'source_receipt_replays': paper_and_receipt_replays(), 'historical_name_lookup': historical_lookup(),
              'loopback_search_engineering': run_browser(), 'actual_user_sessions': 0,
              'real_asset_payloads_retrieved': 0, 'permission_grants': 0, 'real_rankings_computed': 0,
              'formal_metric_status': 'not_measured_no_frozen_real_catalogue_confirmatory_set_or_blinded_users'}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
