"""Resolve and replay the internal machine-readable release candidate from Git."""
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import io
import json
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = 'a364f96041fac73aa6243c76449e7aaca91ff4a3'
TAX = '02_taxonomy/'
ORIG = TAX + 'phase_03/baseline/'
REVIEW = TAX + 'phase_03/review/'
M1 = TAX + 'm1/'
METADATA = '01_research/phase_07a/'
R07 = METADATA + 'phase07a_v0.1.0/'
M07 = METADATA + 'm1/'
AUDIT = '11_validation/audit_reports/'
DICTIONARY = AUDIT + 'machine_dictionary_release_next/'
TOPOLOGY = AUDIT + 'taxonomy_topology_audit_next/'
HANDOFF = '07_evidence/phase_03/gpt_v1.0/'
FORMAL = '04_standards/m1/formal_classification_registry.json'
DIALECT = 'https://json-schema.org/draft/2020-12/schema'
SCHEMA_KINDS = ('dataset', 'scientific_entity', 'relationship', 'access_policy', 'provenance', 'evidence')
PROFILES = {
    'phase03_gpt_v1': {'version': '1.0', 'status': 'historical_reconstructed_research_baseline'},
    'phase03_codex_review': {'version': 'codex-review-1', 'status': 'historical_independent_research_review'},
    'm1_taxonomy': {'version': 'm1-draft.1', 'status': 'research_candidate'},
    'phase07a_research': {'version': '0.1.0', 'status': 'preserved_research_contract',
                         'historical_archive_edition': '1.0.0', 'public_repository_edition': '1.0.1-public'},
    'm1_metadata': {'version': '0.2.0-m1', 'status': 'dataset_candidate_with_0.1.0_companions'},
    'optional_run_binding': {'version': '0.1.0-draft', 'status': 'optional_research_sidecar'},
}
# Each row describes a local artifact. Entry IDs remain separate from project classification identifiers.
INPUTS = (
    ('phase03_gpt_v1', 'a_imported_tree', ORIG + 'taxonomy_a.json', 'nodes'),
    ('phase03_gpt_v1', 'e_imported_tree', ORIG + 'taxonomy_e.json', 'nodes'),
    ('phase03_gpt_v1', 'imported_crosswalk', ORIG + 'crosswalk.json', 'mappings'),
    ('phase03_gpt_v1', 'a_handoff_nodes', HANDOFF + 'taxonomy_a_nodes.json', '$'),
    ('phase03_gpt_v1', 'e_handoff_nodes', HANDOFF + 'taxonomy_e_nodes.json', '$'),
    ('phase03_gpt_v1', 'handoff_crosswalk', HANDOFF + 'a_to_e_crosswalk.json', '$'),
    ('phase03_codex_review', 'node_definitions', REVIEW + 'definitions.json', 'nodes'),
    ('phase03_codex_review', 'reviewed_crosswalk', REVIEW + 'crosswalk.json', 'mappings'),
    ('phase03_codex_review', 'reviewed_authority_mappings', REVIEW + 'authority_mapping.json', 'mappings'),
    ('m1_taxonomy', 'candidate_tree_both_tracks', M1 + 'candidate_nodes.json', 'nodes'),
    ('m1_taxonomy', 'historic_path_migration_candidates', M1 + 'node_history.json', 'historical_paths'),
    ('m1_taxonomy', 'candidate_crosswalk', M1 + 'crosswalk.json', 'mappings'),
    ('m1_taxonomy', 'candidate_crosswalk_a_to_e', M1 + 'a_to_e.csv', None),
    ('m1_taxonomy', 'candidate_crosswalk_e_to_a', M1 + 'e_to_a.csv', None),
    ('m1_taxonomy', 'candidate_authority_mappings', M1 + 'authority_audit.json', 'mappings'),
    *(("phase07a_research", f'{kind}_schema', R07 + f'{kind}.schema.json', None) for kind in SCHEMA_KINDS),
    ('phase07a_research', 'original_machine_dictionary', R07 + 'common_metadata_dictionary.json', 'fields'),
    ('phase07a_research', 'field_standard_crosswalk', R07 + 'standard_field_mapping.csv', None),
    ('phase07a_research', 'archive_and_publication_provenance', METADATA + 'history/archive_provenance.json', None),
    ('m1_metadata', 'metadata_version_register', M07 + 'metadata-version.json', None),
    ('m1_metadata', 'candidate_dataset_schema', M07 + 'dataset.schema.json', None),
    ('m1_metadata', 'candidate_dictionary_overlay', M07 + 'field_dictionary_update/classification_field_dictionary.json', 'fields'),
    ('m1_metadata', 'formal_registry_contract', M07 + 'formal_classification_registry.schema.json', None),
    ('m1_metadata', 'empty_registry_publication_state', FORMAL, 'publications'),
    ('optional_run_binding', 'optional_binding_schema', AUDIT + 'run_bindings_next/run_bindings.schema.json', None),
    ('optional_run_binding', 'optional_binding_independent_catalog_schema', M07 + 'run_binding_catalog.schema.json', None),
)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


