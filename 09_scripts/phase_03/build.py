"""Build and independently check the Phase 03 handoff and review views."""
import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from reconcile import ROOT, PHASE2, OUT as RECON, read_json, dump, write_csv

TAX = ROOT / '02_taxonomy/phase_03'
RAW = ROOT / '07_evidence/phase_03/gpt_v1.0'
BASELINE = TAX / 'baseline'
REVIEW = TAX / 'review'
AUDIT = ROOT / '11_validation/audit_reports/phase_03_integrity.json'
INVERSE = {
    'equivalent':'equivalent','broader_than':'narrower_than','narrower_than':'broader_than',
    'overlaps':'overlaps','related':'related',None:None,
}
NODE_EVIDENCE = {'A':'P03-A-NODES-JSON','E':'P03-E-NODES-JSON'}


def tab(path):
    separator = '\t' if path.suffix=='.tsv' else ','
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter=separator, strict=True))
    assert rows and all(None not in row and None not in row.values() for row in rows), path
    return rows


def indexed(rows, key):
    result = {r[key]:r for r in rows}
    assert len(result)==len(rows), key
    return result


def node_parent_tree(rows, scheme):
    children=defaultdict(list)
    root=f'{scheme}-ROOT'
    nodes=indexed(rows,'node_id')
    for row in rows:
        nid=row['node_id']
        assert row['scheme']==scheme and nid.startswith(scheme)
        parent=row['parent_id']
        if nid==root:
            assert not parent and row['level']==0
        else:
            assert parent in nodes and nodes[parent]['level']+1==row['level'], nid
            assert node_path(nid,nodes)==row['path_ids'].split(' > '), nid
            assert [nodes[x]['name_zh'] for x in node_path(nid,nodes)]==row['path_zh'].split(' > '),nid
            children[parent].append(nid)
    for row in rows:
        actual=children[row['node_id']]
        assert len(actual)==row['child_count'] and (not actual)==row['is_leaf'],row['node_id']
    return nodes, children


def node_path(node_id, nodes):
    path=[]
    while node_id:
        assert node_id not in path, node_id
        path.append(node_id)
        node_id=nodes[node_id]['parent_id']
    return list(reversed(path))


def source_tables():
    trees={}
    for s in ('A','E'):
        name=f'taxonomy_{s.lower()}_nodes'
        original=read_json(RAW/f'{name}.json')
        assert [{k:str(v) for k,v in r.items()} for r in original]==tab(RAW/f'{name}.csv'), name
        trees[s]=node_parent_tree(original,s)
        dump(BASELINE/f'taxonomy_{s.lower()}.json',
             dict(track=s,research_version='1.0',status='gpt_reconstructed_research_baseline',
                  evidence_id=NODE_EVIDENCE[s],nodes=original))
    nodes=trees['A'][0]|trees['E'][0]
    forward=tab(RAW/'a_to_e_crosswalk.csv')
    inverse=tab(RAW/'e_to_a_crosswalk.csv')
    assert forward==read_json(RAW/'a_to_e_crosswalk.json'), 'A→E JSON and CSV'
    def keyed(rows):
        result={(r['a_node_id'],r['e_node_id']):r for r in rows}
        assert len(rows)==len(result)
        return result
    assert keyed(forward)==keyed(inverse), 'direction tables contain different pairs or records'
    for r in forward:
        a,e=(nodes[r[k]] for k in ('a_node_id','e_node_id'))
        assert a['scheme']=='A' and e['scheme']=='E' and a['is_leaf'] and e['is_leaf']
        assert all(r[f'{s}_name_{lang}']==n[f'name_{lang}'] for s,n in [('a',a),('e',e)] for lang in ['zh','en'])
        assert r['a_path']==a['path_zh'] and r['e_path']==e['path_zh']
        assert INVERSE[r['relation_a_to_e']]==r['relation_e_to_a']
    summary=read_json(RAW/'validation.json')
    counts={s:len(trees[s][0]) for s in trees}
    leaves={s:sum(r['is_leaf'] for r in trees[s][0].values()) for s in trees}
    assert counts==summary['totals'] and leaves==summary['leaves']
    assert {s:dict(Counter(str(r['level']) for r in trees[s][0].values())) for s in trees}==summary['level_counts']
    assert len(forward)==summary['mapping_count']
    assert Counter(r['relation_a_to_e'] for r in forward)==summary['relation_counts']
    for s in ('a','e'):
        expected={r['node_id'] for r in trees[s.upper()][0].values() if r['is_leaf']}
        assert {r[f'{s}_node_id'] for r in forward}==expected
    dump(BASELINE/'crosswalk.json',dict(status='gpt_reconstructed_research_baseline', mappings=forward))
    return trees,nodes,forward


