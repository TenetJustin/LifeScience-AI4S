"""Render a self-contained, offline Phase 03 explorer from reviewed project data."""
import json
from collections import defaultdict, Counter
from pathlib import Path

from build import ROOT, REVIEW
from reconcile import read_json

EXPLORER = ROOT / '10_prototype/taxonomy_explorer'


def main():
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
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    template=(EXPLORER/'template.html').read_text()
    assert template.count('__EXPLORER_DATA__')==1
    (EXPLORER/'index.html').write_text(template.replace('__EXPLORER_DATA__',payload))
    print('Wrote standalone explorer for',len(nodes),'nodes.')


if __name__=='__main__':
    main()