def pairs_without_duplicates(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON keys')
    return result


@cache
def parse(path):
    return json.loads(raw(path).decode('utf-8-sig'), object_pairs_hook=pairs_without_duplicates)


def fingerprint(path):
    payload = raw(path)
    assert (ROOT / path).read_bytes() == payload, path
    return {'bytes': len(payload), 'sha256': sha256(payload).hexdigest()}


def inspect(profile, identifier, path, count_key):
    record = {'profile': profile, 'id': identifier, 'path': path, **fingerprint(path)}
    if path.endswith('.csv'):
        values = csv.reader(io.StringIO(raw(path).decode('utf-8-sig'), newline=''), strict=True)
        headings = next(values)
        assert headings and len(set(headings)) == len(headings) and all(headings), path
        count = 0
        for row in values:
            assert len(row) == len(headings), (path, count + 1)
            count += 1
        return {**record, 'format': 'csv', 'rows': count, 'columns': len(headings), 'readability': 'parsed_all_rows'}
    payload = parse(path)
    assert isinstance(payload, (dict, list)) and payload, path
    record.update(format='json', readability='parsed')
    if count_key is not None:
        selected = payload if count_key == '$' else payload[count_key]
        assert isinstance(selected, list), path
        record['array_pointer'] = '' if count_key == '$' else '/' + count_key
        record['rows'] = len(selected)
    if path.endswith('.schema.json'):
        assert isinstance(payload, dict) and payload['$schema'] == DIALECT, path
        record.update(schema_dialect=payload['$schema'], schema_id=payload.get('$id'))
        if profile == 'phase07a_research':
            assert '/0.1.0/' in record['schema_id'], path
    return record


def check_versions():
    for track in 'ae':
        imported = parse(ORIG + f'taxonomy_{track}.json')
        assert imported['research_version'] == '1.0'
        assert imported['nodes'] == parse(HANDOFF + f'taxonomy_{track}_nodes.json')
    assert parse(ORIG + 'crosswalk.json')['mappings'] == parse(HANDOFF + 'a_to_e_crosswalk.json')
    assert parse(REVIEW + 'definitions.json')['version'] == PROFILES['phase03_codex_review']['version']
    assert parse(REVIEW + 'crosswalk.json')['version'] == PROFILES['phase03_codex_review']['version']
    assert parse(M1 + 'candidate_nodes.json')['version'] == parse(M1 + 'node_history.json')['to_version'] == PROFILES['m1_taxonomy']['version']
    assert parse(M1 + 'crosswalk.json')['version'] == PROFILES['m1_taxonomy']['version']
    assert parse(M1 + 'node_history.json')['formal_migration'] is False
    base = PROFILES['phase07a_research']
    candidate = PROFILES['m1_metadata']
    editions = parse(M07 + 'metadata-version.json')
    provenance = parse(METADATA + 'history/archive_provenance.json')
    assert editions['original_study'] == provenance['original_research_version'] == base['version']
    assert editions['historical_archive'] == provenance['historical_archive_version'] == base['historical_archive_edition']
    assert editions['public_repository_edition'] == provenance['public_repository_edition'] == base['public_repository_edition']
    assert editions['candidate_dataset_schema'] == candidate['version'] and editions['release_status'] == 'research_candidate'
    assert editions['unchanged_companion_record_schema'] == base['version']
    assert parse(R07 + 'common_metadata_dictionary.json')['dictionary_version'] == base['version']
    assert parse(M07 + 'field_dictionary_update/classification_field_dictionary.json')['dictionary_version'] == candidate['version']
    candidate_schema = parse(M07 + 'dataset.schema.json')
    assert '/0.2.0-m1/' in candidate_schema['$id']
    fields = candidate_schema['properties']
    assert set(fields['classification']['properties']) == {'A', 'E'}
    assert all(fields[name]['type'] == 'array' for name in ('classification_candidates', 'classification_history', 'classification_references'))
    registry = parse(FORMAL)
    assert not registry['publications']
    assert parse('TASK_TRACKER.json')['gates']['G2'] == 'open'
    return {'track_historical_import_matches_handoff': True, 'm1_candidate_tree_version': PROFILES['m1_taxonomy']['version'],
            'phase07a_editions': editions, 'registry_contract_version': registry['registry_version'],
            'formal_registry_publications': len(registry['publications']), 'formal_migration': False, 'g2': 'open'}


def make_index():
    entries = [inspect(*item) for item in INPUTS]
    assert len({item['id'] for item in entries}) == len({item['path'] for item in entries}) == len(entries)
    return {'index_version': 1, 'task': '16.09', 'fixed_commit': BASE,
            'scope': 'internal existing research bytes; verify local paths, structure and version identity',
            'paths_relative_to': 'repository_root', 'reference_method': 'Git commit and repository-relative path',
            'profiles': PROFILES, 'artifacts': entries, 'version_state': check_versions(),
            'm1_core_schema_sources': {'dataset': M07 + 'dataset.schema.json',
                                       **{kind: R07 + f'{kind}.schema.json' for kind in SCHEMA_KINDS[1:]}},
            'effective_m1_dictionary_builder': {'script': DICTIONARY + 'verify.py', 'option': '--effective-dictionary',
                                                'materialization': 'stdout_only; do not replace source dictionary'},
            'recommended_task_state': 'partial'}


def replay(script, receipt):
    fingerprint(script)
    fingerprint(receipt)
    observed = subprocess.check_output([sys.executable, '-B', script], cwd=ROOT)
    assert observed == raw(receipt), receipt
    return {'command_path': script, 'recorded_output_path': receipt,
            'matches_committed_receipt': True, 'stdout_sha256': sha256(observed).hexdigest()}, json.loads(observed)


def validate_index(index):
    assert index == json.loads((HERE / 'index.json').read_text()), 'index differs from fixed and readable Git inputs'
    # Existing repo replays read tracked siblings, so do not run them against modified tracked inputs.
    local_depends = ('02_taxonomy/phase_03', M1, METADATA, '04_standards/m1', TOPOLOGY, DICTIONARY,
                     AUDIT + 'run_bindings_next', AUDIT + 'run_bindings_integration_next')
    assert not git('diff', '--name-only', BASE, '--', *local_depends), 'existing replay dependencies differ from the fixed commit'
    topology_run, topology = replay(TOPOLOGY + 'verify.py', TOPOLOGY + 'verification.json')
    dictionary_run, dictionary = replay(DICTIONARY + 'verify.py', DICTIONARY + 'verification.json')
    effective = subprocess.check_output([sys.executable, '-B', DICTIONARY + 'verify.py', '--effective-dictionary'], cwd=ROOT)
    assert sha256(effective).hexdigest() == dictionary['effective_dictionary_sha256']
    active = json.loads(effective)
    assert len(active['fields']) == dictionary['dictionary_contracts']['0.2.0-m1']['paths']
    assert active['schema_versions_by_record_type'] == {'dataset': '0.2.0-m1', **{kind: '0.1.0' for kind in SCHEMA_KINDS[1:]}}
    return {'task': '16.09', 'fixed_commit': BASE, 'status': 'partial',
            'artifact_count': len(index['artifacts']), 'counts_by_profile': dict(Counter(r['profile'] for r in index['artifacts'])),
            'counts_by_format': dict(Counter(r['format'] for r in index['artifacts'])),
            'replayed': [topology_run, dictionary_run],
            'tree_results': {key: {field: row[field] for field in ('nodes', 'leaves', 'edges')} for key, row in topology['snapshots'].items()},
            'topology_negative_cases': len(topology['synthetic_rejections']), 'history_linkage': topology['history_linkage'],
            'schema_checks': {key: dictionary[key] for key in ('schema_documents', 'schema_reference_occurrences', 'historical_cases',
                              'm1_inherited_cases', 'm1_classification_cases', 'run_binding_draft_cases', 'optional_run_binding_cases')},
            'original_and_effective_field_paths': [dictionary['dictionary_contracts']['0.1.0']['paths'], len(active['fields'])],
            'effective_dictionary_sha256': sha256(effective).hexdigest(),
            'formal_release_state': index['version_state'], 'runtime': 'local Git and Python; catalog references resolved offline',
            'pending': ['G2 scientific acceptance', 'formal classification release and Phase 06 registration',
                        'formal metadata schema edition and compatibility with approved classification', 'final Phase 16 package validation']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--emit-index', action='store_true', help='emit the index from the fixed Git blobs')
    args = parser.parse_args()
    index = make_index()
    print(json.dumps(index if args.emit_index else validate_index(index), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
