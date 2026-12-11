"""Replay public catalogue screening scenarios and synthetic training selection locally."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = 'cfc24599b84f6bec5853e3972e0f240607a267dd'
AUDIT = '11_validation/audit_reports/'
RIGHTS = AUDIT + 'rights_scope_independent_next/'
COMPLIANCE = AUDIT + 'compliance_checklist_next/'
LEAKAGE = AUDIT + 'ai_leakage_research_next/'
WORKFLOW = AUDIT + 'ai_ready_workflow_next/'
PILOT = '11_validation/asset_pilot_precheck_next/'
CATALOGUE = '10_prototype/dataset_catalog/'
SOURCES = {'rights': RIGHTS + 'review.json', 'identity': AUDIT + 'dataset_identity_review_next/review.json',
           'biotime': AUDIT + 'g2_asset_identity_batch22/review.json', 'reference': PILOT + 'reference_review.json',
           'reference_result': PILOT + 'check_result.json'}
LIVE_INPUTS = (RIGHTS, COMPLIANCE, LEAKAGE, WORKFLOW, PILOT, CATALOGUE,
               *(AUDIT + folder + '/' for folder in (
                   'quality_reporting_next', 'record_quality_design_next', 'release_delta_design_next',
                   'supervised_label_quality_next', 'multimodal_alignment_next', 'split_design_next',
               )))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def raw(path):
    return git('show', f'{BASE}:{path}')


def read(path):
    return json.loads(raw(path))


def pointer(document, label):
    for segment in label.strip('/').split('/'):
        document = document[int(segment)] if isinstance(document, list) else document[segment]
    return document


def load_inherited(path, module_name):
    spec = spec_from_file_location(module_name, ROOT / path)
    assert spec and spec.loader
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def public_records(cases):
    verified = {key: read(path) for key, path in SOURCES.items()}
    primary_scopes = verified['rights']['cases']
    assert all(not case['training_approved'] and not case['output_approved'] for case in primary_scopes.values())
    assert not verified['reference_result']['eligible_for_review'] and not verified['reference_result']['g3_accepted']
    outcomes = []
    for case in cases:
        evidence = []
        for check in case['checks']:
            source_id = check['source']
            field = check['pointer']
            observed = pointer(verified[source_id], field)
            assert observed == check['value'], (case['id'], field, observed)
            evidence.append({'source_path': SOURCES[source_id], 'pointer': field, 'value': observed})
        # Criteria describe this specific request. No metadata-only case can release a real action.
        if case['role_fits_request'] is False:
            state = 'blocked_role_mismatch'
        elif case.get('request_assumption') == 'prior_copy_CC0_applies_to_current_acquisition':
            neon = primary_scopes['NEON']
            assert neon['version_doi'] == case['release'] and neon['individual_acquisition_evidence'] is None
            assert neon['publisher_current_license'] != neon['datacite_other_assertion']
            state = 'blocked_licence_scope_assumption'
        else:
            state = 'pending_evidence'
        assert state == case['trial_state']
        outcomes.append({'id': case['id'], 'release': case['release'], 'state': state,
                         'evidenced_publication_role': case['known_role'], 'checked_fields': evidence,
                         'scope': 'documentary_preflight_only', 'permission_granted': False})
    return outcomes


def catalogue_outputs():
    script = HERE / 'catalog_check.mjs'
    observed = json.loads(subprocess.check_output(['node', str(script)], cwd=ROOT))
    assert observed['synthetic'] and observed['row_count'] == 7
    for result in observed['results'].values():
        assert result['exact_v2'] == [{'id': 'DEMO-WETLAND-2024', 'asset_id': 'DEMO-WETLAND', 'release': '2024-demo.2'}]
        assert result['exact_v1'] == [{'id': 'DEMO-WETLAND-2023', 'asset_id': 'DEMO-WETLAND', 'release': '2023-demo.1'}]
        assert result['absent_edition'] == result['real_doi_not_in_catalogue'] == []
    return observed


def make_synthetic_case(choice, policy):
    request = {'asset': choice['asset_id'], 'release': choice['release'], 'component': 'synthetic-observed-reference-table',
               'action': 'train', 'purpose': 'synthetic-estuary-study', 'actor': 'fixture-researcher',
               'environment': 'synthetic-local-only', 'recipient': 'fixture-study-team'}
    attestations = [{'check': check, 'scope': dict(request), 'status': 'verified_conditions_met',
                     'evidence_id': f'synthetic-{check}', 'locator': f'fixture/{check}', 'reviewer_id': 'fixture-rights-reviewer',
                     'reviewed_at': '2026-12-09T00:00:00+00:00', 'validity': 'fixed_until',
                     'valid_until': '2026-12-12T00:00:00+00:00'} for check in policy['checklists']['train']]
    split = {'records': [{'group': f'fixture-scene-{i}', 'observation_digest': sha256(f'fixture-stable-{i}'.encode()).hexdigest(),
                          'split': part, 'target_tick': 10 + i, 'feature_available_tick': 9 + i}
                         for i, part in enumerate(('train', 'validation', 'test'), 1)],
             'preprocessing_fit_splits': ['train'], 'model_training_inventory': 'version_and_audited_documents_bound'}
    return {'catalogue_record': choice, 'scope': request, 'attestations': attestations, 'split': split,
            'label_role': 'fixture_verified_observation', 'required_role': 'fixture_verified_observation',
            'label_supports_catalogue_release': choice['release']}


def mutate(packet, variant):
    rights = next(item for item in packet['attestations'] if item['check'] == 'rights')
    lifecycle = next(item for item in packet['attestations'] if item['check'] == 'lifecycle')
    if variant == 'none':
        return
    if variant == 'wrong_release':
        # Even internally coherent attestations cannot override the exact selected release identity.
        packet['scope']['release'] = '2023-demo.1'
        for item in packet['attestations']:
            item['scope']['release'] = '2023-demo.1'
    elif variant == 'wrong_purpose':
        rights['scope']['purpose'] = 'fixture-documentation-only'
    elif variant == 'wrong_component':
        rights['scope']['component'] = 'fixture-citation-text-only'
    elif variant == 'withdrawn':
        lifecycle['status'] = 'verified_restriction_prevents_action'
    elif variant == 'no_rights_evidence':
        packet['attestations'].remove(rights)
    elif variant == 'prediction_role':
        packet['label_role'] = 'fixture_model_prediction'
    elif variant == 'unknown_label_role':
        packet['label_role'] = None
    elif variant == 'wrong_label_release':
        packet['label_supports_catalogue_release'] = '2023-demo.1'
    elif variant == 'group_overlap':
        packet['split']['records'][-1]['group'] = packet['split']['records'][0]['group']
    elif variant == 'same_digest':
        packet['split']['records'][-1]['observation_digest'] = packet['split']['records'][0]['observation_digest']
    elif variant == 'fit_on_heldout':
        packet['split']['preprocessing_fit_splits'] = ['train', 'test']
    elif variant == 'unknown_exposure':
        packet['split']['model_training_inventory'] = 'unknown'
    elif variant == 'missing_holdout':
        packet['split']['records'].pop()
    else:
        raise ValueError(variant)


def screen_synthetic(packet, policy, evaluate, scan):
    request = packet['scope']
    candidate = packet['catalogue_record']
    findings = []
    blocked = request['release'] != candidate['release'] or request['asset'] != candidate['asset_id']
    if blocked:
        findings.append('selected_release_differs_from_catalogue')
    rights = evaluate(request, packet['attestations'], policy, datetime(2026, 12, 10, tzinfo=timezone.utc))
    assert rights['approved'] is False
    if rights['status'] == 'blocked':
        blocked = True
        findings.append('training_rights_blocked')
    elif rights['status'] != 'ready_for_review':
        findings.append('training_rights_need_review')
    if packet['label_role'] is None:
        findings.append('label_role_not_evidenced')
    elif packet['label_role'] != packet['required_role']:
        blocked = True
        findings.append('requested_observation_role_mismatch')
    if packet['label_supports_catalogue_release'] != candidate['release']:
        blocked = True
        findings.append('label_scope_release_mismatch')
    leakage = scan(packet['split'])
    assert leakage['claims_full_independence'] is False
    hard = {'same_observation_group_across_splits', 'identical_observation_content_across_splits',
            'feature_known_only_after_prediction', 'fitted_transform_used_non_training_records', 'test_reuse_for_selection'}
    blocked = blocked or bool(hard & set(leakage['flags']))
    findings.extend(leakage['flags'])
    decision = 'blocked_synthetic' if blocked else 'pending_synthetic' if findings else 'review_ready_synthetic_only'
    return {'decision': decision, 'flags': sorted(findings), 'permission_scope_status': rights['status'],
            'leakage_claim': leakage['claims_full_independence'], 'real_permission_granted': False}


def replay_synthetic(cases, catalogue):
    eval_scope = load_inherited(COMPLIANCE + 'verify.py', 'training_selection_compliance').evaluate
    scan = load_inherited(LEAKAGE + 'verify.py', 'training_selection_leakage').scan
    policy = read(COMPLIANCE + 'checklist.json')
    catalog_choice = catalogue['results']['metadata']['exact_v2'][0]
    original = make_synthetic_case(catalog_choice, policy)
    results = []
    for case in cases:
        packet = deepcopy(original)
        mutate(packet, case['mutation'])
        outcome = screen_synthetic(packet, policy, eval_scope, scan)
        assert outcome['decision'] == case['expected'] and outcome['flags'] == sorted(case['expected_flags']), (case['id'], outcome)
        results.append({'id': case['id'], **outcome})
    return results


def prior_replays():
    inputs = ((RIGHTS + 'verify.py', RIGHTS + 'verification.json', None),
              (COMPLIANCE + 'verify.py', COMPLIANCE + 'verification.json', None),
              (PILOT + 'check_reference.py', PILOT + 'check_result.json', None),
              (LEAKAGE + 'verify.py', LEAKAGE + 'verification.json', None),
              (WORKFLOW + 'verify.py', WORKFLOW + 'verification.json', None),
              (PILOT + 'check_reference.py', PILOT + 'test_result.json', '--self-test'))
    results = []
    for script, target, argument in inputs:
        out = subprocess.check_output([sys.executable, '-B', script, *([argument] if argument else [])], cwd=ROOT)
        assert out == raw(target), target
        results.append({'path': script, 'option': argument, 'matches_receipt': target, 'stdout_sha256': sha256(out).hexdigest()})
    return results


def main():
    assert not git('diff', '--name-only', BASE, '--', *LIVE_INPUTS), 'inherited executable inputs differ from baseline'
    inputs = json.loads((HERE / 'scenarios.json').read_text())
    assert inputs['fixed_commit'] == BASE
    catalogue = catalogue_outputs()
    real = public_records(inputs['publication_metadata_scenarios'])
    synthetic = replay_synthetic(inputs['synthetic_filter_scenarios'], catalogue)
    gates = read('TASK_TRACKER.json')['gates']
    assert gates['G3'] == gates['G4'] == 'open'
    source_files = (*SOURCES.values(), RIGHTS + 'source_receipts.json', PILOT + 'source_receipts.json',
                    AUDIT + 'g2_asset_identity_batch22/source_receipts.json',
                    CATALOGUE + 'catalog-core.mjs', CATALOGUE + 'catalog.fixture.json')
    result = {'task': '14.18', 'fixed_commit': BASE, 'recommendation': 'partial', 'g3': gates['G3'], 'g4': gates['G4'],
              'pinned_inputs_sha256': {path: sha256(raw(path)).hexdigest() for path in source_files},
              'public_metadata_cases': real, 'public_metadata_state_counts': dict(sorted(Counter(x['state'] for x in real).items())),
              'catalogue_actual_module_output': catalogue, 'synthetic_filter_cases': synthetic,
              'synthetic_state_counts': dict(sorted(Counter(x['decision'] for x in synthetic).items())),
              'inherited_replays': prior_replays(), 'real_permission_grants': 0, 'real_payloads_retrieved': 0,
              'real_user_sessions': 0, 'real_training_runs': 0, 'real_heldout_split_population': None,
              'formal_eligible_selection_rate': None, 'formal_selection_state': 'not_measured_no_frozen_lawful_real_test_set'}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
