"""Render a self-contained, offline Phase 03 explorer from reviewed project data."""
import argparse
import json
from collections import defaultdict, Counter
from hashlib import sha256
import subprocess
import unicodedata

from build import ROOT, REVIEW
from reconcile import read_json

EXPLORER = ROOT / '10_prototype/taxonomy_explorer'
HISTORY_PREVIEW = ROOT / '10_prototype/taxonomy_history_preview'
HISTORY_INDEX = ROOT / '02_taxonomy/science_review/historical_name_index_next/index.json'


def historical_names():
    """Display fixed historical names and retain candidate destinations as evidence."""
    index = read_json(HISTORY_INDEX)
    previous_path = '02_taxonomy/phase_03/review/definitions.json'
    raw = subprocess.check_output(['git', 'show', f'{index["fixed_commit"]}:{previous_path}'], cwd=ROOT)
    if sha256(raw).hexdigest() != index['fixed_source_sha256'][previous_path]:
        raise ValueError('Historical definition snapshot hash mismatch')
    previous = json.loads(raw)
    matches = []
    for entry in index['entries']:
        reference = entry['historical_name']
        if reference['path'] != previous_path:
            raise ValueError(f'Unexpected historical source {reference["path"]}')
        label = previous
        for part in reference['pointer'].lstrip('/').split('/'):
            label = label[int(part)] if isinstance(label, list) else label[part]
        token = ' '.join(unicodedata.normalize('NFKC', label).split())
        if sha256(token.casefold().encode()).hexdigest() != entry['normalized_sha256']:
            raise ValueError(f'Historical name changed for {entry["historical_node_id"]}')
        if entry['automatic_assignment'] or entry['accepted_synonym']:
            raise ValueError('The prototype expects unapproved history records')
        migration = entry['candidate_migration']
        matches.append(dict(label=label, node=entry['historical_node_id'], track=entry['track'],
                            targets=migration['target_ids'], name_reference=reference,
                            migration_reference=dict(path=migration['path'], pointer=migration['pointer'])))
    return dict(commit=index['fixed_commit'], previous_version=index['historical_version'],
                candidate_version=index['candidate_version'], entries=matches)


def add_history_panel(template):
    edits = (
        ('</style>', (HISTORY_PREVIEW / 'history.css').read_text() + '</style>'),
        ('</nav>', (HISTORY_PREVIEW / 'history-panel.html').read_text() + '</nav>'),
        ('function refresh() {', (HISTORY_PREVIEW / 'history.js').read_text() + '\nfunction refresh() {'),
        (' detail();\n}', ' detail();\n showHistory(nameKey($(\'search\').value));\n}'),
    )
    for anchor, replacement in edits:
        if template.count(anchor) != 1:
            raise ValueError(f'Unexpected Phase 03 explorer template anchor {anchor!r}')
        template = template.replace(anchor, replacement)
    return template


def main(history_preview=False):
    definitions=read_json(REVIEW/'definitions.json')['nodes']
    mappings=read_json(REVIEW/'crosswalk.json')['mappings']
    nodes={}
    children={}
    links=defaultdict(list)
    for d in definitions:
        key=d['node_id']
        nodes[key]=dict(id=key,track=d['scheme'],parent=d['parent_id'],path=d['path'],
                        zh=d['name_zh'],en=d['name_en'],definition=d['definition_original'],
                        include=d['candidate_inclusion'],exclude=d['candidate_exclusion'],
                        aliases=d['aliases'],status=d['semantic_definition_status'],issues=d['sibling_basis_issues'],
                        authority=[f'{a["endpoint"]} [{a["evidence_id"]}]' for a in d['authority']])
        if d['child_ids']:
            children[key]=d['child_ids']
    for r in mappings:
        a,e=r['a_node_id'],r['e_node_id']
        for src,dst,key in [(a,e,'proposed_a_to_e'),(e,a,'proposed_e_to_a')]:
            links[src].append(dict(other=dst,relation=r[key],reason=r['rationale']))
    data=dict(nodes=nodes,children=children,mappingIndex=links,count=Counter(d['track'] for d in nodes.values()))
    template=(EXPLORER/'template.html').read_text()
    output = EXPLORER / 'index.html'
    if history_preview:
        data['history'] = historical_names()
        template = add_history_panel(template)
        output = HISTORY_PREVIEW / 'index.html'
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    assert template.count('__EXPLORER_DATA__')==1
    output.write_text(template.replace('__EXPLORER_DATA__',payload))
    print('Wrote standalone explorer for',len(nodes),'nodes.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history-preview', action='store_true')
    main(parser.parse_args().history_preview)
