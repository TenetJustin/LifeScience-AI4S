"""Check the two review submissions against fixed independent evidence and mappings."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = 'f9b63038907b83980ac9e41fffe893c5195e274a'
SCIENCE = '02_taxonomy/science_review'
STANDARD = '01_research/phase_05/specialist/registry.jsonl'
FROZEN = {}
UNKNOWN_STATES = {'unreported', 'not_observed', 'unknown', 'bare_zero'}


def fixed(path):
    body = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
    FROZEN[path] = sha256(body).hexdigest()
    return body


def route(candidate, item):
    if not item['fixed_release'] or not item['scope_key_complete']:
        return 'hold_release_or_observation_key'
    state = item['state']
    if state in UNKNOWN_STATES:
        return 'retain_original_unknown_or_unverified_state'
    if state in candidate['separate_scope']:
        return 'separate_scientific_scope'
    if state in candidate['review_states']:
        return 'bounded_independent_review'
    return 'outside_this_review'


def fixture_checks(by_id):
    cases = (
        ('dated_plant_explicit_no', 'DREQ-0190', 'explicit_absent', True, True, 'bounded_independent_review'),
        ('dated_plant_uncertainty', 'DREQ-0190', 'reported_uncertain', True, True, 'bounded_independent_review'),
        ('plant_no_visit', 'DREQ-0190', 'not_observed', True, True, 'retain_original_unknown_or_unverified_state'),
        ('plant_modelled_start', 'DREQ-0190', 'exact_start', True, True, 'separate_scientific_scope'),
        ('plant_missing_observation_day', 'DREQ-0190', 'explicit_present', True, False, 'hold_release_or_observation_key'),
        ('numeric_pheno_count_is_not_event_count', 'DREQ-0190', 'explicit_observed_count', True, True, 'outside_this_review'),
        ('event_taxon_observed_count', 'DREQ-0234', 'explicit_observed_count', True, True, 'bounded_independent_review'),
        ('count_without_fixed_publication', 'DREQ-0234', 'explicit_observed_count', False, True, 'hold_release_or_observation_key'),
        ('bare_numeric_zero', 'DREQ-0234', 'bare_zero', True, True, 'retain_original_unknown_or_unverified_state'),
        ('confirmed_non_detection', 'DREQ-0234', 'explicit_nondetection', True, True, 'separate_scientific_scope'),
        ('published_cross_event_matrix', 'DREQ-0234', 'comparable_cross_event_matrix', True, True, 'separate_scientific_scope'),
        ('absence_of_row', 'DREQ-0234', 'unreported', True, True, 'retain_original_unknown_or_unverified_state'),
    )
    results = {}
    for name, demand, state, fixed_release, scope_key_complete, expected in cases:
        results[name] = route(by_id[demand], dict(state=state, fixed_release=fixed_release, scope_key_complete=scope_key_complete))
        assert results[name] == expected, name
    return results


def plant_criteria(case):
    evidence = case['evidence_roles']
    primary = json.loads(fixed(f'{SCIENCE}/g2_batch63/review.json'))
    assert primary['dreq_id'] == case['demand_id']
    assert evidence['primary_release'] == [primary['neon_case']['doi']]
    assert evidence['independent_direct_content'] == [primary['independent_reproductive_case']['fixed_doi']]
    assert not primary['neon_case']['guides']['exact_release_guide_binding_verified']
    assert primary['decision']['limited_work_to_refer_for_independent_review'] == 'direct_status_on_observation_day_for_documented_individual_or_patch'
    assert not primary['decision']['release_specific_missing_value_encoding_verified']
    assert not primary['decision']['direct_exact_onset_or_end_scope_referred']
    receipt = json.loads(fixed(evidence['scope_receipt']))
    assert receipt['narrow_status_scope_ready_for_independent_review'] and receipt['formal_admissions'] == 0


def community_criteria(case):
    evidence = case['evidence_roles']
    screening = json.loads(fixed('11_validation/audit_reports/g2_macro_type_admission_screen_next/review.json'))
    initial = next(row for row in screening['records'] if row['demand_id'] == case['demand_id'])
    assert initial['disposition'] == 'narrow_scope_ready_for_independent_review'
    provider = json.loads(fixed(f'{SCIENCE}/g2_batch62/review.json'))
    assert evidence['primary_release'] == [provider['official_release']['doi']]
    assert not provider['official_release']['exact_schema_bound_to_release']
    surveys = json.loads(fixed(f'{SCIENCE}/g2_batch59/review.json'))
    distinct = next(row for row in surveys['matched_cases'] if row['id'] == 'INBO_SAMPLING_EVENT')
    assert evidence['independent_direct_content'] == [distinct['doi']]
    assert {'eventID', 'occurrenceID', 'recorded_individual_count'} <= set(distinct['reported_elements'])
    matrix = json.loads(fixed(f'{SCIENCE}/g2_batch60/review.json'))
    assert evidence['independent_published_matrix_component'] == [matrix['release']['file_component_doi']]
    assert not matrix['axis_and_semantics']['matrix_row_identity_verified']
    assert not matrix['axis_and_semantics']['comparison_denominator_verified']
    receipt = json.loads(fixed(evidence['scope_receipt']))
    assert not receipt['release_2025_per_taxon_nondetection_policy_verified'] and receipt['formal_admissions'] == 0


def verify():
    docket = json.loads((HERE / 'docket.json').read_text())
    by_id = {case['demand_id']: case for case in docket['candidates']}
    assert docket['baseline'] == BASELINE and set(by_id) == {'DREQ-0190', 'DREQ-0234'}
    assert docket['acceptance_scope'] == 'submission_for_independent_scientific_review'
    assert docket['formal_type_admissions'] == 0 and docket['gate_status'] == 'open'
    registry = {row['demand_id']: row for line in fixed(STANDARD).splitlines() if (row := json.loads(line))['demand_id'] in by_id}
    index = {row['row']: row for line in fixed(f'{SCIENCE}/mapping_proposals.jsonl').splitlines() if (row := json.loads(line))['row'] in {52, 90}}
    for uid, case in by_id.items():
        assert registry[uid]['admission'] == 'candidate_only' and registry[uid]['independent_scientific_acceptance'] == 'pending'
        assert case['observation_key_components'] and case['unresolved'] and case['review_eligible_only']
        assert set(case['review_states']).isdisjoint(case['separate_scope'])
        assert case['evidence_roles']['product_guide_release_binding_verified'] is False
        row = index[case['mapping_row']]
        assert case['research_paths'] == [row['a'], row['e']]
        assert row['status'] == 'under_scientific_review' and not row['usable_for_automatic_conversion']
        assert not row['exact_match_authorized']
    plant_criteria(by_id['DREQ-0190'])
    community_criteria(by_id['DREQ-0234'])
    return dict(baseline=BASELINE, candidates_prepared=sorted(by_id), release_evidence_scope='public_metadata_and_guides_only',
                evidence_sha256=FROZEN, review_completed=False, candidate_merge_authorized=False,
                fixtures=fixture_checks(by_id), formal_type_admissions=0, g2='open', passed=True)


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
