import json
from pathlib import Path

OUT = Path('/workspace/phase07a')
BASE = 'https://lifescience-ai4s.invalid/schemas/phase07a/0.1.0/'
DRAFT = 'https://json-schema.org/draft/2020-12/schema'
VERSION = '0.1.0'
TYPES = ['dataset','scientific_entity','relationship','access_policy','provenance']
LEAF = {'type':['string','number','boolean']}
JSON_VALUE = {'type':['string','number','boolean','object','array','null']}
LOCAL_PTR = r'^(?:/(?:[^~/]|~[01])*)+$'

def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def spec(value, desc):
    return {**value,'description':desc}

def st(desc='', **kw):
    return spec({'type':'string','minLength':1,**kw},desc)

def e(vals, desc=''):
    return spec({'type':'string','enum':vals.split()},desc)

def ref(name, desc=''):
    return spec({'$ref':name},desc)

def arr(items, desc='', **kw):
    return spec({'type':'array','minItems':1,'uniqueItems':True,'items':items,**kw},desc)

def obj(properties, required=(), desc='', **kw):
    return spec({'type':'object','properties':properties,'required':list(required),'additionalProperties':False,**kw},desc)

def rewrite(properties, required, desc, **kw):
    return obj({'id':rid, 'schema_version':spec({'const':VERSION},'本项目记录 Schema 版本。'), **properties}, ['id','schema_version',*required], desc, **kw)

def schema(name, value, definitions=None):
    value={'$schema':DRAFT,'$id':BASE+name+'.schema.json','title':name,**value}
    if definitions:
        value['$defs']=definitions
    write(name+'.schema.json',value)
    return value

def when(key,value,required=(),properties=None, forbidden=()):
    rule={'if':{'properties':{key:{'const':value}},'required':[key]}, 'then':{'required':list(required)}}
    if properties:
        rule['then']['properties']=properties
    if forbidden:
        rule['then']['not']={'anyOf':[{'required':[k]} for k in forbidden]}
    return rule

rid=st('本项目稳定记录 ID，跨集合唯一。',pattern=r'^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$')
url=st('用于回查来源或条款的 HTTP(S) URL。',format='uri',pattern=r'^https?://[^\s]+$')
transport_uri=st('分发或检查对象的绝对 URI，支持常见研究数据传输协议。',format='uri',
                 pattern=r'^(?:https?|ftp|sftp|s3|gs|az|globus|ipfs)://[^\s]+$')
identifier=obj({
    'scheme':e('DOI ARK Handle accession repository_key ORCID ROR PMID URI CURIE','标识方案。'),
    'value':st('来源标识值，规范化规则由方案确定。'),
    'scope':e('concept version record agent publication term','标识所指范围。'),
    'authority':st('发号机构、库或命名空间。'),
    'resolver':url,
},('scheme','value','scope','authority'),'命名空间化唯一标识。',allOf=[
    when('scheme','DOI',properties={'value':{'pattern':r'^10\.[0-9]{4,}/\S+$'}}),
    when('scheme','CURIE',properties={'value':{'pattern':r'^[^:\s]+:[^:\s]+$'}}),
    when('scheme','URI',properties={'value':{'format':'uri'}}),
])
quantity=obj({
    'value':spec({'type':'number'},'数值。'), 'unit':st('原样保留物理量、计数或无量纲单位。'),
    'unit_system':e('UCUM SI IEC project source','单位的命名系统。'),
},('value','unit','unit_system'),'带单位的数值。')
taxonomy=obj({
    'system':st('术语表或本体名称。'), 'term':st('源术语 ID。'),
    'label':st('当前释放版本中的显示标签。'),
    'version':st('术语表版本或可重现快照标识。'),
    'uri':url
},('system','term','version'),'有发行版本的术语引用。')
timestamp=st('含时区的 RFC 3339 时间。',format='date-time')
kind=e('taxon gene protein biological_process phenotype anatomy cell_type chemical disease assay sample experiment sampling_event literature model location ontology_term','科学实体种类。')
condition=obj({
    'name':st('条件或参数名。'), 'value':ref('#/$defs/quantity','定量条件。'),
    'text':st('定性条件或原始描述。'), 'scope':st('适用样本、模态、分布或实验步骤。'),
    'term':ref('#/$defs/term','可选标准术语。'),
    },('name','scope'),'明确适用范围的科学条件。',anyOf=[{'required':['value']},{'required':['text']}])
