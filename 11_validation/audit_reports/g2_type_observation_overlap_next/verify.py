from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = 'f9e5a9112345180d4f1115c71a9680a7bbe7130b'
DIMENSIONS = ('same_primary_goal', 'same_observation_unit', 'same_inclusion_and_exclusion', 'same_output_role')


def eligible_for_formal_merge(dimensions, approval):
    return approval and all(value is True for value in dimensions)


def main():
    hashes = {}

    def fixed(path):
        raw = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        hashes[path] = sha256(raw).hexdigest()
        return raw.decode('utf-8')

    records = json.loads((HERE / 'overlap_review.json').read_text(encoding='utf-8'))
    assert records['baseline'] == BASELINE and records['formal_types_merged'] == 0
    original = {item['demand_id']: item for item in map(json.loads,
        fixed('01_research/phase_05/specialist/registry.jsonl').splitlines())}
    historical = json.loads(fixed('11_validation/audit_reports/g2_type_overlap_next/overlap_review.json'))
    reviewed_before = {tuple(sorted((item['left'], item['right']))) for item in historical['pairs']}
    tracker = json.loads(fixed('TASK_TRACKER.json'))
    assert tracker['gates']['G2'] == records['g2'] == 'open'
    assert tracker['phase05_specialist']['formal_admissions'] == 0

    selected_batches = sorted({pair[side]['batch'] for pair in records['pairs'] for side in ('left', 'right')})
    batches = {}
    for number in selected_batches:
        folder = f'01_research/phase_05/specialist_batch{number}'
        rows = list(csv.DictReader(StringIO(fixed(f'{folder}/adjudications.psv')), delimiter='|'))
        receipts = json.loads(fixed(f'{folder}/evidence_receipts.json'))
        batches[number] = ({row['demand_id']: row for row in rows},
                           {row['id']: row for row in receipts['anchors']},
                           {row['source_id']: row for row in receipts['sources']})

    def inspect(endpoint):
        demand = endpoint['demand_id']
        assert demand in original
        rows, anchors, sources = batches[endpoint['batch']]
        entry = rows[demand]
        assert entry['demand_id'] == demand
        assert entry['evidence_state'] in {'focused_scope_candidate', 'limited_evidence_pending'}
        assert entry['observation_unit'] and entry['type_disposition']
        chosen = endpoint['anchors']
        assert len(chosen) == len(set(chosen)) >= 2
        assert set(chosen) <= set(entry['source_anchor_ids'].split(','))
        outputs = []
        for anchor_id in chosen:
            anchor = anchors[anchor_id]
            source = sources[anchor['source_id']]
            assert source['status_code'] == 200 and source['bytes'] > 0
            assert re.fullmatch(r'[a-f0-9]{64}', source['sha256']) and anchor['locator']
            outputs.append({'anchor': anchor_id, 'locator': anchor['locator'], 'source_id': anchor['source_id']})
        return {'demand_id': demand, 'batch': endpoint['batch'], 'evidence_state': entry['evidence_state'],
                'type_disposition': entry['type_disposition'], 'checked_anchors': outputs}

    results, seen = [], set()
    for pair in records['pairs']:
        key = tuple(sorted((pair['left']['demand_id'], pair['right']['demand_id'])))
        assert key[0] != key[1] and key not in seen | reviewed_before
        seen.add(key)
        values = tuple(pair[name] for name in DIMENSIONS)
        assert all(value is False or value is None for value in values)
        assert pair['relation'] in {'related', 'partially_overlapping'} and pair['automatic_merge'] is False
        assert not eligible_for_formal_merge(values, approval=True)
        left, right = (inspect(pair[side]) for side in ('left', 'right'))
        results.append({'left': left, 'right': right, 'relation': pair['relation'],
                        'formal_merge': False, 'known_non_equivalence_or_unknowns': dict(zip(DIMENSIONS, values))})

    controls = (
        ('same_labels_or_scope_goals_only', (True, False, False, False), True, False),
        ('unknown_observation_unit', (True, None, True, True), True, False),
        ('shared_observations_with_different_roles', (True, True, True, False), True, False),
        ('engineering_only_with_no_scientific_approval', (True, True, True, True), False, False),
        ('hypothetical_all_checks_and_approval', (True, True, True, True), True, True),
    )
    for name, values, approval, expected in controls:
        assert eligible_for_formal_merge(values, approval) is expected, name

    report = {
        'baseline': BASELINE,
        'task': '05.13',
        'g2': tracker['gates']['G2'],
        'candidate_pairs_reviewed': len(results),
        'distinct_candidate_ids': len({value for pair in seen for value in pair}),
        'relations': dict(sorted(Counter(row['relation'] for row in results).items())),
        'checked_anchor_references': sum(len(row[side]['checked_anchors']) for row in results for side in ('left', 'right')),
        'limited_evidence_retained': sorted({row[side]['demand_id'] for row in results for side in ('left', 'right')
                                            if row[side]['evidence_state'] == 'limited_evidence_pending'}),
        'synthetic_controls_passed': [case[0] for case in controls],
        'formal_types_merged': 0,
        'source_inputs_sha256': hashes,
        'results': results,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
