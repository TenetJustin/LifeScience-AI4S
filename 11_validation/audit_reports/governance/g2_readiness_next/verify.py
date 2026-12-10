import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASELINE = 'a364f96041fac73aa6243c76449e7aaca91ff4a3'
REVIEW = '02_taxonomy/science_review'
AUDIT = '11_validation/audit_reports'


def build_readiness(mapping_batch, asset_batch, scope_batch):
    hashes = {}

    def load(path, new=False, json_lines=False):
        if new:
            data = (ROOT / path).read_bytes()
        else:
            data = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        hashes[path] = {'location': 'round_artifact' if new else 'fixed_git_commit',
                        'sha256': sha256(data).hexdigest()}
        if json_lines:
            return [json.loads(line) for line in data.splitlines() if line.strip()]
        return json.loads(data)

    tracker = load('TASK_TRACKER.json')
    checkpoint = load(f'{AUDIT}/governance/gate_checkpoint.json')
    engineering = load(f'{AUDIT}/m1/engineering.json')
    intake = load(f'{AUDIT}/governance/m1_intake.json')
    nodes = load(f'{REVIEW}/proposal_scope.json')
    groups = load(f'{REVIEW}/group_reviews.json')
    preview = load(f'{REVIEW}/combined_scoped_preview/verification_with_r01.json')
    mappings = load(f'{REVIEW}/mapping_proposals.jsonl', json_lines=True)
    stress_cases = load('02_taxonomy/m1/stress_review.json')
    registry = load('04_standards/m1/formal_classification_registry.json')
    pilot = load('11_validation/asset_pilot_precheck_next/check_result.json')
    catalog = load(f'{AUDIT}/dataset_catalog_prototype_next/verification.json')
    handoff = load(f'{AUDIT}/release_openability_next/verification.json')
    sources_scope = f'{AUDIT}/g2_scope_coverage_batch{scope_batch}.json'
    scope = load(sources_scope, new=scope_batch > 49)
    mapping_check = f'{REVIEW}/g2_batch{mapping_batch}/verification.json'
    asset_check = f'{AUDIT}/g2_asset_identity_batch{asset_batch}/verification.json'
    latest_mapping = load(mapping_check, new=mapping_batch > 28)
    latest_asset = load(asset_check, new=asset_batch > 24)

    states = tracker['gates']
    assert states == {'G1': 'passed_dual_track', **{f'G{i}': 'open' for i in range(2, 6)}}
    assert tracker['execution_model']['decision_id'] == 'D-025'
    assert engineering['status'] == 'engineering_pass' and engineering['scientific_signoff'] == 'pending'
    assert len(nodes['nodes']) == intake['node_scope_proposals']
    parent_groups = sum(len(item['parents']) for item in groups['sibling_groups'])
    assert parent_groups == intake['sibling_parent_groups']
    assert len(groups['exclusion_groups']) == intake['shared_exclusion_groups']
    assert preview['status'] == 'replayed_in_memory' and preview['registry_changed'] is False

    row_numbers = [record['row'] for record in mappings]
    assert len(row_numbers) == len(set(row_numbers)) == intake['overlay_mappings']
    assert len(mappings) - 1 == engineering['taxonomy']['crosswalk_rows']
    assert all(record['usable_for_automatic_conversion'] is False for record in mappings)
    assert all(record['exact_match_authorized'] is False for record in mappings)
    relation_counts = Counter(row['proposed_relation'] or 'unassigned' for row in mappings)
    assert latest_mapping['mapping_row'] in row_numbers
    assert latest_mapping['patch_on_repository'] == 'not_applied'
    assert latest_asset.get('passed') is True or latest_asset.get('result', '').startswith('passed')

    types = tracker['phase05_specialist']
    assert types['item_level_research'] == engineering['phase05']['demands'] == scope['total_demands']
    assert scope['baseline_focused_scopes'] + scope['baseline_scopes_requiring_supplement'] == scope['total_demands']
    assert scope['baseline_scopes_requiring_supplement'] == (
        scope['supplemental_scopes_verified_by_adjudications'] + scope['scopes_requiring_supplement']
    )
    assert sum(scope['remaining_by_domain'].values()) == scope['scopes_requiring_supplement']
    assert not scope['formal_type_admissions_counted'] and types['formal_admissions'] == 0
    assert not registry['publications'] and not pilot['g3_accepted']
    assert catalog['passed'] == catalog['total'] and catalog['real_user_acceptance_sessions'] == 0
    assert catalog['actual_assets_accessed'] == 0
    assert all(not entry['deliverable_paths_at_baseline'] for entry in handoff['formal_deliverables'])

    tasks = {task['id']: task for task in tracker['active_followups']}
    followups = {
        task_id: {'status_at_fixed_base': tasks[task_id]['status'],
                  'attached_work_at_fixed_base': tasks[task_id]['outputs'],
                  'latest_round_artifacts': new_reference}
        for task_id, new_reference in {
            'M1-SCI-01': [mapping_check], 'M1-SCI-02': [mapping_check],
            'M1-SCI-03': [asset_check], 'M1-SCI-04': [sources_scope],
        }.items()
    }
    assert set(followups) == set(tasks['M1-G2']['depends_on'])
    original_paths = set(subprocess.check_output(
        ['git', 'ls-tree', '-r', '-t', '--name-only', BASELINE], cwd=ROOT, text=True,
    ).splitlines())
    for task_id, followup in followups.items():
        for path in followup['attached_work_at_fixed_base']:
            assert path.rstrip('/') in original_paths, (task_id, path)

    status = {
        'baseline': BASELINE,
        'states_at_fixed_baseline': states,
        'evaluation_status': 'evidence_reevaluated_without_gate_approval',
        'g2': {
            'engineering_state': engineering['status'],
            'scientific_state': engineering['scientific_signoff'],
            'node_scope': {'proposals': len(nodes['nodes']), 'sibling_parent_groups': parent_groups,
                           'exclusion_groups': len(groups['exclusion_groups']),
                           'latest_combined_preview_nodes': preview['changed_nodes'],
                           'canonical_registry_changed_by_preview': preview['registry_changed']},
            'mapping_scope': {'proposals': len(mappings),
                              'canonical_candidate_relation_counts': dict(sorted(relation_counts.items())),
                              'automatic_conversion_authorizations': 0,
                              'latest_audited_row': latest_mapping['mapping_row'],
                              'latest_audited_relation': latest_mapping['relation']},
            'asset_scope': {'historical_pressure_cases': len(stress_cases['cases']),
                            'latest_asset_batch_evidence': asset_check},
            'type_scope': {'total_dreq': scope['total_demands'],
                           'base_focused_scopes': scope['baseline_focused_scopes'],
                           'base_needs_focused_review': scope['baseline_scopes_requiring_supplement'],
                           'supplemented_focused_scopes': scope['supplemental_scopes_verified_by_adjudications'],
                           'outstanding_focused_scopes': scope['scopes_requiring_supplement'],
                           'outstanding_by_domain': scope['remaining_by_domain'],
                           'formal_admissions_in_tracker': types['formal_admissions']},
            'followups': followups,
        },
        'downstream': {
            'G3': {'formal_classification_publications': len(registry['publications']),
                   'pilot_scope': pilot['scope'], 'pilot_accepted': pilot['g3_accepted']},
            'G4': {'synthetic_catalogue_cases_passed': catalog['passed'],
                   'actual_assets_accessed_by_catalogue_test': catalog['actual_assets_accessed'],
                   'real_user_acceptance_sessions': catalog['real_user_acceptance_sessions']},
            'G5': {'formal_files_in_openability_audit': handoff['formal_deliverables'],
                   'final_acceptance_owner': 'project_owner'},
        },
        'existing_gate_requirements': {
            gate['id']: {key: gate[key] for key in ('criteria', 'unmet', 'dependent_execution')}
            for gate in checkpoint['gates']
        },
        'verified_input_sha256': hashes,
    }
    return status


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mapping-batch', type=int, default=29)
    parser.add_argument('--asset-batch', type=int, default=25)
    parser.add_argument('--scope-batch', type=int, default=51)
    options = parser.parse_args()
    print(json.dumps(build_readiness(options.mapping_batch, options.asset_batch, options.scope_batch),
                     ensure_ascii=False, indent=2))
