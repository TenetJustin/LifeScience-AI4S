from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
BASELINE = 'bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649'
QUESTION_FILE = Path(__file__).with_name('RESEARCH_QUESTIONS.md')
AUDITS = '11_validation/audit_reports'


def main():
    sources = {}

    def source(path):
        contents = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        sources[path] = sha256(contents).hexdigest()
        return contents.decode('utf-8')

    document = QUESTION_FILE.read_text(encoding='utf-8')
    sections = re.split(r'^## (Q\d{2}) ', document.split('## 执行与复跑')[0], flags=re.M)
    questions = dict(zip(sections[1::2], sections[2::2]))
    assert list(questions) == [f'Q{number:02}' for number in range(1, 9)]
    linked_count = 0
    for number, body in questions.items():
        paths = re.findall(r'\]\(([^)]+)\)', body)
        assert len(paths) == 2, number
        for relative in paths:
            link = (QUESTION_FILE.parent / relative).resolve().relative_to(ROOT).as_posix()
            source(link)
            linked_count += 1

    scores = json.loads(source('02_taxonomy/phase_02/reconciliation/score-comparison.json'))
    presets = scores['same_weight_comparison']
    for key, pair in (('gpt', (79, 83)), ('codex_on_gpt_preset', (76, 81))):
        assert tuple(presets['Default'][key][track] for track in ('A', 'E')) == pair
        retrieval = presets['RetrievalPriority'][key]
        assert retrieval['A'] > retrieval['E']

    reconciliation = source('02_taxonomy/phase_02/reconciliation/RECONCILIATION.md')
    assert '120 行中 31 行' in reconciliation and '另有 3 行仅提示身份待核' in reconciliation
    original = source(f'{AUDITS}/g2_asset_identity_batch13/README.md')
    assert '仍缺原数据发布方将历史 `v2` 绑定' in original

    topology = json.loads(source(f'{AUDITS}/taxonomy_topology_audit_next/verification.json'))
    nodes = topology['snapshots']
    assert (nodes['phase03_A']['nodes'], nodes['phase03_E']['nodes']) == ({'A': 310}, {'E': 332})
    assert nodes['m1_candidate']['nodes'] == {'A': 312, 'E': 334}
    assert all(snapshot['cycles_or_unreachable'] == 0 for snapshot in nodes.values())

    registry = json.loads(source('04_standards/m1/formal_classification_registry.json'))
    assert registry['publications'] == []
    dreqs = source('01_research/phase_05/specialist/registry.jsonl').splitlines()
    assert len(dreqs) == 698
    food = json.loads(source(f'{AUDITS}/g2_type_intake_next/verification.json'))
    assert food['real_candidate_reviews'] == {
        'DREQ-0666': 'ready_for_independent_type_review',
        'DREQ-0671': 'review_as_evidence_relation',
        'DREQ-0682': 'hold_pair_unverified',
    }
    rights = source(f'{AUDITS}/rights_scope_independent_next/README.md')
    reference = source('11_validation/asset_pilot_precheck_next/README.md')
    assert '政策变更前实际下载的副本' in rights and '该验证数据不会公开' in reference

    ui = json.loads(source(f'{AUDITS}/dataset_catalog_prototype_next/verification.json'))
    assert ui['passed'] == ui['total'] == 11
    assert ui['actual_assets_accessed'] == ui['granted_permissions'] == ui['real_user_acceptance_sessions'] == 0
    tasks = json.loads(source('TASK_TRACKER.json'))
    assert tasks['gates'] == {'G1': 'passed_dual_track', **{f'G{i}': 'open' for i in range(2, 6)}}
    receipt = {
        'baseline': BASELINE,
        'questions': list(questions),
        'fixed_source_links': linked_count,
        'fixed_source_sha256': dict(sorted(sources.items())),
        'verified': ['score_order', 'reconciliation_counts_and_asset_version', 'tree_snapshots',
                     'formal_registry_state', 'dreq_count_and_candidate_outcomes',
                     'reuse_and_reference_limits', 'existing_browser_results_and_gates'],
        'scope': 'internal preparation, fixed evidence replay, no mock interview',
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
