import csv, json, pathlib, collections, hashlib, sys, zipfile
here=pathlib.Path(__file__).resolve().parent
base=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else (here/'baseline' if (here/'baseline').exists() else here.parent/'phase05_research')
def read_csv(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def read_tsv(path,n):
    rows=[x.split('|') for x in path.read_text().splitlines() if x.strip()]
    assert all(len(x)==n for x in rows),(path,[x for x in rows if len(x)!=n])
    return rows
def write_csv(path,rows):
    assert rows
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
orig=read_csv(base/'data_demand_registry_draft.csv'); original_validation=json.loads((base/'validation.json').read_text())
rows=[r for r in orig if r['a_topic_id'][:3] in {'A03','A04','A05','A06'}]
tr=read_tsv(here/'topics.tsv',5);dr=read_tsv(here/'definitions.tsv',6);sr=read_tsv(here/'sources.tsv',4)
topics={r[0]:r[1:] for r in tr};defs={'DREQ-'+r[0]:r[1:] for r in dr};sources={r[0]:r[1:] for r in sr}
assert len(topics)==len(tr)==50 and len(defs)==len(dr)==161
assert {r['demand_id'] for r in rows}==set(defs)
assert {r['a_topic_id'] for r in rows}==set(topics)
assert len({r['demand_id'] for r in orig})==len(orig)==698
for tid,extra in {'A03.04.01':'S37','A04.03.01':'S38','A03.03.02':'S39','A03.02.03':'S40'}.items():topics[tid][3]+=';'+extra
assert all(set(r[3].split(';'))<=set(sources) for r in topics.values())
refined=[];topic_rows=[]
# Topic references are explicitly anchors, never field-level proof. Some topics have no specialized sources yet.
limited_topics={'A03.01.01','A03.02.01','A03.02.02','A03.03.01','A03.03.03','A03.03.04','A03.04.02','A03.04.03','A04.01.02','A04.01.03','A04.01.04','A04.02.03','A04.03.02','A04.03.03','A04.04.01','A04.04.02','A05.01.02','A05.01.03','A05.02.01','A05.02.02','A05.02.03','A05.03.01','A05.03.02','A06.02.01','A06.02.02','A06.02.03','A06.02.04','A06.04.02','A06.04.04','A06.05.01','A06.05.02','A06.05.03'}
for t,(ctx,ai,bound,refs) in topics.items():
    g=[r for r in rows if r['a_topic_id']==t]
    topic_rows.append(dict(a_topic_id=t,scientific_topic=g[0]['scientific_topic'],e_candidate_topic_ids=';'.join(sorted(set(y for r in g for y in r['e_candidate_topic_ids'].split(';') if y))),candidate_demand_count=len(g),scientific_context=ctx,ai_tasks_candidate=ai,boundary_quality=bound,topic_reference_ids=refs,evidence_scope='相关标准/实例锚点；'+('还需专项科学证据' if t in limited_topics else '不代表全部条目已逐项证实'),stage='主题级深化草案'))
for r in rows:
    eng,definition,unit,exclude,decision=defs[r['demand_id']]
    ctx,ai,bound,refs=topics[r['a_topic_id']]
    d=dict(r); d.update(name_en=eng,definition=definition,observation_unit=unit,exclusion_scope=exclude,scientific_context=ctx,ai_tasks_candidate=ai,topic_boundary_quality=bound,topic_reference_ids=refs,definition_reference_ids=r['definition_reference_ids'],reference_semantics='主题参考锚点；具体定义为研究设计，未执行逐类型独立核证',design_decision=decision.split('：')[0],decision_note=decision,stage='具体内容定义初稿（Batch02）',status='研究草案，未冻结')
    refined.append(d)
changes={r['demand_id']:r for r in refined};combined=[changes.get(r['demand_id'],r) for r in orig]
assert all(r['a_topic_id']==changes[r['demand_id']]['a_topic_id'] and r['e_candidate_topic_ids']==changes[r['demand_id']]['e_candidate_topic_ids'] for r in rows)
assert all(all(r[k] for k in ['name_en','definition','observation_unit','exclusion_scope','scientific_context','ai_tasks_candidate','topic_boundary_quality']) for r in refined)
assert sum(bool(r['definition']) for r in combined)==sum(bool(r['definition']) for r in orig)+sum(not r['definition'] for r in rows)
write_csv(here/'topic_refinement_batch02.csv',topic_rows);write_csv(here/'data_type_refinement_batch02.csv',refined);write_csv(here/'data_demand_registry_v0.2.csv',combined)
write_csv(here/'evidence_anchors_batch02.csv',[dict(source_id=k,name=v[0],url=v[1],verified_scope=v[2],status='本轮检索取得官方资料或原始论文页面内容；限定支持范围') for k,v in sources.items()])
write_csv(here/'evidence_anchors_v0.2.csv',read_csv(base/'evidence_anchors.csv')+read_csv(here/'evidence_anchors_batch02.csv'))
write_csv(here/'classification_decisions_batch02.csv',[dict(demand_id=r['demand_id'],name_zh=r['name_zh'],decision=r['decision_note'],topic=r['a_topic_id'],note='未执行实际拆分或正式编码') for r in refined if r['design_decision']!='保留'])
combined_source_count=len(read_csv(base/'evidence_anchors.csv'))+len(sr)
validation={'base_registry_sha256':hashlib.sha256((base/'data_demand_registry_draft.csv').read_bytes()).hexdigest(),'original_demand_count':len(orig),'newly_refined_topics':len(topics),'newly_refined_demands':len(refined),'prior_definitions_revised':sum(bool(r['definition']) for r in rows),'new_individual_definitions':sum(not r['definition'] for r in rows),'combined_refined_topics':original_validation['topic_level_refinement_count']+len(topics),'combined_demands_in_refined_topics':original_validation['candidate_demands_in_refined_topics']+len(refined),'combined_definition_drafts':sum(bool(r['definition']) for r in combined),'new_source_anchors':len(sr),'combined_source_anchors':combined_source_count,'candidate_decision_counts':dict(collections.Counter(r['design_decision'] for r in refined)),'topics_needing_specific_evidence':len(limited_topics),'missing_topic_ids':[],'missing_demand_ids':[],'changed_original_ids_or_paths':0,'candidate_count_after_update':len(combined),'unchanged_other_records':len(combined)-len(refined),'formal_types':None,'scope':'仅结构校验；定义与语义仍需独立科学审查；未冻结A/E路径；未开展全面数据搜索'}
(here/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2))
print(json.dumps(validation,ensure_ascii=False,indent=2))
