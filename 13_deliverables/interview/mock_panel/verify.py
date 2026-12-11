from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '8e37f8ee93440ccdec97706537a35ecc721b1c5b'


def git_source(path):
    return subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)


def verify_recorded_claims(sources):
    cases = json.loads(sources['02_taxonomy/m1/stress_review.json'])['cases']
    geo = next(row['m1'] for row in cases if row['case_id'] == 'P03-18')
    assert (geo['primary_a'], geo['primary_e']) == ('A10.04.02', 'E06.03.01.02')
    assert 'A06.03.03/E02.02.01.03' in geo['m1_reason']

    schema = json.loads(sources['01_research/phase_07a/m1/dataset.schema.json'])
    assert 'hasPart' not in schema['properties']
    assert schema['properties']['distributions']['items']['required'] == ['key', 'kind', 'url', 'scope']
    registry = json.loads(sources['04_standards/m1/formal_classification_registry.json'])
    assert registry['publications'] == []

    review = json.loads(sources['02_taxonomy/science_review/g2_batch17/review.json'])
    assert review['baseline_mapping']['row'] == 224
    assert review['baseline_mapping']['proposed_relation'] == 'overlap_candidate'
    assert not review['formal_acceptance'] and not review['automatic_conversion']

    tracker = json.loads(sources['TASK_TRACKER.json'])
    assert tracker['gates'] == {'G1': 'passed_dual_track', **{f'G{i}': 'open' for i in range(2, 6)}}
    assert len(tracker['tasks']) == 256
    assert len(json.loads(sources['07_evidence/storage_manifest.json'])['external_evidence']) == 220
    return tracker['gates']


def replay_mapping_counterexample():
    # A1 is a witness unique to A. C is supported in both tracks.
    a = {'A1', 'C'}
    e_subset = {'C'}
    e_overlapping = {'C', 'E1'}
    assert not a <= e_subset and not a <= e_overlapping
    assert a & e_subset == a & e_overlapping == {'C'}
    assert e_subset < a and not e_overlapping <= a
    return {'common_witness': True, 'a_only_witness': True,
            'e_subset_and_proper_overlap_remain_possible': True,
            'e_only_witness_distinguishes_overlap': True}


def main():
    transcript = json.loads((HERE / 'session.json').read_text())
    reviewer = json.loads((HERE / 'reviewer.json').read_text())
    assert transcript['baseline'] == reviewer['fixed_git_baseline'] == BASELINE
    assert transcript['task'] == reviewer['task'] == '16.17'
    assert reviewer['respondent_transcript'] == 'session.json'
    assert not reviewer['project_owner_participated'] and not reviewer['recruiter_participated']
    assert not transcript['participants']['project_owner_participated']
    assert not reviewer['conclusion']['classification_or_gate_state_changed']

    exchanges = transcript['exchanges']
    assert [item['id'] for item in exchanges] == ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'F1', 'F2']
    review_pairs = [(block['round'], entry) for block in reviewer['rounds'] for entry in block['reviews']]
    assert len(exchanges) == len(review_pairs)
    for exchange, (number, entry) in zip(exchanges, review_pairs):
        assert (exchange['id'], exchange['round']) == (entry['id'], number)
        assert exchange['question'] == entry['question'].replace('`', '')
        assert exchange['answer'] and exchange['evidence'] and entry['reason'] and entry['evidence']

    source_paths = {ref['path'] for item in exchanges + [entry for _, entry in review_pairs]
                    for ref in item['evidence']}
    sources = {path: git_source(path) for path in sorted(source_paths)}
    results = []
    for block in reviewer['rounds']:
        values = [entry['score'] for entry in block['reviews']]
        assert all(0 <= value <= 3 for value in values)
        assert (sum(values), 3 * len(values)) == (block['score'], block['maximum'])
        results.append({'round': block['round'], 'score': sum(values), 'maximum': 3 * len(values)})
    assert [entry['id'] for _, entry in review_pairs if entry['score'] < 3] == ['Q2', 'Q3']
    assert [(item['score'], item['maximum']) for item in results] == [(13, 15), (6, 6)]

    replays = reviewer['independent_replays']
    assert len(replays) == 2 and all(entry['exit_code'] == 0 for entry in replays)
    assert replays[0]['observed_output_summary'] == {
        'result': 'pass_with_external_evidence', 'evidence': 238, 'external_only_count': 220, 'task_ids': 256,
    }
    gates = verify_recorded_claims(sources)
    prior = json.loads(sources['TASK_TRACKER.json'])
    assert prior['execution_model']['decision_id'] == 'D-025'
    assert prior['execution_model']['task_owner_field'] == 'historical_work_allocation'
    result = {
        'baseline': BASELINE,
        'task': '16.17',
        'questions_reviewed': len(exchanges),
        'review_rounds': results,
        'retested_gaps': {'Q2': 'F1', 'Q3': 'F2'},
        'mapping_counterexample': replay_mapping_counterexample(),
        'independent_replay_exit_codes': [entry['exit_code'] for entry in replays],
        'gates_at_fixed_baseline': gates,
        'owner_participation': False,
        'independent_recommendation': reviewer['conclusion']['task_recommendation'],
        'scope_accepted': 'conducted_internal_mock_interview_under_d025',
        'formal_deliverable_or_gate_approval': False,
        'source_sha256': {path: sha256(content).hexdigest() for path, content in sources.items()},
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
