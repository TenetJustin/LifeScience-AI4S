"""Audit versioned professional metadata field boundaries on fixed local evidence."""
from collections import Counter
from copy import deepcopy
from functools import cache
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

from jsonschema import Draft202012Validator


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = 'ba6d353547d67dd23fc73e53667c8ff580265b0b'
METADATA = '01_research/phase_07a/'
RESEARCH = METADATA + 'phase07a_v0.1.0/'
CANDIDATE = METADATA + 'm1/'
REGISTRY = RESEARCH + 'metadata_standards_registry.json'
INDEX = METADATA + 'evidence/source_index.json'
HL7 = '01_research/phase_05/specialist_batch2/evidence_receipts.json'
AUDIT = '11_validation/audit_reports/'
DICTIONARY = AUDIT + 'machine_dictionary_release_next/'
POPULATION = '02_taxonomy/science_review/g2_batch35/'
SCHEMAS = {'dataset': CANDIDATE + 'dataset.schema.json',
           **{key: RESEARCH + key + '.schema.json' for key in ('access_policy', 'relationship', 'scientific_entity', 'provenance')}}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def read(path):
    return json.loads(raw(path))


def at(document, label):
    for token in label.strip('/').split('/'):
        document = document[int(token)] if isinstance(document, list) else document[token]
    return document


def local_target(kind, pointer):
    schema = read(SCHEMAS[kind])
    target = at(schema, pointer)
    details = {'record': kind, 'schema_path': SCHEMAS[kind], 'schema_id': schema['$id'], 'pointer': pointer}
    for keyword in ('type', 'minItems', 'maxItems', 'enum', '$ref', 'format'):
        if keyword in target:
            details[keyword] = target[keyword]
    prefix, prop, name = pointer.rsplit('/', 2)
    if prop == 'properties':
        container = at(schema, prefix) if prefix else schema
        details['declared_required_in_immediate_object'] = name in container.get('required', [])
    return details


def official_standard_rows(plan):
    raw_standards = read(REGISTRY)['standards']
    standards = {row['id']: (i, row) for i, row in enumerate(raw_standards)}
    receipts = read(INDEX)['sources']
    clinical = read(HL7)
    clinical_sources = {source['source_id']: source for source in clinical['sources']}
    clinical_anchors = {anchor['id']: (index, anchor) for index, anchor in enumerate(clinical['anchors'])}
    for expected in plan['standards']:
        if expected['id'] != 'hl7-fhir-r4':
            assert standards[expected['id']][1]['applicable_version'] == expected['version']
    target_rows = []
    for field in plan['fields']:
        references = []
        if field['standard'] == 'hl7-fhir-r4':
            for anchor_id in field['anchor_ids']:
                index, anchor = clinical_anchors[anchor_id]
                source = clinical_sources[anchor['source_id']]
                assert source['status_code'] == 200 and source['edition'] == 'FHIR R4 4.0.1'
                assert anchor['nearby_text'] and re.fullmatch('[a-f0-9]{64}', source['sha256'])
                references.append({'receipt_path': HL7, 'anchor_pointer': f'/anchors/{index}',
                                   'official_url': source['url'], 'locator': anchor['locator'],
                                   'archived_response_sha256': source['sha256']})
        else:
            group, standard = standards[field['standard']]
            index, item = next((i, row) for i, row in enumerate(standard['field_definitions']) if row['field'] == field['external'])
            assert item['constraint'] == field['matched_external_obligation']
            ref_id = item['evidence']['source_id']
            evidence = next(row for row in standard['evidence'] if row['source_id'] == ref_id)
            registered = receipts[ref_id]['receipt']
            assert evidence['status'] == registered['status'] == 200
            assert evidence['url'] == registered['url'] and evidence['sha256'] == registered['sha256']
            assert re.fullmatch('[a-f0-9]{64}', evidence['sha256'])
            references.append({'receipt_path': REGISTRY, 'field_definition_pointer': f'/standards/{group}/field_definitions/{index}',
                               'evidence_id': ref_id, 'official_url': evidence['url'],
                               'locator': item['evidence']['locator'], 'archived_response_sha256': evidence['sha256']})
            if field['id'] == 'DWC-02':
                vocabulary = receipts['dwcstatus']['receipt']
                assert vocabulary['status'] == 200 and re.fullmatch('[a-f0-9]{64}', vocabulary['sha256'])
                references.append({'receipt_path': INDEX, 'source_id': 'dwcstatus', 'official_url': vocabulary['url'],
                                   'archived_response_sha256': vocabulary['sha256']})
        assert field['mapping'] in {'exact', 'partial', 'context'} and field['limit']
        target_rows.append({'id': field['id'], 'standard': field['standard'], 'match': field['mapping'],
                            'external_field': field['external'], 'external_obligation': field['matched_external_obligation'],
                            'local_targets': [local_target(kind, path) for kind, path in field['local']], 'references': references})
    fixed_dcat = read(AUDIT + 'scientific_entity_relationship_next/source_receipts.json')
    org_profile = next(row for row in fixed_dcat if row['id'] == 'dcat')
    assert org_profile['version'] == 'DCAT 3 Recommendation, 2024-08-22' and org_profile['status'] == 200
    assert org_profile['sha256'] == receipts['dcat']['receipt']['sha256']
    return target_rows


def citation_field_subset(item):
    """Require only the scoped DOI and year tested here, not full DataCite validation."""
    identifiers = item.get('identifiers', [])
    year = item.get('version', {}).get('publication_year')
    release_dois = [entry for entry in identifiers if entry['scheme'] == 'DOI' and entry['scope'] == 'version']
    return len(release_dois) == 1 and type(year) is int and 1 <= year <= 9999