def official_nodes():
    wanted={'ANZSRC-FOR','NSFC','MOE-DISCIPLINES','GB-T-13745','OECD-FORD','EDAM'}
    source=ROOT/'01_research/classification_standards/normalized/nodes.jsonl'
    with source.open() as stream:
        return {r['id']:r for r in map(json.loads,stream) if r['system'] in wanted}


def references(fragment):
    """Extract only source identifiers that can be traced to the literal citation."""
    result=[]
    for part in fragment.split(';'):
        part=part.strip()
        if part.startswith('NSFC '):
            expanded=[]
            def expand(m):
                prefix, start, finish=m.group(1),int(m.group(2)),int(m.group(3))
                expanded.extend(f'{prefix}{i:02}' for i in range(start,finish+1))
                return ' '
            part=re.sub(r'([A-HJT])(\d{2})[–—-][A-HJT]?(\d{2})',expand,part[5:])
            codes=re.findall(r'[A-HJT]\d{2}|(?<![A-Z0-9])[A-HJT](?![A-Z0-9])',part)
            result.extend(('NSFC:'+c,fragment_piece) for c in expanded+codes for fragment_piece in [part])
        elif part.startswith('ANZSRC FoR'):
            result.extend(('ANZSRC-FOR:'+c,part) for c in re.findall(r'(?<!\d)\d{2,6}(?!\d)',part))
        elif part.startswith('OECD FORD'):
            result.extend(('OECD-FORD:'+c,part) for c in re.findall(r'\d+(?:\.\d+)?',part))
        elif part.startswith('教育部医学'):
            result.append(('MOE-DISCIPLINES:10',part))
        elif part.startswith('教育部药学'):
            result.extend((f'MOE-DISCIPLINES:{c}',part) for c in ('1007','1008'))
        elif part=='EDAM':
            result.append(('EDAM:topic_0003',part))
    return dict(result)


