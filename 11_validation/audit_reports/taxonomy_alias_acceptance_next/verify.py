"""Audit the existing taxonomy labels and lineage without treating name matches as equivalence."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '7a1759e7131953540e0ce4be7e1f23078ebbac43'
REVIEW = '02_taxonomy/phase_03/review/definitions.json'
M1 = '02_taxonomy/m1/candidate_nodes.json'
HISTORY = '02_taxonomy/m1/node_history.json'
CROSSWALK = '02_taxonomy/m1/crosswalk.json'
AUTHORITY = '02_taxonomy/m1/authority_audit.json'
HANDOFF_REGISTRY = '07_evidence/phase_03/registry.json'
HANDOFF = '07_evidence/phase_03/gpt_v1.0/'
PHASE03_EVIDENCE_IDS = ('P03-A-NODES-JSON', 'P03-E-NODES-JSON', 'P03-REVISION-10')
EXPLORER = '10_prototype/taxonomy_explorer/index.html'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


@cache
def parse(path):
    return json.loads(raw(path))


def digest(binary):
    return sha256(binary).hexdigest()


def norm(term):
    assert isinstance(term, str) and term.strip()
    return ' '.join(unicodedata.normalize('NFKC', term).casefold().split())


def node_index(rows):
    indexed = {row['node_id']: (count, row) for count, row in enumerate(rows)}
    assert len(indexed) == len(rows)
    assert all(row['scheme'] == key[0] for key, (_, row) in indexed.items())
    return indexed


def owners(rows, fields=('name_zh', 'name_en')):
    result = defaultdict(set)
    for row in rows:
        for field in fields:
            values = row.get(field, [])
            for value in values if field == 'aliases' else [values]:
                result[norm(value)].add(row['node_id'])
    return result


def cross_track_groups(lexical):
    return sum(len({key[0] for key in group}) > 1 for group in lexical.values())


def same_track_groups(lexical):
    conflicts = []
    for group in lexical.values():
        for track in 'AE':
            on_track = sorted(key for key in group if key.startswith(track))
            if len(on_track) > 1:
                conflicts.append(on_track)
    return conflicts


def classify_registry_version(path):
    data = parse(path)
    rows = data['nodes']
    present = [row for row in rows if 'aliases' in row]
    assert all(isinstance(row['aliases'], list) and len(row['aliases']) == len(set(row['aliases'])) for row in present)
    canonical = owners(rows)
    alternatives = owners(rows, ('aliases',))
    return {'path': path, 'sha256': digest(raw(path)), 'version': data['version'],
            'nodes_by_track': dict(sorted(Counter(row['scheme'] for row in rows).items())),
            'aliases_field_present': len(present), 'alias_owners': sorted(row['node_id'] for row in present if row['aliases']),
            'alias_rows': sum(len(row['aliases']) for row in present),
            'alias_field_missing': sorted(row['node_id'] for row in rows if 'aliases' not in row),
            'unique_alias_forms': len(alternatives), 'cross_track_alias_forms': cross_track_groups(alternatives),
            'alias_forms_also_preferred_by_different_node': sum(bool(canonical.get(name, set()) - keys) for name, keys in alternatives.items()),
            'same_track_alias_conflict_ids': same_track_groups(alternatives),
            'canonical_collisions_per_language': {lang: {'cross_track_forms': cross_track_groups(labels),
                                                       'same_track_id_groups': same_track_groups(labels)}
                                                 for lang in ('zh', 'en') if (labels := owners(rows, (f'name_{lang}',)))}}


def verify_handoff_references():
    by_id = {entry['id']: entry for entry in parse(HANDOFF_REGISTRY)['evidence']}
    verified = []
    for key in PHASE03_EVIDENCE_IDS:
        entry = by_id[key]
        actual = raw(entry['path'])
        assert len(actual) == entry['stored_bytes'] and digest(actual) == entry['stored_sha256'], key
        verified.append({'id': key, 'path': entry['path'], 'locator': entry['locator'], 'sha256': digest(actual)})
    return verified


def make_lineage(old_nodes, current):
    originals = {key: (path, pos, original) for track in 'AE' for path in [HANDOFF + f'taxonomy_{track.lower()}_nodes.json']
                 for key, (pos, original) in node_index(parse(path)).items()}
    assert originals.keys() == old_nodes.keys()
    references = []
    for key, (index, row) in old_nodes.items():
        path, pos, old = originals[key]
        preferred = {old['name_zh'], old['name_en']}
        predicted = {f'original_name_{lang}': old[f'original_name_{lang}'] for lang in ('zh', 'en')
                     if old[f'original_name_{lang}'] and old[f'original_name_{lang}'] not in preferred}
        assert row['aliases'] == list(predicted.values()), key
        if not predicted:
            continue
        assert current[key][1]['aliases'] == row['aliases']
        for occurrence, (field, value) in enumerate(predicted.items()):
            language = field.removeprefix('original_name_')
            references.append({'owner': key, 'lang_from_bilingual_source_field': language,
                               'version': 'phase03-v1.0', 'relationship_evidenced': 'historical_name_form',
                               'formal_synonym_validation': 'pending', 'normalized_label_sha256': digest(norm(value).encode()),
                               'alias_storage': {'path': REVIEW, 'pointer': f'/nodes/{index}/aliases/{occurrence}'},
                               'original_evidence_id': f'P03-{key[0]}-NODES-JSON', 'original_label_path': path,
                               'original_label_pointer': f'/{pos}/{field}'})
    history = {row['old_node_id']: row for row in parse(HISTORY)['historical_paths']}
    assert history.keys() == old_nodes.keys() and parse(HISTORY)['formal_migration'] is False
    renamed = []
    for key in sorted(old_nodes.keys() & current.keys()):
        i, old = old_nodes[key]
        j, new = current[key]
        names = [lang for lang in ('zh', 'en') if old[f'name_{lang}'] != new[f'name_{lang}']]
        if not names:
            continue
        old_aliases = {norm(alias) for alias in new.get('aliases', [])}
        name_paths = {lang: {'old_name_pointer': f'/nodes/{i}/name_{lang}', 'new_name_pointer': f'/nodes/{j}/name_{lang}',
                             'old_form_indexed_in_current_aliases': norm(old[f'name_{lang}']) in old_aliases,
                             'normalization_only_change': norm(old[f'name_{lang}']) == norm(new[f'name_{lang}'])}
                      for lang in names}
        renamed.append({'node_id': key, 'old_label_file': REVIEW, 'current_label_file': M1, 'name_pointers': name_paths,
                        'old_node_path_action': history[key]['action'], 'lineage_type': 'historical_same_id_change_needs_semantic_review'})
    retired_ids = sorted(old_nodes.keys() - current.keys())
    moved = [{'source_node_id': key, 'action': history[key]['action'], 'target_ids': [t['node_id'] for t in history[key]['targets']],
              'semantic_role': 'research_path_migration_only'} for key in retired_ids]
    return {'fixed_commit': BASE, 'hypothesis_scope': 'No synonyms inferred from lexical equality or identifier continuity.',
            'existing_alias_occurrences': references, 'renamed_retained_ids': renamed, 'moved_or_retired_research_ids': moved,
            'historical_path_count': len(history), 'multi_destination_historical_paths': sum(len(row['targets']) > 1 for row in history.values()),
            'history_action_counts': dict(sorted(Counter(row['action'] for row in history.values()).items())),
            'formal_migration': False}


def ecology_samples(current):
    canonical = owners([row for _, row in current.values()])
    pair = {'A06.01', 'E02.01.01'}
    assert pair <= canonical[norm('Taxonomy and Systematics')]
    assert current['A06.01'][1]['name_zh'] != current['E02.01.01'][1]['name_zh']
    mapping = {(row['a_node_id'], row['e_node_id']): row for row in parse(CROSSWALK)['mappings']}
    assert ('A06.01', 'E02.01.01') not in mapping
    landscape = mapping['A06.04.04', 'E02.03.01.04']
    assert canonical[norm('Landscape and spatial ecology')] == {'A06.04.04', 'E02.03.01.04'}
    assert landscape['a_to_e'] == 'equivalent' and landscape['m1_disposition'] == 'phase03_conditional_carried'
    held = mapping['A05.02.03', 'E01.07.04.03']
    assert held['m1_disposition'] == 'hold' and held['a_to_e'] is None and held['e_to_a'] is None
    conflict_path = '02_taxonomy/phase_03/review/conflict_register.json'
    items = parse(conflict_path)['items']
    conflict_index, conflict = next((i, item) for i, item in enumerate(items) if item['issue_id'] == 'S04')
    assert {'A05.02.03', 'E01.07.04.03'} <= set(conflict['nodes'].split('|'))
    standards = [row for row in parse(AUTHORITY)['mappings'] if row['node_id'] == 'A06.04.04' and row['endpoint'] == 'ANZSRC-FOR:3103']
    assert len(standards) == 1 and standards[0]['source_label'] == 'Ecology' and standards[0]['relation'] == 'related'
    assert standards[0]['m1_source_check'] == 'source_fields_reproduced'
    entry = next(x for x in parse('07_evidence/evidence_registry.json')['evidence'] if x['id'] == standards[0]['authority_evidence_id'])
    return {'preferred_english_homograph': {'form': 'Taxonomy and Systematics', 'ids': sorted(pair),
                                           'crosswalk_row_present': False, 'decision': 'track_qualified_discovery_only'},
            'conditional_scope_example': {'form': 'Landscape and spatial ecology', 'ids': ['A06.04.04', 'E02.03.01.04'],
                                          'recorded_candidate_relation': landscape['a_to_e'], 'independent_mapping_scope': landscape['m1_disposition'],
                                          'scope_evidence': '02_taxonomy/science_review/g2_batch21/README.md'},
            'broader_authority_context': {'form': standards[0]['source_label'], 'authority_endpoint': standards[0]['endpoint'],
                                          'relation_recorded': standards[0]['relation'], 'source_location': standards[0]['source_locator'],
                                          'evidence_id': entry['id'], 'official_url': entry['source_url'], 'external_source_refetched': False},
            'historical_alias_collision': {'ids': ['A05.02.03', 'E01.07.04.03'], 'm1_disposition': held['m1_disposition'],
                                           'relation_assigned': False, 'scientific_conflict_path': conflict_path,
                                           'scientific_conflict_pointer': f'/items/{conflict_index}', 'issue_id': conflict['issue_id']}}


def validate_interactive_data(old):
    match = re.search(r'<script id="data" type="application/json">(.*?)</script>', raw(EXPLORER).decode(), flags=re.S)
    assert match
    entries = json.loads(match[1])['nodes']
    assert entries.keys() == old.keys()
    assert all(entry['track'] == row['scheme'] and entry['aliases'] == row['aliases'] and
               (entry['zh'], entry['en']) == (row['name_zh'], row['name_en']) for key, entry in entries.items() for _, row in [old[key]])
    return {'path': EXPLORER, 'embedded_rows': len(entries), 'alias_occurrences': sum(len(row['aliases']) for row in entries.values()),
            'source_preserved': True, 'scope': 'offline HTML data binding'}


def synthetic():
    mock = [{'node_id': 'A90', 'name_zh': '样点观测', 'name_en': 'Field survey', 'aliases': ['旧称 样点调查']},
            {'node_id': 'E90', 'name_zh': '调查方法', 'name_en': 'ＦＩＥＬＤ SURVEY', 'aliases': ['旧称　样点调查']}]
    aliases = owners(mock, ('aliases',))
    labels = owners(mock)
    assert labels[norm('  Field  SURVEY ')] == aliases[norm('旧称 样点调查')] == {'A90', 'E90'}
    assert labels.get(norm('A90')) is None
    return {'fullwidth_and_case_normalization': 'passed', 'same_lexeme_keeps_multiple_owners': 'passed',
            'old_code_not_a_lexical_label': 'passed'}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--lineage', action='store_true', help='emit scoped historical pointers and opaque lexical hashes')
    option = args.parse_args()
    old = node_index(parse(REVIEW)['nodes'])
    current = node_index(parse(M1)['nodes'])
    lineage = make_lineage(old, current)
    if option.lineage:
        result = lineage
    else:
        assert lineage == json.loads((HERE / 'history_name_lineage.json').read_text())
        changed_labels = [item for row in lineage['renamed_retained_ids'] for item in row['name_pointers'].values()]
        result = {'task': '03.08', 'fixed_commit': BASE, 'recommendation': 'partial', 'g2': 'open',
                  'snapshots': [classify_registry_version(path) for path in (REVIEW, M1)],
                  'source_receipts_checked': verify_handoff_references(),
                  'old_alias_rows_by_source_language': dict(sorted(Counter(row['lang_from_bilingual_source_field'] for row in lineage['existing_alias_occurrences']).items())),
                  'retained_ids_with_candidate_label_changes': len(lineage['renamed_retained_ids']),
                  'changed_label_occurrences': len(changed_labels),
                  'changed_label_occurrences_normalization_only': sum(item['normalization_only_change'] for item in changed_labels),
                  'changed_old_forms_indexed_as_current_aliases': sum(item['old_form_indexed_in_current_aliases'] for item in changed_labels),
                  'declared_term_level_accepted_synonym_evidence_in_alias_field': 0,
                  'sample_alias_role_checks': ecology_samples(current), 'explorer_data': validate_interactive_data(old),
                  'synthetic_checks': synthetic()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