assessment=obj({
    'metric':st('质量或不确定性指标。'), 'scope':st('评估或不确定性的范围。'),
    'method':st('统计定义、质量检查或实验方法。'), 'value':ref('#/$defs/quantity','定量指标值。'),
    'description':st('定性判定或限制。'),
    'interval':obj({'lower':spec({'type':'number'},'下界。'),'upper':spec({'type':'number'},'上界。'),
                    'unit':st('区间单位。'),'level':spec({'type':'number','exclusiveMinimum':0,'exclusiveMaximum':1},'置信或可信水平。'),
                    'kind':e('confidence credible range detection_limit','区间含义。')},('lower','upper','unit','kind'),'报告的区间。'),
},('metric','scope','method'),'质量与不确定性评估。',anyOf=[{'required':[x]} for x in ('value','description','interval')])
refs=arr(rid,'关联的项目记录。')
entity_ref=obj({'entity_id':rid,'role':e('subject organism tissue cell_type donor sample specimen control target model_system','在资产中的作用。')},('entity_id','role'),'资产中的研究对象或材料。')
size=obj({
    'metric':e('bytes files records events samples subjects observations features timepoints','明确计量对象。'),
    'quantity':ref('#/$defs/quantity','计量值。'),
    'scope':st('统计范围、过滤条件或发布粒度。'),
    'method':e('publisher_reported api_count manifest_count calculated estimate','统计口径。'),
    'as_of':timestamp,
},('metric','quantity','scope','method'),'区分统计对象与单位的规模度量。')
field_origin=e('experimental_observation repository_report computational_derivation human_design ai_prediction statistical_inference curated_knowledge mixed','科学内容的产生方式或认知类型。')
rating=e('documented_validated documented_asserted proposed','AI 用途的证据强度，发布只接受前两项。')
stage=obj({'term':ref('#/$defs/term'),'role':st('相关阶段适用的研究对象或范围。')},('term','role'),'发育、生长阶段的术语引用。')
classification=obj({
    'scheme':e('A E','正式分类所属轨。'), 'code':st('由正式分类发布方提供的完整分类号。',pattern=r'^(?![Dd][Rr][Ee][Qq]-)\S+$'),
    'scheme_version':st('正式分类发行版本。'),
},('scheme','code','scheme_version'),'外接分类号，保留多个 A/E 引用。')
format_obj=obj({
    'label':st('格式或容器名称。'), 'media_type':st('IANA 或源系统媒体类型。'),
    'version':st('独立的格式版本。'), 'profile':ref('#/$defs/term','EDAM 或其他格式词汇。'),
},('label',),'资产解释或交换所需的文件格式。')
profile=obj({
    'standard_id':st('标准注册表中的标准 ID。'), 'version':st('数据源声明使用的标准版本。'),
    'profile':st('检查表、模态、扩展或细化规范。'),
    'status':e('declared validated detected','资料声明、通过对应标准的验证或自动发现。'),
},('standard_id','version','status'),'资产的互操作标准。')
producer=obj({
    'name':st('源资料中的署名。'),'role':e('creator contributor publisher custodian funder','贡献者角色。'),
    'identifiers':arr(ref('#/$defs/identifier'),'可解析标识。'),
},('name','role'),'署名人或机构。')
distribution=obj({
    'key':rid,'kind':e('landing_page download api stream controlled_request archive_bundle','分发对象的功能。'),
    'url':transport_uri,'format':ref('#/$defs/format','分发格式。'),
    'scope':st('仅此分发对象实际覆盖的范围。'),
},('key','kind','url','scope'),'资产的访问入口或表示形式。')
uses=obj({
    'purpose':e('training inference_input retrieval_index evaluation','AI 应用环节。'),
    'role':e('input target ground_truth benchmark reference corpus feature','数据在该用途中的角色。'),
    'qualification':rating, 'context':st('任务、适用范围、切分或评测限制。'),
},('purpose','role','qualification','context'),'用途陈述，不承载授权。')
common={'id':rid,'identifier':identifier,'quantity':quantity,'term':taxonomy,'condition':condition,'assessment':assessment,
        'timestamp':timestamp,'format':format_obj,'reference_list':refs,'entity_kind':kind}