def project_authorities(nodes, rules, standards):
    rows=[]
    explicit=indexed(tab(RAW/'authority_reference_detail.csv'),'node_id')
    specific=indexed(tab(REVIEW/'authority_node_anchors.tsv'),'node_id')
    assert specific.keys()<=nodes.keys()
    issues=[]
    for n in nodes.values():
        node_id=n['node_id']
        family='.'.join(node_id.split('.')[:2])
        rule=rules.get(family,{})
        metadata=references(n['authority_reference'])
        inherited=references(n['related_authority_reference_from_a'])
        target=references(explicit.get(node_id,{}).get('reference',''))
        authored={x:'Codex 同族主题权威锚点' for x in rule.get('authority','').split('|') if x}
        special={'A01':'GB-T-13745:180','A06':'GB-T-13745:18044','A07':'GB-T-13745:320',
                 'A08':'GB-T-13745:230','A14':'GB-T-13745:550','E01':'GB-T-13745:180',
                 'E02':'GB-T-13745:18044','E03':'GB-T-13745:320','E04':'GB-T-13745:240',
                 'E06':'GB-T-13745:1803750'}
        if node_id in special:
            authored[special[node_id]]='Codex 追加国标学科主题锚点'
        refinements={'A07.04.01':'NSFC:H02','A07.09':'NSFC:H30','A07.10':'ANZSRC-FOR:4205'}
        if node_id in refinements:
            authored[refinements[node_id]]='Codex 校正焦点参考的直接专题代码'
        anchors={x:specific[node_id]['why'] for x in specific[node_id]['codes'].split('|')} if node_id in specific else {}
        authored.update(anchors)
        sources=(('node_report_reference',metadata),('inherited_A_context',inherited),
                 ('handoff_focus_reference',target),('codex_context_reference',authored))
        combined=defaultdict(set)
        for designation, refs in sources:
            for key in refs:
                combined[key].add(designation)
        for key,kinds in sorted(combined.items()):
            n_source=standards.get(key)
            approved_anchor=key in authored and (node_id==family or node_id in special or
                                                  key==refinements.get(node_id) or key in anchors)
            status='verified_topic_context' if approved_anchor and n_source else 'verified_code_pending_exact_scope' if n_source else 'source_code_pending'
            category='related' if n_source else None
            if n_source and key=='EDAM:topic_0003':
                status='ontology_root_context_only'
            if not n_source:
                issues.append((node_id,key))
            explanation='源代码可定位时只说明上位或参考关联；同范围与包含关系仍需源定义及反例。'
            if approved_anchor:
                explanation=anchors.get(key) or rule.get('judge') or '核验官方学科主题用作上下文；资产主归属按本轨实际科学问题判定。'
            rows.append(dict(node_id=node_id,endpoint=key,reference_origins=sorted(kinds),
                             source_label=n_source['label'] if n_source else None,
                             source_version=n_source['version'] if n_source else None,
                             source_locator=n_source['locator'] if n_source else None,
                             source_definition=n_source.get('definition') if n_source else None,
                             relation=category,status=status,scope_reason=explanation,
                             authority_evidence_id=n_source['evidence_id'] if n_source else None))
    return rows,issues


def drafted_topics(nodes, trees, mappings):
    a_review=indexed(tab(REVIEW/'leaf_definitions.tsv'),'family')
    drafted={}
    for family,row in a_review.items():
        children=trees['A'][1][family]
        definitions=row['ordered_definitions'].split(';;')
        assert len(children)==len(definitions) and all(nodes[c]['is_leaf'] for c in children),family
        for nid,definition in zip(children,definitions,strict=True):
            drafted[nid]=(definition,'independently_drafted_node_definition')
    assert set(drafted)=={nid for nid,r in trees['A'][0].items() if r['is_leaf']}
    grouped=defaultdict(list)
    for row in mappings:
        grouped[row['e_node_id']].append(row)
    splits={
        'E01.02.01.01':'直接连接目标基因局部调控范围、且以顺式调控元件为解释中心的表达机制。',
        'E01.02.01.02':'以可在不同基因位点发挥效应的反式作用因子为中心的表达调控。',
        'E01.02.01.03':'多个元件、调节因子和靶标共同解释调控网络或联合状态的研究。',
        'E01.05.02.03':'以明确遗传处理为主轴的细胞响应和状态变化观测。',
        'E01.05.02.04':'以非遗传处理或环境改变为主轴的细胞响应和状态变化观测。',
        'E01.05.02.05':key_overrides['E01.05.02.05']['definition'],
    }
    for nid,rows in grouped.items():
        if nid in splits:
            drafted[nid]=(splits[nid],'independently_drafted_node_definition')
        elif len(rows)>1:
            names='、'.join(nodes[r['a_node_id']]['name_zh'] for r in rows)
            drafted[nid]=(f'涵盖{names}的组合主题。以本轨父级的直接科学目标限定适用范围。',
                          'combined_scope_draft_pending_review')
        else:
            row=rows[0]
            a=nodes[row['a_node_id']]
            definition=drafted[a['node_id']][0]
            if row['status'] in ('revise','hold','shared_scope_evidence_needed'):
                definition=(f'聚焦{nodes[nid]["name_zh"]}；本轨适用限已核对的直接科学结果。'
                            f'跨轨原定义为「{definition}」，其范围差异另审。')
            drafted[nid]=(definition,'cross_track_scope_draft_pending_review')
    return drafted


