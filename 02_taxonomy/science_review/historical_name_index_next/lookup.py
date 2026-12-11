import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '6a01d284fbcc287932370aaa5b96f341f60da774'
PREVIOUS = '02_taxonomy/phase_03/review/definitions.json'
CURRENT = '02_taxonomy/m1/candidate_nodes.json'
MIGRATION = '02_taxonomy/m1/node_history.json'
AUDIT = '11_validation/audit_reports/taxonomy_alias_acceptance_next/history_name_lineage.json'


def fixed(path):
    data = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
    return json.loads(data), sha256(data).hexdigest()


def key(label):
    value = ' '.join(unicodedata.normalize('NFKC', label).split()).casefold()
    return sha256(value.encode('utf-8')).hexdigest()


def read_pointer(document, pointer):
    for part in pointer.strip('/').split('/'):
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def build():
    files = {path: fixed(path) for path in (PREVIOUS, CURRENT, MIGRATION, AUDIT)}
    previous, current, history, audit = (files[path][0] for path in (PREVIOUS, CURRENT, MIGRATION, AUDIT))
    old_nodes = {node['node_id']: (index, node) for index, node in enumerate(previous['nodes'])}
    current_ids = {node['node_id'] for node in current['nodes']}
    routes = {row['old_node_id']: (index, row) for index, row in enumerate(history['historical_paths'])}
    assert set(routes) == set(old_nodes) and not history['formal_migration']
    entries = {}

    def include(owner, language, pointer, reason, provenance=None):
        old_index, old_node = old_nodes[owner]
        assert pointer.startswith(f'/nodes/{old_index}/')
        label = read_pointer(previous, pointer)
        assert label.strip()
        route_index, route = routes[owner]
        targets = [target['node_id'] for target in route['targets']]
        assert targets and set(targets) <= current_ids
        if pointer not in entries:
            entries[pointer] = {
                'normalized_sha256': key(label), 'historical_node_id': owner, 'track': old_node['scheme'],
                'language': language, 'historical_name': {'path': PREVIOUS, 'pointer': pointer},
                'candidate_migration': {'path': MIGRATION, 'pointer': f'/historical_paths/{route_index}',
                                        'action': route['action'], 'target_ids': targets},
                'lookup_reasons': [], 'semantic_relation_state': 'pending',
                'accepted_synonym': False, 'automatic_assignment': False,
            }
        entries[pointer]['lookup_reasons'].append(reason)
        if provenance:
            entries[pointer]['original_label_provenance'] = provenance

    for row in audit['renamed_retained_ids']:
        for language, sources in row['name_pointers'].items():
            old_name = read_pointer(previous, sources['old_name_pointer'])
            current_name = read_pointer(current, sources['new_name_pointer'])
            same_spelling = key(old_name) == key(current_name)
            assert old_name != current_name and same_spelling == sources['normalization_only_change']
            include(row['node_id'], language, sources['old_name_pointer'],
                    'normalization_variant' if same_spelling else 'historical_preferred_name')

    for row in audit['existing_alias_occurrences']:
        reference = row['alias_storage']
        original_path = row['original_label_path']
        if original_path not in files:
            files[original_path] = fixed(original_path)
        original = read_pointer(files[original_path][0], row['original_label_pointer'])
        assert reference['path'] == PREVIOUS and original == read_pointer(previous, reference['pointer'])
        assert key(original) == row['normalized_label_sha256']
        include(row['owner'], row['lang_from_bilingual_source_field'], reference['pointer'], 'recorded_historical_alias',
                {'path': original_path,'pointer': row['original_label_pointer'], 'evidence_id': row['original_evidence_id']})

    multi_target = []
    for owner, (index, old_node) in old_nodes.items():
        targets = routes[owner][1]['targets']
        if len(targets) > 1:
            multi_target.append(owner)
            reason = 'multiple_migration_candidates'
        elif owner not in current_ids:
            reason = 'retired_path_name'
        else:
            continue
        for language in ('zh', 'en'):
            if old_node[f'name_{language}']:
                include(owner, language, f'/nodes/{index}/name_{language}', reason)

    assert len(multi_target) == audit['multi_destination_historical_paths']
    return {
        'fixed_commit': BASELINE, 'historical_version': history['from_version'], 'candidate_version': current['version'],
        'fixed_source_sha256': {path: digest for path, (_, digest) in files.items()},
        'entries': sorted(entries.values(), key=lambda row: (row['track'], row['historical_node_id'],
                                                             row['language'], row['historical_name']['pointer'])),
        'multi_target_source_ids': sorted(multi_target),
        'candidate_nodes_without_alias_field': [node['node_id'] for node in current['nodes'] if 'aliases' not in node],
        'formal_migration': False,
    }