schema('dataset', rewrite({
    'title':st('数据资产发行标题。'),'description':st('资产科学内容及范围。'),
    'asset_kind':e('dataset collection database benchmark data_product','编目资源种类。'),
    'identifiers':arr(ref('#/$defs/identifier'),'持久或发行方分配的标识。'),
    'source':obj({'name':st('发行库或来源名称。'),'record_url':url,'record_key':st('源记录键。')},('name','record_url'),'主来源记录。'),
    'version':obj({'label':st('发行者声明的数据版本。'),'release_date':st('发行日期。',format='date'),
                   'publication_year':spec({'type':'integer','minimum':1,'maximum':9999},'来源给出的出版年。'),'edition':st('数据发布或快照标记。'),'supersedes':ref('#/$defs/reference_list','替代的资产记录。')},(), '独立保存数据版本与标准版本。',minProperties=1),
    'agents':arr(producer,'具名数据贡献者。'),
    'research_context':obj({
        'objects':arr(entity_ref,'具角色的研究对象和样本。'),
        'study_design':st('研究设计与适用范围。'),
        'observation_unit':st('记录的观测单元和粒度。'),
        'sampling_frame':st('样本抽取范围及选择条件。'),
        'protocols':arr(ref('#/$defs/term'),'术语标识的协议或检测。'),
        'spatial_scope':st('地理或空间范围与坐标系说明。'),'temporal_scope':st('时段或数据时间分辨率。'),
        'developmental_stages':arr(stage,'发育阶段的作用范围。'),
        'conditions':arr(ref('#/$defs/condition'),'仪器、环境或实验处理条件。'),
    },(), '数据集层面的科学上下文。',minProperties=1),
    'content':obj({
        'origin_types':arr(field_origin,'数据内容的产生方式或认知类型。'),
        'modalities':arr(ref('#/$defs/term'),'多值科学模态。'),
        'formats':arr(ref('#/$defs/format'),'涉及的格式。'),
        'profiles':arr(profile,'来源声明或实际验证过的标准。'),
        'generation_method':st('科学内容产生或计算的方式和适用范围。'),
    },(), '资产内容、技术表示和来源方法。',minProperties=1),
    'scale':arr(size,'数据规模与统计时点。'),'distributions':arr(distribution,'访问入口及分发。'),
    'quality':arr(ref('#/$defs/assessment'),'质量、局限或适用性检查。'),
    'uncertainty':arr(ref('#/$defs/assessment'),'数据或估计的不确定性。'),
    'ai_uses':arr(uses,'已记录或候选的 AI 用途。'),
    'access_policy_ids':ref('#/$defs/reference_list','访问和条款记录。'),
    'update':obj({
        'frequency':st('更新频率，可用 ISO 8601 Duration 或来源描述。'),
        'mechanism':st('更新机制和变更入口。'),
        'last_modified_at':timestamp
    },(), '资产的更新机制。',minProperties=1),
    'classification':arr(classification,'独立正式分类字段，由已发布编码表挂载。'),
},('title','asset_kind','identifiers','source'),'通用科学数据资产。'),common)

def common_ref(path, desc=''):
    return ref('dataset.schema.json#/$defs/'+path,desc)