def scope_audit(nodes, trees, rules, issues, authorities, draft):
    issues_by_node=defaultdict(list)
    for issue in issues:
        for node_id in issue['nodes'].split('|'):
            assert node_id in nodes,node_id
            for member in nodes:
                if member==node_id or member.startswith(node_id+'.'):
                    issues_by_node[member].append(issue['issue_id'])
    auth_by_node=defaultdict(list)
    for row in authorities:
        if row['status']=='verified_topic_context':
            auth_by_node[row['node_id']].append(row)
    fields=[]
    for node_id,n in nodes.items():
        family='.'.join(node_id.split('.')[:2])
        r=rules.get(family)
        own_scope=r is not None and n['level']==2
        node_flags=[]
        if '占位' in n['definition_status']:
            node_flags.append('placeholder_definition')
        if n['inclusion_scope']==n['name_zh']+'相关科学研究数据资产':
            node_flags.append('generic_inclusion')
        if n['exclusion_scope']==n['definition']:
            node_flags.append('definition_repeated_as_exclusion')
        leaked=re.findall(r'\bA\d{2}(?:\.\d{2}){0,2}\b',n['exclusion_scope']) if n['scheme']=='E' else []
        if leaked:
            node_flags.append('foreign_track_reference_in_scope')
        parent=n['parent_id']
        peer_ids=sorted(x for x in trees[n['scheme']][1][parent] if x!=node_id) if parent else []
        child_ids=trees[n['scheme']][1][node_id]
        specific=key_overrides.get(node_id)
        proposed,status=draft.get(node_id,(n['definition'],'research_source_definition_pending_scientific_signoff'))
        if own_scope:
            proposed,status=r['include'],'independently_drafted_node_definition'
        elif n['level']==3 and n['scheme']=='E' and child_ids:
            names='、'.join(nodes[x]['name_zh'] for x in child_ids)
            proposed,status=f'按「{n["name_zh"]}」的主题组织{names}。', 'combined_scope_draft_pending_review'
        if specific:
            proposed,status=specific['definition'],'independently_drafted_node_definition'
        candidate_exclusion=(specific['exclusion'] if specific else r['exclude'] if r else n['exclusion_scope'])
        sources=auth_by_node[node_id] or auth_by_node[family]
        fields.append(dict(node_id=node_id,scheme=n['scheme'],name_zh=n['name_zh'],name_en=n['name_en'],
                           aliases=[x for x in (n['original_name_zh'],n['original_name_en'])
                                    if x and x not in (n['name_zh'],n['name_en'])],
                           parent_id=parent or None, child_ids=child_ids, peer_ids=peer_ids,
                           path=n['path_zh'],label_status='bilingual_fields_present',
                           definition_original=n['definition'], definition_status_original=n['definition_status'],
                           inclusion_original=n['inclusion_scope'], exclusion_original=n['exclusion_scope'],
                           classification_basis=n['classification_basis'],
                           candidate_definition=proposed,
                           candidate_inclusion=proposed if r or specific else n['inclusion_scope'],
                           candidate_exclusion=candidate_exclusion,
                           family_boundary=r['judge'] if r else '根/一级按 G1 的基本目标、同轨主链与已记录的领域判据检查。',
                           scientific_containment_status='open_boundary_conflict' if issues_by_node[node_id] else 'structural_pass_semantic_review',
                           sibling_basis_issues=sorted(set(issues_by_node[node_id])),
                           cross_track_refs_as_found=sorted(set(leaked)),
                           semantic_definition_status=status,
                           source_validation_status=('verified_branch_topic_only' if sources else
                                                     'no_independent_authority_endpoint'),
                           authority=[dict(endpoint=x['endpoint'],evidence_id=x['authority_evidence_id'],
                                           scope='node_anchor' if x['node_id']==node_id else 'family_context')
                                      for x in sources],
                           issues=node_flags,
                           evidence_ids=[NODE_EVIDENCE[n['scheme']],*dict.fromkeys(x['authority_evidence_id'] for x in sources)]))
    return fields