def lookup(index, current, term, track=None):
    digest = key(term)
    found = [row for row in index['entries'] if row['normalized_sha256'] == digest and track in (None, row['track'])]
    current_matches = [
        {'node_id': node['node_id'], 'track': node['scheme'], 'language': lang,
         'preferred_name': {'path': CURRENT, 'pointer': f'/nodes/{i}/name_{lang}'}}
        for i, node in enumerate(current['nodes']) for lang in ('zh', 'en')
        if track in (None, node['scheme']) and key(node[f'name_{lang}']) == digest
    ]
    return {'fixed_commit': index['fixed_commit'], 'input': term, 'track_filter': track,
            'historical_version': index['historical_version'], 'candidate_version': index['candidate_version'],
            'historical_entries': found, 'current_preferred_matches': current_matches,
            'formal_mapping': False}


def verify(index):
    previous, _ = fixed(PREVIOUS)
    current, _ = fixed(CURRENT)
    assert key('　Ｔaxonomy   AND Systematics ') == key('taxonomy and systematics')
    counts = Counter(reason for entry in index['entries'] for reason in entry['lookup_reasons'])
    assert (counts['historical_preferred_name'], counts['normalization_variant']) == (30, 1)
    assert len(index['candidate_nodes_without_alias_field']) == 4
    assert len(index['multi_target_source_ids']) == 8
    assert counts['recorded_historical_alias'] == 4
    for item in index['entries']:
        term = read_pointer(previous, item['historical_name']['pointer'])
        assert item in lookup(index, current, term, item['track'])['historical_entries']
        assert item['automatic_assignment'] is False and item['accepted_synonym'] is False
        assert item['semantic_relation_state'] == 'pending'
        if 'multiple_migration_candidates' in item['lookup_reasons']:
            assert len(item['candidate_migration']['target_ids']) > 1
    alias_entries = [entry for entry in index['entries'] if 'recorded_historical_alias' in entry['lookup_reasons']]
    groups = defaultdict(set)
    for entry in alias_entries:
        term = read_pointer(previous, entry['historical_name']['pointer'])
        groups[entry['normalized_sha256']].update(row['track'] for row in lookup(index, current, term)['historical_entries'])
    assert list(groups.values()) == [{'A', 'E'}, {'A', 'E'}]
    assert not lookup(index, current, 'unrecorded-history-fixture-23971')['historical_entries']
    return {'fixed_commit': BASELINE, 'task': '03.08', 'historical_names_queryable': len(index['entries']),
            'lookup_reasons': dict(sorted(counts.items())), 'dual_track_alias_queries_preserved': len(groups),
            'multi_target_path_matches_preserved': len(index['multi_target_source_ids']),
            'candidate_nodes_missing_alias_field': len(index['candidate_nodes_without_alias_field']),
            'formal_synonyms_added': 0, 'formal_migration': False, 'g2': 'open'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument('--build', action='store_true')
    command.add_argument('--verify', action='store_true')
    command.add_argument('--term')
    parser.add_argument('--track', choices=('A', 'E'))
    args = parser.parse_args()
    if args.build:
        result = build()
    elif args.verify:
        result = verify(build())
    else:
        index = json.loads((HERE / 'index.json').read_text(encoding='utf-8'))
        result = lookup(index, fixed(CURRENT)[0], args.term, args.track)
    print(json.dumps(result, ensure_ascii=False, indent=2))