schema('scientific_entity', rewrite({
    'entity_kind':common_ref('entity_kind','本记录引用的实体类。'),
    'label':st('来源可回查的科学实体名称。'),
    'identifiers':arr(common_ref('identifier'),'主标识和其他来源标识。'),
    'terms':arr(common_ref('term'),'有版本的外部术语。'),
    'description':st('实体定义或标本说明。'),
    'sample_context':obj({
        'specimen_role':e('biological_sample technical_replicate biological_replicate aliquot specimen control','样本角色。'),
        'parent_sample_id':rid,'organism_id':rid,'anatomy_id':rid,'cell_type_id':rid,
        'collection_method':st('样本采集方式。'),
        'conditions':arr(common_ref('condition'),'样本级条件。'),
    },(), '样本上下文，外部标识可使用脱敏后发号值。',minProperties=1),
    'model_context':obj({'version':st('模型或权重版本。'),'architecture':st('架构及来源命名。'),'method':st('运行或推断方法。')},(), '计算模型上下文。',minProperties=1),
},('entity_kind','label','identifiers'),'科学知识节点。',allOf=[
    {'if':{'required':['sample_context']},'then':{'properties':{'entity_kind':{'const':'sample'}}}},
    {'if':{'required':['model_context']},'then':{'properties':{'entity_kind':{'const':'model'}}}}
]))
epistemic=e('scientific_association causal_assertion experimental_measurement field_observation model_prediction human_curation statistical_inference provenance_statement','关系陈述的认知类型。')
target=e('dataset scientific_entity relationship access_policy provenance','项目记录所属集合。')
endpoint=obj({'record_type':target,'record_id':rid},('record_type','record_id'),'带类型的关系端点。')
relations={
    'associated_with':'scientific_association','causes':'causal_assertion','measured_in':'experimental_measurement',
    'observed_in':'field_observation','predicts':'model_prediction','curated_link':'human_curation','inferred_from':'statistical_inference',
    'about_entity':'human_curation','cites':'provenance_statement','has_sample':'provenance_statement',
    'derived_from':'provenance_statement','packaged_in':'provenance_statement','generated_by':'provenance_statement','version_of':'provenance_statement',
}
context=obj({
    'scope':st('陈述适用的空间、时间、人群、数据、实验或端点范围。'),'method':st('研究设计、关系建立方法或元数据取值方式。'),
    'experiment_id':rid,'model_id':rid,'sample_id':rid,'conditions':arr(common_ref('condition'),'关系限定条件。'),
    'measurement':common_ref('quantity','关系对应的测量量。'),
    'uncertainty':common_ref('assessment','估计或测量的不确定性。'),
    'occurrence_status':e('detected not_detected','在明确调查范围内来源记录的检测结果。'),
    'sampling_event_id':rid,
    'direction':e('positive negative mixed unspecified','来源所报告的作用或关联方向。'),
},('scope','method'),'限定具体陈述的上下文。')
schema('relationship', rewrite({
    'subject':endpoint,'predicate':e(' '.join(relations),'项目内部方向性谓词。'),
    'object':endpoint,'epistemic_type':epistemic,'context':context,
    'external_predicate':common_ref('term','经过同义或近义映射的外部关系词项。'),
},('subject','predicate','object','epistemic_type','context'),'具来源与认知上下文的科学关系。',allOf=[
    when('predicate',key,properties={'epistemic_type':{'const':value}}) for key,value in relations.items()
]+[
    {'if':{'properties':{'context':{'required':['occurrence_status']}}},'then':{'properties':{'context':{'required':['sampling_event_id']}}}},
    when('predicate','observed_in',properties={'context':{'required':['sampling_event_id']}}),
    when('predicate','predicts',properties={'context':{'required':['model_id']}}),
    when('predicate','causes',properties={'context':{'required':['experiment_id']}}),
    when('predicate','measured_in',properties={'context':{'anyOf':[{'required':['experiment_id']},{'required':['sample_id']},{'required':['sampling_event_id']}]}}),
]))
observation=obj({
    'status':e('accessible authentication_required application_required forbidden not_found error embargoed','检查目标当时的访问结果。'),
    'target':transport_uri,'checked_at':timestamp,'method':e('http_get http_head repository_status manual_check','实际检查采用的方法。'),
    'http_status':spec({'type':'integer','minimum':100,'maximum':599},'观察到的 HTTP 响应码。'),
    'detail':st('访问主体、实际响应类型或限制说明，排除凭据。'),
},('status','target','checked_at','method'),'有时间和范围的访问检查。')
schema('access_policy', rewrite({
    'dataset_id':rid,'scope':obj({
        'kind':e('metadata distribution asset','政策适用对象。'),'distribution_key':rid,
        'description':st('明确分发对象、版本、主体、用途或其他限定。'),
    },('kind','description'),'政策或观察适用范围。',allOf=[
        when('kind','distribution',('distribution_key',)),
        when('kind','asset',forbidden=('distribution_key',)),
        when('kind','metadata',forbidden=('distribution_key',)),
    ]),
    'access_mode':e('public registered controlled embargoed unavailable','来源声明的访问制度。'),
    'observations':arr(observation,'实际访问观测记录。'),
    'licenses':arr(obj({
        'label':st('按源资料给出的许可证名称。'),'uri':url,
        'identifier':st('SPDX 或权威许可标识。'),'jurisdiction':st('适用司法辖区或移植版本。'),
    },('label',),'本范围内资料声明的许可证。'),'本范围内的许可证。',
    ),
    'agreements':arr(obj({'title':st('协议或附加条款名称。'),'url':url,'version':st('协议版本。')},('title','url'),'协议记录。'),'访问和使用协议。'),
    'restrictions':arr(obj({
        'action':e('access redistribution training inference retrieval evaluation commercial_use publication','动作。'),
        'determination':e('permitted prohibited conditional','有明确来源支持的动作条款。'),
        'clause':st('具体条款或授权文本，保留其范围和条件。'),
        'authority_url':url,'conditions':st('例外、主体及其他先决条件。'),
    },('action','determination','clause','authority_url'),'动作级证据和限制。',allOf=[
        when('determination','conditional',('conditions',)),
    ]),'可证实的动作级约束。'),
    'effective_from':st('生效日期。',format='date'),'effective_until':st('终止日期。',format='date'),
},('dataset_id','scope'),'分离访问制度、实际可达及特定动作的授权。'))
schema('provenance', rewrite({
    'activity_kind':e('acquisition measurement computation curation normalization merge validation release revision annotation','记录处理活动的用途。'),
    'label':st('活动名称。'),
    'inputs':arr(endpoint,'输入的科学数据或实体。'),'outputs':arr(endpoint,'活动生成的科学数据或实体。'),
    'agents':arr(obj({'name':st('责任主体。'),'role':e('operator curator software publisher reviewer responsible_team','活动角色。'),
                      'identifier':common_ref('identifier')},('name','role'),'责任主体和身份。'),'活动的具名责任方。'),
    'started_at':timestamp,'ended_at':timestamp,
    'method':st('方法、脚本入口、参数版本或可重复处理说明。'),
    'operation_terms':arr(common_ref('term'),'用于说明加工操作的外部受控术语。'),
    'software':arr(obj({'name':st('工具名称。'),'version':st('软件版本。'),'url':url},('name','version'),'软件环境。'),'运行的软件及版本。'),
    'run_id':st('运行或流程实例标识。'),
    'change_summary':st('转化、版本修订或新增内容说明。'),
},('activity_kind','label','agents','method'),'操作、衍生及版本处理活动。',anyOf=[{'required':['inputs']},{'required':['outputs']}]))
evidence_state=e('verified insufficient unavailable conflict not_applicable missing pending','核验状态，面向内部的处理过程。')
basis=e('source_statement direct_observation project_calculation scientific_inference project_design','数据原值、观察或推断的证据基础。')
locator=obj({
    'kind':e('json_pointer xpath section table_cell line_span figure repository_field http_response','可回查定位类型。'),
    'value':st('项目内可重复解释的具体原始位置。')
},('kind','value'),'源资料定位。')
sources=obj({
    'url':url,'document_id':st('原始文献 DOI、资源登录号或其他来源记录 ID。'),
    'version':st('发行版本或来源快照标识。'),
    'source_kind':e('specification repository_metadata original_paper license_text vocabulary http_observation project_attachment','来源类型。'),
    'retrieved_at':timestamp,'sha256':st('实际获取字节的 SHA-256。',pattern='^[a-f0-9]{64}$'),
    'locator':locator,'excerpt':st('支撑字段的最小摘录、可核对响应片段或可重现的转换输入。'),
},('url','version','source_kind','retrieved_at','locator','excerpt'),'一条可定位的来源。')
schema('evidence', rewrite({
    'target':obj({'record_type':target,'record_id':rid,
                  'pointer':st('指向目标记录中原子字段的 RFC 6901 JSON Pointer。',pattern=LOCAL_PTR)},
                 ('record_type','record_id','pointer'),'被核验的记录字段。'),
    'state':evidence_state, 'basis':basis,
    'reviewed_at':timestamp,'reviewer':st('核验人或责任角色。'),
    'sources':arr(sources,'支持本证据或导致不同判断的原始来源。'),
    'raw':spec(JSON_VALUE,'基于来源取得的原值，可为结构化片段。'),
    'raw_unit':st('原单位。'), 'normalized':spec(LEAF,'与目标字段相同的原子标准化值。'),
    'normalized_unit':st('归一单位，需与关联数量单元一致。'),
    'normalization':st('从原始值到标准值的转换步骤与依据。'),
    'note':st('复核说明、无法获取、证据不足、冲突或不适用的原因。'),
    'resolution':obj({
        'decision':e('selected_primary scoped_separately withdrawn unresolved excluded_from_release','冲突处理决定。'),
        'rationale':st('处置依据及范围。'),'prev_evidence_ids':arr(rid,'被复核的旧证据 ID。'),
        'superseded_by_id':rid,
        'audit_reference':st('经过审核的内部裁决记录或审计封包标识。'),
    },('decision','rationale'),'保留原有证据、范围差异及裁决记录。'),
},('target','state','basis','reviewed_at','reviewer'),'字段级证据。',allOf=[
    when('state','verified',('sources','normalized','raw')),
    *[when('state',s,('note',)) for s in ('insufficient','unavailable','conflict','not_applicable','missing','pending')],
    when('state','conflict',('sources','resolution'),{'sources':{'minItems':2}},forbidden=('normalized',)),
    {'if':{'required':['normalized_unit']},'then':{'required':['raw_unit','normalized'],'properties':{'normalized':{'type':'number'}}}},
]))