KEY_DEFINITIONS = [
    ('A02.03.01','非复合物的单体三维构象与结构观测。','以复合物界面或构象轨迹为主的资产。'),
    ('E01.04.01.01','非复合物的单体大分子三维构象，包括实际观测及独立预测结果。','复合物与界面、动态轨迹和作为主成果的方法性能。'),
    ('A05.02.03','共享同一动物学问题且确实跨脊椎动物与无脊椎动物的组合研究。','同一主要类群的多物种汇编；以比较形态假设为核心的比较研究。'),
    ('E01.07.04.03','以整体功能问题联结脊椎与无脊椎动物资料的跨类群资产。','按单一类群组织、植物或微生物，或比较模型本身的表现测评。'),
    ('A07.05.01','非神经退行性的人类神经系统疾病及其直接临床问题。','神经退行性病因、精神疾患及健康人神经机制。'),
    ('E03.02.02.01','非神经退行性的人类神经系统疾病的科学记录和诊疗结果。','神经退行性病因、精神疾患及正常神经机制。'),
    ('E01.05.02.05','两个以上可区分的处理轴联合改变细胞状态时所观测的转移与响应。','单一处理轴；未明确独立扰动的自然轨迹；以平台或疗效为唯一直接评价目标。'),
    ('A10.04.02','用固定科学任务与标准度量一般学习模型能力、稳定性和预测表现。','专门检验科研 Agent 在推理、工作流和研究任务中的能力。'),
    ('E06.03.01.02','评价学习模型在科学预测、学习或表示任务内的综合能力。','评价完整科研工作任务的推理或 Agent 工作能力。'),
    ('A10.05.01','研究并评价 Agent 或模型解决真实科研任务、形成推理和提出研究问题的能力。','一般模型预测排名、测量仪器自身性能及由 Agent 生成的普通科学结果。'),
    ('E06.03.02.01','围绕科研工作任务的 Agent 行为、工作流决策与科学推理的研究或能力评估。','一般模型表示或预测性能，以及作答过程带来的普通科研事实。'),
    ('A06.01.03','以物种为可追溯观察单元的多样性清查及性状特征汇编。','直接解释环境关系、自然种群变化或训练模型评分的研究。'),
    ('E02.01.01.03','以群体或物种身份汇总的生物多样性清查与多类群性状参考记录。','单一生命机制、自然互作关系解释、或以模型识别评分为目标的发布。'),
    ('A14.01.01','以食品条目和样品为主要观测单位的成分或营养素定量与组成参考。','人体健康结局、加工过程中变化或测试方法性能本身。'),
    ('E04.06.01.01','描述食品条目或样本的化学成分、营养素及其观察分布。','人体营养疗效、工业制造条件、分析工具能力测试。'),
    ('E04.06.02.01','以食品或供应链中的生物污染证据与食品安全归因为中心的研究资产。','未限定食品来源的微生物序列集合、人类感染病例及通用测量方法。'),
    ('A14.02.01','以可审计食品来源与生物污染为观测中心的食品安全资料。','病原体自然机制、人类病例主导的监测及无食品来源边界的资料。'),
]
key_overrides={k:dict(definition=d,exclusion=x) for k,d,x in KEY_DEFINITIONS}


