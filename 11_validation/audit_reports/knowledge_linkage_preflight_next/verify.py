"""Replay selected knowledge links using fixed local public metadata and synthetic tooling."""
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '96996f798fe87b2084173d50d47d2631647c6aa2'
AUDIT = '11_validation/audit_reports/'
CATALOGUE = '10_prototype/dataset_catalog/'
REVIEW_BASENAME = AUDIT + 'g2_asset_identity_batch'
REFERENCES = {'pangaea': REVIEW_BASENAME + '26/review.json', 'dopi': REVIEW_BASENAME + '22/review.json',
              'salish': REVIEW_BASENAME + '23/review.json', 'facts': AUDIT + 'fact_inference_review_next/fact_audit.json',
              'reference': '11_validation/asset_pilot_precheck_next/reference_review.json'}
LIVE_INPUTS = (CATALOGUE, '01_research/phase_07a/m1/', '01_research/phase_07a/phase07a_v0.1.0/',
               *(AUDIT + folder + '/' for folder in (
                   'g2_asset_identity_batch22', 'g2_asset_identity_batch23', 'g2_asset_identity_batch26',
                   'fact_inference_review_next', 'scientific_entity_relationship_next', 'metadata_entity_relations_next',
                   'run_bindings_integration_next', 'run_bindings_next',
               )))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def read(path):
    return json.loads(raw(path))


def pointer(record, name):
    for part in name.strip('/').split('/'):
        record = record[int(part)] if isinstance(record, list) else record[part]
    return record


def source_receipt(batch, key):
    path = f'{REVIEW_BASENAME}{batch}/source_receipts.json'
    i, receipt = next((i, item) for i, item in enumerate(read(path)['sources']) if item['id'] == key)
    assert receipt['status'] == 200 and receipt['method'] == 'GET'
    digest = receipt.get('metadata_sha256') or receipt.get('metadata_response_sha256')
    assert re.fullmatch('[a-f0-9]{64}', digest)
    reference = {'receipt_path': path, 'receipt_id': key, 'pointer': f'/sources/{i}',
                 'url': receipt['url'], 'metadata_sha256': digest}
    return receipt, reference


def declared_edges(cases):
    results = []
    for row in cases:
        receipt, reference = source_receipt(row['batch'], row['receipt'])
        observed = receipt['observed']
        assert observed['doi'] == row['subject']
        subject_category = observed['types']['resourceTypeGeneral']
        assert subject_category == ('Collection' if row['subject_type'] == 'collection' else 'Dataset')
        matches = [(j, relation) for j, relation in enumerate(observed[row['observed_field']])
                   if relation['relationType'] == row['predicate'] and relation['relatedIdentifier'] == row['object']]
        assert len(matches) == 1, row['id']
        j, relation = matches[0]
        assert relation['relatedIdentifierType'] == ('URL' if row['object_type'] == 'source_distribution_locator' else 'DOI')
        result = {field: row[field] for field in ('id', 'subject', 'subject_type', 'predicate', 'object', 'object_type')}
        result['scope'] = 'declaration_in_release_metadata'
        reference['pointer'] += f"/observed/{row['observed_field']}/{j}"
        result['evidence'] = reference
        results.append(result)
    return results


def documentary_claims(cases):
    results = []
    for row in cases:
        receipt, reference = source_receipt(row['batch'], row['receipt'])
        observed = {key: pointer(receipt, key) for key in row['checks']}
        assert observed == row['checks'], row['id']
        results.append({**{field: row[field] for field in ('id', 'assertion_type', 'subject', 'predicate', 'object', 'limit')},
                        'prior_metadata_evidence': reference, 'claim_fields_within_receipt': observed})
    return results


def unknown_questions(cases):
    outcomes = []
    for row in cases:
        checks = []
        for expected in row['checks']:
            source = REFERENCES[expected['file']]
            value = pointer(read(source), expected['pointer'])
            assert value == expected['value'], (row['id'], expected['pointer'])
            checks.append({'path': source, 'pointer': expected['pointer'], 'value': value})
        outcomes.append({'id': row['id'], 'state': row['expected'], 'checks': checks,
                         'inferred_missing_edges': 0, 'permission_granted': False})
    return outcomes


