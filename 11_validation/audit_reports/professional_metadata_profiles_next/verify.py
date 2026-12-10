"""Run the local 07.05 draft schema and condition tests on synthetic metadata only."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

from jsonschema import Draft202012Validator, FormatChecker


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '694aa11a86a319f550584f50fcf20ff43b0c8589'
SOURCE_AUDIT = '11_validation/audit_reports/professional_metadata_standards_next/'
SCHEMA_PATH = HERE / 'profiles.schema.json'
BASIS_PATH = HERE / 'basis.json'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def read(path):
    return json.loads(git('show', f'{BASE}:{path}'))


def invalid(*codes):
    return {'status': 'invalid_for_candidate_profile', 'findings': list(codes)}


def pending(*codes):
    return {'status': 'pending_evidence', 'findings': list(codes)}


def ready():
    return {'status': 'candidate_ready_for_metadata_review', 'findings': []}


def reversed_period(period):
    return date.fromisoformat(period['start']) > date.fromisoformat(period['end'])


def ecological(packet):
    if packet.get('event') and reversed_period(packet['event']['survey_period']):
        return invalid('survey_period_reversed')
    if packet['state'] == 'unknown':
        return pending('occurrence_unknown_retained')
    source_to_candidate = {'detected': 'detected', 'notDetected': 'not_detected'}
    if source_to_candidate[packet['source_state']] != packet['state']:
        return invalid('source_and_normalized_state_disagree')
    if packet['state'] == 'not_detected' and packet['event']['surveyed_taxon_ref'] != packet['taxon_ref']:
        return invalid('non_detection_taxon_outside_stated_scope')
    return ready()


def aggregation(packet):
    if reversed_period(packet['observation_period']):
        return invalid('observation_period_reversed')
    denominator = packet.get('denominator')
    if denominator is None:
        return ready()
    if denominator['state'] != 'known':
        return pending('reported_denominator_unavailable')
    if reversed_period(denominator['reference_period']):
        return invalid('denominator_period_reversed')
    if denominator['population_scope_id'] != packet['population_scope_id']:
        return invalid('denominator_population_scope_conflict')
    if denominator['period_relation'] == 'same_period' and denominator['reference_period'] != packet['observation_period']:
        return invalid('denominator_period_assertion_conflict')
    # A differently dated official denominator can be used under a cited publisher method.
    return ready()


def release(packet):
    distribution, rights, observed = packet['distribution'], packet['use_rights'], packet.get('access_observation')
    if rights['release_id'] != packet['release_id'] or rights['component_id'] != distribution['component_id']:
        return invalid('rights_release_or_component_conflict')
    if observed and observed['component_id'] != distribution['component_id']:
        return invalid('access_component_conflict')
    if observed and observed['status'] == 'response_headers_only' and observed['method'] != 'HEAD':
        return invalid('headers_only_status_requires_head_observation')
    findings = []
    if packet.get('concept_id') == packet['release_id']:
        findings.append('separate_release_identity_needs_evidence')
    if rights['state'] != 'verified_scope':
        findings.append('use_rights_not_resolved')
    if not observed or observed['status'] in ('unknown', 'restricted'):
        findings.append('access_for_stated_use_not_resolved')
    return pending(*findings) if findings else ready()


CHECKS = {'ecological_occurrence': ecological, 'public_aggregate': aggregation, 'fixed_release': release}


def check(packet, validator):
    errors = sorted(validator.iter_errors(packet), key=lambda item: (list(map(str, item.absolute_path)), item.message))
    if errors:
        result = invalid('candidate_schema_rejected')
    else:
        result = CHECKS[packet['profile']](packet)
    return {**result, 'project_or_action_approved': False}


def fixtures():
    def evidence(key):
        return {'source_id': f'fixture-{key}', 'locator': f'local synthetic evidence {key}'}

    observed_period = {'start': '2023-01-01', 'end': '2023-12-31'}
    ecological_example = {'profile': 'ecological_occurrence', 'occurrence_id': 'fixture-occ', 'taxon_ref': 'fixture-taxon',
                          'taxon_authority_version': 'fixture-vocabulary-1', 'state': 'not_detected', 'source_state': 'notDetected',
                          'event': {'id': 'fixture-event', 'survey_period': observed_period, 'scope_id': 'fixture-ecoscape',
                                    'protocol_id': 'fixture-protocol', 'surveyed_taxon_ref': 'fixture-taxon',
                                    'effort_ref': evidence('effort')}, 'source_evidence': evidence('event')}
    aggregate_example = {'profile': 'public_aggregate', 'indicator_id': 'fixture-public-indicator', 'measure_kind': 'crude_rate',
                         'numerator_unit': 'care_episode', 'population_scope_id': 'fixture-inscribed-population',
                         'observation_period': observed_period, 'publication_date': '2024-01-15',
                         'denominator': {'state': 'known', 'population_scope_id': 'fixture-inscribed-population',
                                         'unit': 'registered_person', 'size': 100, 'reference_period': observed_period,
                                         'period_relation': 'same_period', 'applicability_evidence': evidence('scope')},
                         'source_evidence': evidence('aggregate')}
    distribution = {'component_id': 'fixture-main-file', 'kind': 'download', 'url': 'https://example.invalid/fixed'}
    release_example = {'profile': 'fixed_release', 'release_id': 'fixture-release-two', 'concept_id': 'fixture-series',
                       'release_evidence': evidence('release'), 'distribution': distribution,
                       'access_observation': {'component_id': 'fixture-main-file', 'observed_at': '2026-12-10T00:00:00Z',
                                              'method': 'HEAD', 'status': 'response_headers_only', 'evidence': evidence('head')},
                       'use_rights': {'state': 'verified_scope', 'release_id': 'fixture-release-two', 'component_id': 'fixture-main-file',
                                      'purpose': 'synthetic demonstration', 'licence_id': 'fixture-paper-terms', 'evidence': evidence('rights')}}
    return ecological_example, aggregate_example, release_example, evidence


def fixture_tests(validator):
    ecology, stats, archive, evidence = fixtures()
    rows = []

    def run(case_id, base, expected, mutation=None):
        sample = deepcopy(base)
        if mutation:
            mutation(sample)
        result = check(sample, validator)
        assert result == {**expected, 'project_or_action_approved': False}, (case_id, result)
        rows.append({'id': case_id, 'profile': sample['profile'], **result})

    prior_period = {'start': '2021-01-01', 'end': '2021-12-31'}
    run('known_non_detection_with_scope', ecology, ready())
    run('positive_detection_has_supported_source', ecology, ready(), lambda x: x.update(state='detected', source_state='detected'))
    run('missing_survey_event_rejects_non_detection', ecology, invalid('candidate_schema_rejected'), lambda x: x.pop('event'))
    run('missing_effort_rejects_non_detection', ecology, invalid('candidate_schema_rejected'), lambda x: x['event'].pop('effort_ref'))
    run('surveyed_taxon_mismatch', ecology, invalid('non_detection_taxon_outside_stated_scope'),
        lambda x: x['event'].update(surveyed_taxon_ref='fixture-other-taxon'))
    run('source_spelling_cannot_be_normalized_silently', ecology, invalid('source_and_normalized_state_disagree'),
        lambda x: x.update(state='detected'))
    unknown_occurrence = {key: value for key, value in ecology.items() if key not in ('event', 'source_state')}
    run('unknown_is_retained_without_inferred_absence', unknown_occurrence, pending('occurrence_unknown_retained'),
        lambda x: x.update(state='unknown', unknown_reason='not_reported'))
    run('known_rate_denominator_for_same_period', stats, ready())
    def count_only(x):
        x['measure_kind'] = 'published_count'
        x.pop('denominator')
    run('count_does_not_force_denominator', stats, ready(), count_only)
    run('reported_rate_without_denominator_requires_explicit_state', stats, invalid('candidate_schema_rejected'),
        lambda x: x.pop('denominator'))
    run('suppressed_denominator_stays_pending', stats, pending('reported_denominator_unavailable'),
        lambda x: x.update(denominator={'state': 'suppressed'}))
    run('suppressed_denominator_cannot_be_filled_with_zero', stats, invalid('candidate_schema_rejected'),
        lambda x: x.update(denominator={'state': 'suppressed', 'size': 0}))
    run('prior_census_with_scoped_producer_method', stats, ready(),
        lambda x: x['denominator'].update(reference_period=prior_period, period_relation='explicit_publisher_method'))
    run('same_period_requires_actual_period_match', stats, invalid('denominator_period_assertion_conflict'),
        lambda x: x['denominator'].update(reference_period=prior_period))
    run('populations_cannot_silently_swap', stats, invalid('denominator_population_scope_conflict'),
        lambda x: x['denominator'].update(population_scope_id='fixture-different-population'))
    run('standardized_rate_requires_method_and_population', stats, invalid('candidate_schema_rejected'),
        lambda x: x.update(measure_kind='standardized_rate'))
    run('standardized_rate_metadata_keeps_reference_population', stats, ready(),
        lambda x: x.update(measure_kind='standardized_rate', standard_population_id='fixture-standard-version',
                           standardization_method_evidence=evidence('standardized')))
    run('release_without_label_keeps_fixed_key_and_proof', archive, ready())
    def missing_right(x):
        rights = x['use_rights']
        rights.pop('licence_id')
        rights.pop('evidence')
        rights['state'] = 'unknown'
    run('head_never_fills_missing_rights', archive, pending('use_rights_not_resolved'), missing_right)
    run('wrong_edition_rights_do_not_transfer', archive, invalid('rights_release_or_component_conflict'),
        lambda x: x['use_rights'].update(release_id='fixture-release-one'))
    run('observed_wrong_component_rejected', archive, invalid('access_component_conflict'),
        lambda x: x['access_observation'].update(component_id='fixture-review-document'))
    run('metadata_request_cannot_assert_head_only', archive, invalid('headers_only_status_requires_head_observation'),
        lambda x: x['access_observation'].update(method='metadata_GET'))
    run('documented_restriction_keeps_access_pending', archive, pending('access_for_stated_use_not_resolved'),
        lambda x: x['access_observation'].update(status='restricted'))
    run('concept_only_value_requires_release_evidence', archive, pending('separate_release_identity_needs_evidence'),
        lambda x: x.update(concept_id=x['release_id']))
    run('licence_claim_without_proof_rejected', archive, invalid('candidate_schema_rejected'), lambda x: x['use_rights'].pop('evidence'))
    return rows


def validate_basis():
    basis = json.loads(BASIS_PATH.read_text())
    assert basis['fixed_commit'] == BASE
    upstream = read(basis['standards_preflight'])
    known_fields = {item['id'] for item in upstream['fields']}
    for profile in basis['profiles']:
        assert set(profile['field_mapping_refs']) <= known_fields
        source = read(profile['pinned_scope_case'])
        case_id = profile['pinned_scope_receipt_case_id']
        if 'metadata_cases' in source:
            assert any(row['id'] == case_id for row in source['metadata_cases'])
        else:
            assert case_id in source['cases']
    return basis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='validate an explicitly supplied safe metadata object locally')
    args = parser.parse_args()
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    if args.input:
        result = check(json.loads(args.input.read_text()), validator)
    else:
        basis = validate_basis()
        old = subprocess.check_output([sys.executable, '-B', SOURCE_AUDIT + 'verify.py'], cwd=ROOT)
        assert old == git('show', f'{BASE}:{SOURCE_AUDIT}verification.json')
        assert read('TASK_TRACKER.json')['gates']['G2'] == 'open'
        tests = fixture_tests(validator)
        result = {'task': '07.05', 'fixed_commit': BASE, 'recommendation': 'partial', 'g2': 'open',
                  'local_contract_version': basis['sidecar_version'], 'schema_sha256': sha256(SCHEMA_PATH.read_bytes()).hexdigest(),
                  'basis_sha256': sha256(BASIS_PATH.read_bytes()).hexdigest(),
                  'profiles': [item['schema_key'] for item in basis['profiles']], 'synthetic_cases': tests,
                  'synthetic_case_counts': dict(sorted(Counter(row['status'] for row in tests).items())),
                  'prior_07_03_replay_matches': True, 'prior_07_03_receipt_sha256': sha256(old).hexdigest(),
                  'production_schema_edits': 0, 'data_payloads_read': 0, 'formal_type_acceptances': 0}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