def crosswalk_review(forward,nodes,rules,authority_rows):
    custom={(r['a_node_id'],r['e_node_id']):r for r in tab(REVIEW/'crosswalk_decisions.tsv')}
    source_counts=Counter((r['node_id'],r['status']) for r in authority_rows)
    assert set(custom)<={(r['a_node_id'],r['e_node_id']) for r in forward}
    rows=[]
    for row in forward:
        a,e=(nodes[row[k]] for k in ('a_node_id','e_node_id'))
        aid,eid=a['node_id'],e['node_id']
        ar=rules['.'.join(aid.split('.')[:2])]
        er=rules['.'.join(eid.split('.')[:2])]
        edit=custom.get((aid,eid))
        if edit:
            reviewed=edit['relation'] or None
            status=edit['status']
            reason=edit['rationale']
        else:
            same=a['name_zh']==e['name_zh'] and a['name_en']==e['name_en']
            lineage=re.search(r'\b'+re.escape(aid)+r'\b',e['source']) is not None
            if same and lineage:
                reviewed='equivalent'
                status='conditional_shared_scope'
                reason=(f'共同用途限于「{a["name_zh"]}」的直接科学结果。A 的限制：{ar["exclude"]}'
                        f' E 的限制：{er["exclude"]} 同时满足两轨规则且排除相关竞争范围后才使用共同范围。'
                        'A/E 继承定义没有提供两个独立的外延证明。')
            else:
                reviewed=None
                status='shared_scope_evidence_needed'
                reason='正文重建关系缺少单独的范围对照；以实际定义和父级范围证明双向包含后复判。'
        rows.append(dict(a_node_id=aid,e_node_id=eid,a_name=a['name_zh'],e_name=e['name_zh'],
                         a_parent=a['parent_id'],e_parent=e['parent_id'],
                         gpt_a_to_e=row['relation_a_to_e'],gpt_e_to_a=row['relation_e_to_a'],
                         proposed_a_to_e=reviewed,proposed_e_to_a=INVERSE[reviewed],status=status,
                         a_applicable_scope=ar['include'],e_applicable_scope=er['include'],
                         a_parent_context=nodes[a['parent_id']]['name_zh'],e_parent_context=nodes[e['parent_id']]['name_zh'],
                         authority_context_count=source_counts[aid,'verified_topic_context']+source_counts[eid,'verified_topic_context'],
                         rationale=reason,evidence_ids='P03-A-NODES-JSON|P03-E-NODES-JSON|P03-CROSSWALK-A'))
    return rows


def stress_cases(nodes, registry):
    baseline=tab(RAW/'stress_cases_29.csv')
    judgments=indexed(tab(REVIEW/'stress_review_input.tsv'),'case_id')
    old=indexed(read_json(PHASE2/'assets.json')['assets'],'asset_id')
    overrides={'25':['P03-SRC-25'],'26':['P03-SRC-26','P03-SRC-26B'],
               '27':['P03-SRC-27'],'28':['P03-SRC-28'],'29':['P03-SRC-29']}
    approved_sources={'20':['P03-SRC-20B'],'24':['P03-SRC-24'],'28':['P03-SRC-28G']}
    result=[]
    for row in baseline:
        case=row['case_id']
        number=case[-2:]
        j=judgments[case]
        assert set(x for key in ('a_node','e_node') for x in [row[key]])<=nodes.keys()
        assert (str(nodes[row['a_node']]['is_leaf']),str(nodes[row['e_node']]['is_leaf']))==(row['a_is_leaf'],row['e_is_leaf'])
        p03refs=overrides.get(number,old[number]['evidence_ids'])
        extras=[x for x in approved_sources.get(number,[]) if x in registry]
        raw_ids=list(dict.fromkeys([*p03refs,*extras]))
        assert set(raw_ids)<=registry.keys()
        final_a,final_e=j['a_primary'] or None,j['e_primary'] or None
        other_a=[x for x in j['other_a'].split('|') if x]
        other_e=[x for x in j['other_e'].split('|') if x]
        for track,vals in [('A',[final_a,*other_a]),('E',[final_e,*other_e])]:
            assert all(x in nodes and nodes[x]['scheme']==track for x in vals if x)
        is_hold=j['status'] in {'pending_identity','portal_scope_only','program_scope_only'}
        result.append(dict(case_id=case,asset=row['asset'],gpt_a=row['a_node'],gpt_e=row['e_node'],
                           gpt_rationale=row['rationale'],gpt_caution=row['caution'],
                           trial_a=final_a,trial_e=final_e,primary_a=None if is_hold else final_a,
                           primary_e=None if is_hold else final_e,
                           a_competing_or_reference=other_a,e_competing_or_reference=other_e,
                           source_links=[registry[x]['source_url'] for x in raw_ids],
                           evidence_ids=raw_ids,phase02_origin=number if int(number)<=24 else None,
                           review_status=j['status'],change_type=j['change_type'],rationale=j['judgment'],
                           leaf_a=nodes[final_a]['is_leaf'] if final_a else None,
                           leaf_e=nodes[final_e]['is_leaf'] if final_e else None))
    assert len(result)==len(judgments)==29
    return result