def lookup_guard(edges):
    by_key = {(row['subject'], row['predicate'], row['object']): row['id'] for row in edges}
    assert len(by_key) == len(edges)
    counts = '10.1594/pangaea.898389'
    collection = '10.1594/pangaea.898616'
    dating = '10.1594/pangaea.909360'
    paper = '10.5194/essd-12-119-2020'
    tests = [
        ('explicit_membership', (counts, 'IsPartOf', collection), 'KGR-01'),
        ('same_predicate_reversed', (collection, 'IsPartOf', counts), None),
        ('do_not_promote_counts_to_dating', (counts, 'same_observation_as', dating), None),
        ('do_not_infer_direct_supplement_by_chaining', (counts, 'IsSupplementTo', paper), None),
        ('historical_release_specific', ('10.5281/zenodo.15224385', 'IsMetadataFor', '10.1002/ecy.3801'), 'KGR-04'),
        ('later_release_distinct', ('10.5281/zenodo.22876365', 'IsMetadataFor', '10.1002/ecy.3801'), 'KGR-05'),
        ('temperature_similarity_not_provenance', ('10.5281/zenodo.14537845', 'IsDerivedFrom', '10.25921/re9p-pt57'), None),
    ]
    results = {}
    for case, key, expected in tests:
        assert by_key.get(key) == expected, case
        results[case] = {'edge_id': expected, 'state': 'documented' if expected else 'not_supported_by_this_index'}
    return results


def prior_replays():
    ids = ('22', '23', '26')
    folders = [REVIEW_BASENAME + batch + '/' for batch in ids]
    specs = [(folder + 'verify.py', folder + 'verification.json') for folder in folders]
    specs.extend([(AUDIT + 'fact_inference_review_next/verify.py', AUDIT + 'fact_inference_review_next/verification.json'),
                  (AUDIT + 'scientific_entity_relationship_next/verify.py', AUDIT + 'scientific_entity_relationship_next/verification.json'),
                  (AUDIT + 'metadata_entity_relations_next/verify_revision.py', AUDIT + 'metadata_entity_relations_next/verification_revision.json'),
                  (AUDIT + 'run_bindings_integration_next/verify.py', AUDIT + 'run_bindings_integration_next/verification.json')])
    output = []
    for script, receipt in specs:
        assert (ROOT / script).read_bytes() == raw(script) and (ROOT / receipt).read_bytes() == raw(receipt), script
        observed = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
        assert observed == raw(receipt), script
        output.append({'script': script, 'matched_receipt': receipt, 'sha256': sha256(observed).hexdigest()})
    return output


def main():
    assert not git('diff', '--name-only', BASE, '--', *LIVE_INPUTS), 'inherited executable inputs differ from baseline'
    cases = json.loads((HERE / 'queries.json').read_text())
    assert cases['fixed_commit'] == BASE
    edges = declared_edges(cases['relations'])
    unknowns = unknown_questions(cases['negative_or_unknown_questions'])
    tests = lookup_guard(edges)
    synthetic = json.loads(subprocess.check_output(['node', str(HERE / 'catalog_check.mjs')], cwd=ROOT))
    assert synthetic['synthetic_snapshot'] and synthetic['external_requests'] == 0
    gates = read('TASK_TRACKER.json')['gates']
    assert gates['G3'] == gates['G4'] == 'open'
    result = {'task': '14.19', 'fixed_commit': BASE, 'recommendation': 'partial', 'g3': gates['G3'], 'g4': gates['G4'],
              'pinned_input_sha256': {path: sha256(raw(path)).hexdigest() for path in (*REFERENCES.values(),
                                      CATALOGUE + 'catalog-core.mjs', CATALOGUE + 'catalog.fixture.json')},
              'public_registry_edges': edges, 'documentary_claims': documentary_claims(cases['documentary_claims']),
              'unknown_or_rejected_questions': unknowns,
              'unknown_question_counts': dict(sorted(Counter(row['state'] for row in unknowns).items())),
              'read_only_exact_edge_lookup_checks': tests, 'local_catalogue_synthetic_checks': synthetic,
              'inherited_offline_replays': prior_replays(),
              'formal_assertions_published': 0, 'real_user_sessions': 0, 'research_payload_fetches': 0,
              'real_authorizations_changed': 0, 'formal_task_completion_rate': None,
              'formal_evidence_support_rate': None, 'formal_kg_verdict': 'not_run_no_frozen_authorized_real_kg_benchmark'}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