def guard_scenarios():
    dataset = Draft202012Validator(read(SCHEMAS['dataset']))
    relationship = Draft202012Validator(read(SCHEMAS['relationship']))
    example = {'id': 'fixture-artifact', 'schema_version': '0.2.0-m1', 'title': 'Synthetic public statistics',
               'asset_kind': 'dataset', 'identifiers': [{'scheme': 'repository_key', 'value': 'fixture-eml-package',
                                                         'scope': 'record', 'authority': 'Fixture EML archive'}],
               'source': {'name': 'Synthetic archive', 'record_url': 'https://example.invalid/source', 'record_key': 'fixture-eml-package'},
               'research_context': {'observation_unit': 'care episode aggregate'}}
    registered = deepcopy(example)
    registered['identifiers'].append({'scheme': 'DOI', 'value': '10.99999/synthetic-release', 'scope': 'version', 'authority': 'Fixture DOI authority'})
    registered['version'] = {'publication_year': 2023}
    concept_only = deepcopy(registered)
    concept_only['identifiers'][-1]['scope'] = 'concept'
    year_missing = deepcopy(registered)
    year_missing.pop('version')
    denominator_unmapped = deepcopy(example)
    denominator_unmapped['research_context']['population_denominator'] = 500
    distribution_only = deepcopy(example)
    distribution_only['distributions'] = [{'key': 'fixture-html', 'kind': 'landing_page',
                                           'url': 'https://example.invalid/landing.html', 'scope': 'fixture catalogue only'}]
    event = {'id': 'fixture-summer-observation', 'schema_version': '0.1.0',
             'subject': {'record_type': 'scientific_entity', 'record_id': 'fixture-entity'},
             'predicate': 'observed_in', 'object': {'record_type': 'scientific_entity', 'record_id': 'fixture-survey'},
             'epistemic_type': 'field_observation', 'context': {'scope': 'fixture scope', 'method': 'fixture method',
                                                              'sampling_event_id': 'fixture-survey', 'occurrence_status': 'not_detected'}}
    no_event = deepcopy(event)
    no_event['context'].pop('sampling_event_id')
    wrong_spelling = deepcopy(event)
    wrong_spelling['context']['occurrence_status'] = 'notDetected'
    tests = {
        'same_resource_doi_and_publication_year_pass_only_tested_export_fields': dataset.is_valid(registered) and citation_field_subset(registered),
        'eml_package_key_is_not_a_doi': dataset.is_valid(example) and not citation_field_subset(example),
        'concept_doi_not_used_as_fixed_release_doi': dataset.is_valid(concept_only) and not citation_field_subset(concept_only),
        'schema_accepts_missing_year_but_datacite_export_subset_does_not': dataset.is_valid(year_missing) and not citation_field_subset(year_missing),
        'local_observation_unit_description_does_not_supply_denominator': dataset.is_valid(example) and not dataset.is_valid(denominator_unmapped),
        'valid_catalogue_landing_url_not_download_or_permission': dataset.is_valid(distribution_only) and all(row['kind'] != 'download' for row in distribution_only['distributions']) and 'access_policy_ids' not in distribution_only,
        'normalized_dwc_value_with_survey_passes_structure_only': relationship.is_valid(event),
        'missing_survey_rejects_non_detection': not relationship.is_valid(no_event),
        'darwin_camelcase_does_not_bypass_local_enum_mapping': not relationship.is_valid(wrong_spelling),
    }
    assert all(tests.values()), tests
    return tests


def output_units_recheck():
    historic = read(POPULATION + 'review.json')['metadata_cases']
    case_units = {row['id']: row['output_unit'] for row in historic}
    population_anchors = {'NHS_HES_INPATIENT_ACTIVITY_2023_24': 'episodes_not_unique_patients',
                          'NHIS_FAMILY_UNMET_COST_2013_2018': 'family_survey_response',
                          'ONS_AVOIDABLE_MORTALITY_2023': 'classified_causes_and_population_rates'}
    assert all(case_units[key] == val for key, val in population_anchors.items())
    return population_anchors


def replay_existing(directory):
    script, reference = directory + 'verify.py', directory + 'verification.json'
    source = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
    assert source == raw(reference)
    return {'path': script, 'reference': reference, 'stdout_sha256': sha256(source).hexdigest(), 'matched': True}


def main():
    plan = json.loads((HERE / 'field_matching.json').read_text())
    assert plan['fixed_commit'] == BASE and len(plan['standards']) == 5
    inherited_dependencies = (METADATA, POPULATION, DICTIONARY, '04_standards/m1/',
                              AUDIT + 'run_bindings_next/', AUDIT + 'run_bindings_integration_next/')
    assert not git('diff', '--name-only', BASE, '--', *inherited_dependencies)
    evidence_rows = official_standard_rows(plan)
    assert len({row['id'] for row in evidence_rows}) == len(evidence_rows)
    assert read('TASK_TRACKER.json')['gates']['G2'] == 'open'
    output = {'task': '07.03', 'fixed_commit': BASE, 'recommendation': 'partial', 'g2': 'open',
              'field_mapping_counts': dict(sorted(Counter(row['match'] for row in evidence_rows).items())),
              'standard_and_field_evidence': evidence_rows, 'synthetic_guard_tests': guard_scenarios(),
              'public_statistics_observation_units_seen_in_registered_sources': output_units_recheck(),
              'prior_offline_replays': [replay_existing(directory) for directory in (DICTIONARY, POPULATION)],
              'local_candidate_input_sha256': {key: sha256(raw(path)).hexdigest() for key, path in SCHEMAS.items()},
              'full_professional_exports_validated': 0, 'source_files_refetched': 0, 'data_payloads_read': 0}
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