def verify_asset_checkpoints(registry, pressure):
    """Verify identities used by the review directly from the saved authority bytes."""
    def body(eid):
        return gzip.decompress((ROOT/registry[eid]['path']).read_bytes())

    heart=json.loads(body('P03-SRC-24'))['hits']
    assert heart['total']==1 and str(heart['hits'][0]['id'])=='3890034'
    assert not heart['hits'][0]['metadata'].get('version')
    embryo=json.loads(body('P03-SRC-25'))
    assert embryo['accno']=='E-MTAB-6967'
    assert any('whole mouse embryos' in a['value'] for a in embryo['attributes'] if a['name']=='Title')
    ram=json.loads(body('P03-SRC-26'))['data']
    assert ram['id']=='10.5281/zenodo.14043031' and ram['attributes']['version']=='v4.66'
    assert b'version 7' in body('P03-SRC-27').lower()
    assert body('P03-SRC-28G').startswith(b'%PDF-')
    holds={c['case_id'] for c in pressure if c['primary_a'] is None and c['primary_e'] is None}
    assert holds=={'P03-24','P03-28','P03-29'}
    assert next(c for c in pressure if c['case_id']=='P03-20')['primary_e']=='E06.03.02.01'


def main():
    trees,nodes,forward=source_tables()
    rules=indexed(tab(REVIEW/'scope_rules.tsv'),'node_id')
    assert set(rules)=={node_id for node_id,r in nodes.items() if r['level']==2}
    issues=tab(REVIEW/'structure_issues.tsv')
    official=official_nodes()
    authorities,unresolved=project_authorities(nodes,rules,official)
    mappings=crosswalk_review(forward,nodes,rules,authorities)
    definitions=scope_audit(nodes,trees,rules,issues,authorities,drafted_topics(nodes,trees,mappings))
    coverage=tab(REVIEW/'coverage_input.tsv')
    for row in coverage:
        assert all(x in nodes and nodes[x]['scheme']==side for side in ('A','E')
                   for x in row[f'{side.lower()}_paths'].split('|'))
        row['authority_evidence_ids']=sorted({official[code]['evidence_id'] for code in row['authority'].split('|')})
        row['evidence_ids']=['P03-A-NODES-JSON','P03-E-NODES-JSON',*row['authority_evidence_ids']]
    authority_detail=indexed(tab(REVIEW/'authority_detail_review.tsv'),'node_id')
    handoff_detail=indexed(tab(RAW/'authority_reference_detail.csv'),'node_id')
    assert authority_detail.keys()==handoff_detail.keys()
    details=[]
    for nid,review in authority_detail.items():
        sources=[x for x in authorities if x['node_id']==nid and 'handoff_focus_reference' in x['reference_origins']]
        assert sources and all(x['authority_evidence_id'] for x in sources)
        details.append(dict(**review, original=handoff_detail[nid]['reference'], source_refs=sources))
    external_registry=indexed(read_json(ROOT/'07_evidence/evidence_registry.json')['evidence'],'id')
    stress=stress_cases(nodes,external_registry)
    verify_asset_checkpoints(external_registry,stress)
    boundary_input=indexed(tab(REVIEW/'boundary_review_input.tsv'),'row')
    boundary=[]
    for index, item in enumerate(tab(RAW/'boundary_revisions.csv'),1):
        review=boundary_input[str(index)]
        assert set(item['affected_nodes'].split(','))<=nodes.keys()
        assert set(review['evidence'].split('|'))<=external_registry.keys()
        boundary.append(dict(**item,**review))
    assert len(boundary)==len(boundary_input)==10
    dump(REVIEW/'definitions.json',dict(version='codex-review-1',status='draft_scientific_review',nodes=definitions))
    dump(REVIEW/'authority_mapping.json',dict(status='topic_context_and_code_audit',mappings=authorities))
    dump(REVIEW/'authority_detail_review.json',dict(status='independently_reviewed_scope',items=details))
    dump(REVIEW/'coverage.json',dict(status='sampled_domain_coverage',items=coverage))
    definition_index=indexed(definitions,'node_id')
    for r in mappings:
        r['a_scientific_scope_draft']=definition_index[r['a_node_id']]['candidate_definition']
        r['e_scientific_scope_draft']=definition_index[r['e_node_id']]['candidate_definition']
    scope_summary=Counter(r['status'] for r in authorities)
    relation_summary=Counter(r['status'] for r in mappings)
    dump(REVIEW/'crosswalk.json',dict(version='codex-review-1',
                                     relation_reverse={k:v for k,v in INVERSE.items() if k},mappings=mappings))
    write_csv(REVIEW/'a_to_e_reviewed.csv',mappings)
    reverse=[{**r,'source_node':r['e_node_id'],'target_node':r['a_node_id'],
              'source_to_target':r['proposed_e_to_a']} for r in mappings]
    write_csv(REVIEW/'e_to_a_reviewed.csv',sorted(reverse,key=lambda r:(r['source_node'],r['target_node'])))
    dump(REVIEW/'stress_cases.json',dict(status='independent_public_metadata_review',cases=stress))
    dump(REVIEW/'boundary_revisions.json',dict(status='proposed_for_scientific_review',items=boundary))
    dump(REVIEW/'conflict_register.json',dict(version='codex-review-1',items=issues,
         unresolved_authority_codes=[dict(node_id=n,endpoint=e) for n,e in unresolved]))
    gate=read_json(ROOT/'TASK_TRACKER.json')['gates']
    assert gate['G1']=='passed_dual_track'
    dump(AUDIT,dict(status='structure_pass_scientific_signoff_pending',
                    gpt_reconstruction=True, gates=gate,
                    per_track={s:dict(nodes=len(trees[s][0]),leaves=sum(r['is_leaf'] for r in trees[s][0].values()),
                                      levels=dict(Counter(r['level'] for r in trees[s][0].values()))) for s in trees},
                    definition_status=dict(Counter(r['semantic_definition_status'] for r in definitions)),
                    definition_flags=dict(Counter(x for r in definitions for x in r['issues'])),
                    per_node_authority_status=dict(Counter(r['source_validation_status'] for r in definitions)),
                    coverage_probes=dict(Counter(r['result'] for r in coverage)),
                    crosswalk_review_status=dict(relation_summary), release_relation_changes=sum(
                        r['gpt_a_to_e']!=r['proposed_a_to_e'] and r['proposed_a_to_e'] is not None for r in mappings),
                    mappings_total=len(mappings), ten_boundary_items=dict(Counter(r['status'] for r in boundary)),
                    source_identity_checkpoints=['heart version hold','EMBL-EBI accession','RAM exact release',
                                                 'TRY v7','WOAH PDF','LAB-Bench research task placement'],
                    authority_detail_groups=len(details),
                    pressure_assessment=dict(Counter(r['review_status'] for r in stress)),
                    conflicts=len(issues), authority_checks=dict(scope_summary),
                    unresolved_authority_endpoint_count=len(set(x[1] for x in unresolved)),
                    phase02_difference_count=read_json(RECON/'score-comparison.json')['differences']))
    print(f'Phase 03 structure verified. Reviewed {len(definitions)} nodes, {len(mappings)} pairs, {len(stress)} cases, {len(boundary)} revisions.')


if __name__=='__main__':
    main()
