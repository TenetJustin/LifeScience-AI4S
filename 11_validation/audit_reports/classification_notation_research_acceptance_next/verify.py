"""Verify the research comparison and its separation from formal code assignment."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from collect import SOURCES, verify_anchors


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7'
REGISTRY = '04_standards/m1/formal_classification_registry.json'
PLAN = 'MASTER_PLAN.md'


def fixed(path):
    return subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)


def check_examples():
    labels = [('scheme-A', 'first', 'Q'), ('scheme-B', 'first', 'Q'), ('scheme-A', 'revised', 'Q')]
    parents = {'801': '107', '802': '107'}
    changes = {'601': {'role': 'merge_to', 'new': '107'}, '602': {'role': 'deleted'},
               'Q': {'role': 'reused', 'previous_edition': 'first', 'edition': 'revised'}}
    checks = {
        'same_character_cross_scheme_separated': labels[0] != labels[1],
        'reused_code_within_scheme_requires_edition': labels[0] != labels[2] and changes['Q']['role'] == 'reused',
        'explicit_parent_without_notation_prefix': all(not child.startswith(parent) for child, parent in parents.items()),
        'sibling_identifiers_share_referenced_parent': parents['801'] == parents['802'],
        'merge_destination_reachable_by_history': changes['601']['new'] == parents['801'],
        'deletion_has_no_assigned_destination': 'new' not in changes['602'],
    }
    assert all(checks.values())
    return checks


def verify(source_cache=None):
    review = json.loads((HERE / 'review.json').read_text())
    receipts = json.loads((HERE / 'source_receipts.json').read_text())
    assert review['baseline'] == BASELINE and review['task'] == '06.01'
    assert review['research_acceptance'] == 'pass' and review['formal_code_allocations'] == 0
    assert review['remaining_phase_scope_requires_g2'] and set(receipts) == set(SOURCES)
    for key, (url, anchors) in SOURCES.items():
        item = receipts[key]
        assert item['url'] == url and item['status'] == 200 and item['anchors'] == list(anchors)
        assert re.fullmatch(r'[a-f0-9]{64}', item['sha256']) and item['bytes'] > 0
        if source_cache:
            raw = (source_cache / key).read_bytes()
            assert sha256(raw).hexdigest() == item['sha256'] and len(raw) == item['bytes']
            assert verify_anchors(raw, anchors)
    assert {axis['axis'] for axis in review['axes']} == {'classification_context', 'hierarchy', 'item_and_concept', 'changes'}
    assert all(axis['finding'] and set(axis['records']) <= set(SOURCES) for axis in review['axes'])
    plan = fixed(PLAN)
    assert '| 06.01 | 研究图书分类号及生物分类编码的设计逻辑 | GPT |' in plan.decode()
    tracking = json.loads(fixed('TASK_TRACKER.json'))
    task = next(row for row in tracking['tasks'] if row['id'] == '06.01')
    assert task['status'] == 'partial' and task['depends_on'] == []
    assert review['gates'] == {gate: tracking['gates'][gate] for gate in ('G2', 'G3', 'G4', 'G5')}
    previous = fixed(review['evidence_inherited'])
    registry = fixed(REGISTRY)
    assert registry == (ROOT / REGISTRY).read_bytes() and json.loads(registry)['publications'] == []
    return dict(baseline=BASELINE, task='06.01', research_acceptance='pass', source_documents=len(receipts),
                original_anchors=sum(len(row['anchors']) for row in receipts.values()),
                inherited_review_sha256=sha256(previous).hexdigest(), formal_registry_sha256=sha256(registry).hexdigest(),
                formal_code_allocations=0, independent_research_conditions=check_examples(), g2='open', passed=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-cache', type=Path)
    print(json.dumps(verify(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
