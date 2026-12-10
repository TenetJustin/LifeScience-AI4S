from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

OUT = Path('/workspace/phase07a')
TMP = Path('/tmp/phase07a')
sys.path.insert(0, str(OUT))
from validate import SCHEMA_TYPES, encode_pointer, leaves, resolve_pointer, UNSET, dump_json

fetch = json.loads((TMP/'fetch.json').read_text())
now = datetime.now(timezone.utc).isoformat(timespec='seconds')
evidence_count = 0
origins = {
    'onapi':('10.18112/openneuro.ds000001.v1.0.0','DataCite metadataVersion 1','repository_metadata'),
    'onpin':('ds000001','1.0.0 @ f8e27ac909e50b5b5e311f6be271f0b1757ebb7b','repository_metadata'),
    'onboldpin':('ds000001','1.0.0 @ f8e27ac909e50b5b5e311f6be271f0b1757ebb7b','repository_metadata'),
    'onreadpin':('ds000001','1.0.0 @ f8e27ac909e50b5b5e311f6be271f0b1757ebb7b','repository_metadata'),
    'onpaper':('10.3389/fnins.2012.00080','version of record','original_paper'),
    'gbif':('10.15468/aomfnb','registry modified 2026-10-27T13:05:35.448+00:00','repository_metadata'),
    'gbifocc':('10.15468/aomfnb','HTTP snapshot/date/hash','repository_metadata'),
    'gbifone':('GBIF occurrence 1195119796','HTTP snapshot/date/hash','repository_metadata'),
    'gbiftaxon':('GBIF species 2489133','Backbone lastInterpreted 2023-08-22T22:19:33.379+00:00; HTTP snapshot','vocabulary'),
    'gbiforg':('GBIF organization e2e717bf-551a-4917-bdc9-4fa0f342c530','HTTP snapshot/date/hash','repository_metadata'),
    'ccby':('CC BY 4.0','4.0 International','license_text'),
    'neon':('NEON DP4.00067.001','HTTP product-metadata snapshot/date/hash','repository_metadata'),
    'neonbundle':('NEON DP4.00200.001','product API snapshot incl. RELEASE-2026','repository_metadata'),
    'biostudy':('ArrayExpress E-MTAB-6967','release date 2018-12-05; HTTP snapshot','repository_metadata'),
    'biopublication':('PMID 30787436','Europe PMC HTTP snapshot/date/hash','repository_metadata'),
    'hca':('HCA project 1defdada-a365-44ad-9b29-443b06bd11d6','dcp49 query snapshot/date/hash','http_observation'),
}
sample_bodies = {}
used_sources = set()

def source(key, path, excerpt=None, locator='json_pointer'):
    used_sources.add(key)
    data = fetch[key]
    docid, edition, kind = origins[key]
    if locator == 'json_pointer':
        if key not in sample_bodies:
            sample_bodies[key] = json.loads((TMP/(key+'.raw')).read_text())
        raw = resolve_pointer(sample_bodies[key], path)
        if raw is UNSET:
            raise ValueError((key,path))
        excerpt = str(raw)[:480] if not isinstance(raw, (list,dict)) else json.dumps(raw,ensure_ascii=False)[:480]
    else:
        raw = excerpt
        if locator != 'http_response' and excerpt not in (TMP/(key+'.raw')).read_text():
            raise ValueError((key,excerpt))
    return raw, {
        'url':data['url'],'document_id':docid,'version':edition,'source_kind':kind,
        'retrieved_at':data['retrieved_at'],'sha256':data['sha256'],
        'locator':{'kind':locator,'value':path},'excerpt':excerpt,
    }

def evidence(bundle,kind,record_id,pointer,state,basis='source_statement', **kwargs):
    global evidence_count
    evidence_count += 1
    row = {'id':f'ev-{evidence_count:04d}','schema_version':'0.1.0',
           'target':{'record_type':kind,'record_id':record_id,'pointer':pointer},
           'state':state,'basis':basis,'reviewed_at':now,'reviewer':'Phase 07-A 资料核验',
           **kwargs}
    bundle['records']['evidence'].append(row)
    return row

def bundle(profile='release'):
    return {'profile':profile, 'records':{kind:[] for kind in SCHEMA_TYPES}}

def add(bundle,kind,id,record,proofs):
    entry = dict(id=id,schema_version='0.1.0',**record)
    bundle['records'][kind].append(entry)
    for path,val in leaves(record):
        p=encode_pointer(path)
        choices=[k for k in proofs if p==k or p.startswith(k+'/')]
        k=max(choices,key=len)
        primary, note, *extra = proofs[k]
        raw, doc = primary
        details = dict(sources=[doc,*[d for _,d in extra]], raw=raw, normalized=val)
        if note:
            details['normalization']=note
        elif raw != val:
            raise ValueError((id,p,raw,val))
        if p.endswith('/value') and isinstance(val, (int, float)) and len(path) > 1:
            unit = resolve_pointer(record,encode_pointer((*path[:-1],'unit')))
            if unit is not UNSET:
                details.update(raw_unit=unit,normalized_unit=unit)
        evidence(bundle,kind,id,p,'verified',**details)

def ident(scheme, value, scope, authority, resolver=None):
    result = dict(scheme=scheme,value=value,scope=scope,authority=authority)
    if resolver:
        result['resolver']=resolver
    return result

def endpoint(kind,id):
    return {'record_type':kind,'record_id':id}

def source_record(name,key,identifier=None):
    result={'name':name,'record_url':fetch[key]['url']}
    if identifier:
        result['record_key']=identifier
    return result

openneuro = bundle()
ondoi='10.18112/openneuro.ds000001.v1.0.0'
add(openneuro,'dataset','ds-openneuro-balloon',
    {'title':'Balloon Analog Risk-taking Task','asset_kind':'dataset',
     'identifiers':[ident('DOI',ondoi,'version','DataCite','https://doi.org/'+ondoi)],
     'source':source_record('OpenNeuro','onapi','ds000001'),
     'version':{'label':'1.0.0','publication_year':2020},
     'agents':[{'name':'OpenNeuro','role':'publisher'}],
     'research_context':{'conditions':[{'name':'RepetitionTime','value':{'value':2.0,'unit':'s','unit_system':'SI'},
                                        'scope':'task-balloonanalogrisktask_bold.json sidecar'},
                                        {'name':'TaskName','text':'balloon analog risk task','scope':'task-balloonanalogrisktask_bold.json sidecar'}]},
     'content':{'profiles':[{'standard_id':'bids','version':'1.0.0','status':'declared'}]},
     'distributions':[{'key':'public-metadata','kind':'api','url':fetch['onapi']['url'],'scope':'DataCite DOI 元数据 JSON'},
                      {'key':'landing','kind':'landing_page','url':'https://openneuro.org/datasets/ds000001/versions/1.0.0',
                       'scope':'OpenNeuro 版本页面'}],
     'access_policy_ids':['pol-on-metadata']},
    {'/title':(source('onapi','/data/attributes/titles/0/title'),''),
     '/asset_kind':(source('onapi','/data/attributes/types/resourceTypeGeneral'),'DataCite Dataset → dataset。'),
     '/identifiers/0':(source('onapi','/data/attributes/doi'),'解析 DataCite DOI；DOI 和仓库链接均带版本；按 doi.org 规则构建 resolver。'),
     '/source':(source('onapi','/data/attributes/url'),'API 返回 OpenNeuro 版本页面；从路径取记录键，来源 URL 保留查询入口。'),
     '/version/label':(source('onapi','/data/attributes/url'),'取仓库版本 URL 的最后一段；与固定 Git tag 一致。',
                      source('onpin','/DatasetDOI')),
     '/version/publication_year':(source('onapi','/data/attributes/publicationYear'),''),
     '/agents/0':(source('onapi','/data/attributes/publisher'),'按 DataCite Publisher 映射角色。'),
     '/research_context/conditions/0':(source('onboldpin','/RepetitionTime'),'由 BIDS MRI RepetitionTime 的秒制语义映射；作用域为固定版 BOLD sidecar。'),
     '/research_context/conditions/1':(source('onboldpin','/TaskName'),'记录 BOLD sidecar 直接声明的任务名与文件作用域。'),
     '/content/profiles/0':(source('onpin','/BIDSVersion'),'标准为 BIDS，仅记录来源声明。'),
     '/distributions/0':(source('onapi','/data/attributes/doi'),'API 路由及响应均为 DataCite 元数据。'),
     '/distributions/1':(source('onapi','/data/attributes/url'),'资源落地页，非文件下载实测。'),
     '/access_policy_ids/0':(source('onapi','/data/attributes/doi'),'项目将实际同一 DOI API 访问检查置于 pol-on-metadata。')})
release_obs = {'status':'accessible','target':fetch['onapi']['url'],
               'checked_at':fetch['onapi']['retrieved_at'],'method':'http_get',
               'http_status':fetch['onapi']['status'],'detail':'免认证读取 DataCite DOI 元数据 JSON。'}
receipt = source('onapi','GET DOI API',f'HTTP {fetch["onapi"]["status"]}; {fetch["onapi"]["content_type"]}; JSON data.attributes.doi={ondoi}', 'http_response')
add(openneuro,'access_policy','pol-on-metadata',
    {'dataset_id':'ds-openneuro-balloon','scope':{'kind':'metadata','description':'DataCite DOI 元数据；检查时无须认证。'},
     'observations':[release_obs]},
    {'/dataset_id':(source('onapi','/data/attributes/doi'),'DOI 与项目内数据集 ID 明确对应。'),
     '/scope':(receipt,'取访问检查对象的实际响应范围。'),
     '/observations/0':(receipt,'根据 HTTP GET 实际响应和采集回执记录访问观察。')})
for item in openneuro['records']['evidence']:
    if item['target']['record_id']=='pol-on-metadata' and item['target']['pointer'].startswith('/observations'):
        item['basis']='direct_observation'
paperid='10.3389/fnins.2012.00080'
paper_source = source('onpin','/ReferencesAndLinks/0')
paper_title='Decreasing ventromedial prefrontal cortex activity during sequential risk-taking: An fMRI investigation of the Balloon Analogue Risk Task'
add(openneuro,'scientific_entity','pub-balloon',{'entity_kind':'literature','label':paper_title,
    'identifiers':[ident('DOI',paperid,'publication','Crossref','https://doi.org/'+paperid)]},
    {'/':(paper_source,'提取文献题名和 DOI；以原始论文 DOI 交叉核验。',
          source('onpaper','Article DOI',paperid,'section')),
     **{f'/{k}':(paper_source,'提取文献题名和 DOI；以原始论文 DOI 交叉核验。',source('onpaper','Article DOI',paperid,'section'))
        for k in ('entity_kind','label','identifiers')}})
add(openneuro,'relationship','rel-balloon-cites',
    {'subject':endpoint('dataset','ds-openneuro-balloon'),'predicate':'cites','object':endpoint('scientific_entity','pub-balloon'),
     'epistemic_type':'provenance_statement','context':{'scope':'OpenNeuro ds000001 version 1.0.0','method':'BIDS ReferencesAndLinks 明示引证。'}},
    {f'/{k}':(paper_source,'按固定版 BIDS ReferencesAndLinks 建立文献引证边，范围与 DOI 对应。',source('onpin','/DatasetDOI'))
     for k in ('subject','predicate','object','epistemic_type','context')})

on_internal=deepcopy(openneuro)
on_internal['profile']='internal'
on_internal['records']['dataset'][0]['access_policy_ids'].append('pol-on-asset')
on_internal['records']['access_policy'].append({'id':'pol-on-asset','schema_version':'0.1.0',
    'dataset_id':'ds-openneuro-balloon','scope':{'kind':'asset','description':'OpenNeuro ds000001 固定发行标签 1.0.0'}})
evidence(on_internal,'access_policy','pol-on-asset','/licenses','conflict',
         sources=[source('onpin','/License')[1],
                  source('onreadpin','README license section','This dataset is made available under the Public Domain Dedication and License','line_span')[1]],
         raw=['CC0','PDDL v1.0'],note='同标签下的两个资产层声明不一致。',
         resolution={'decision':'excluded_from_release','rationale':'两条声明指向同发行标签所携文件，权利主体与覆盖范围未获确认；开放元数据不授权训练或再分发。'})
evidence(on_internal,'dataset','ds-openneuro-balloon','/scale','missing',
         note='本次读取的 DataCite sizes 为空，未读取文件清单。',sources=[source('onapi','/data/attributes/sizes')[1]])
evidence(on_internal,'dataset','ds-openneuro-balloon','/ai_uses','insufficient',
         note='Phase 05 仅提供候选任务；来源没有这个用途的实际验证。',basis='project_design')
evidence(on_internal,'dataset','ds-openneuro-balloon','/quality','pending',
         note='README 提到 QA 的发布修订，尚无本次可复现的质量指标。')
evidence(on_internal,'dataset','ds-openneuro-balloon','/research_context/developmental_stages','not_applicable',
         note='测试记录描述任务 fMRI，未以发育阶段为其公开元数据范围。',basis='project_design')

ebird=bundle()
gid='4fa7b334-ce0d-4e88-aaae-2e0c138d049e'
clipkey='1195119796'
eid='S20491187'
gbif_count=source('gbifocc','/count')
ob_time=fetch['gbifocc']['retrieved_at']
ccurl='http://creativecommons.org/licenses/by/4.0/legalcode'
add(ebird,'dataset','ds-gbif-ebird',
    {'title':'EOD – eBird Observation Dataset','asset_kind':'dataset',
     'identifiers':[ident('DOI','10.15468/aomfnb','concept','GBIF','https://doi.org/10.15468/aomfnb'),
                    ident('repository_key',gid,'record','GBIF')],
     'source':source_record('GBIF','gbif',gid),
     'agents':[{'name':'Cornell Lab of Ornithology','role':'publisher'}],
     'research_context':{'observation_unit':'sampling event'},
     'scale':[{'metric':'records','quantity':{'value':gbif_count[0],'unit':'occurrence_record','unit_system':'project'},
               'scope':'GBIF occurrence/search filter dataset_key='+gid,'method':'api_count','as_of':ob_time}],
     'distributions':[{'key':'gbif-archive','kind':'archive_bundle',
                       'url':'https://hosted-datasets.gbif.org/ebird/ebird2025.tar.zst','scope':'GBIF 登记的 Darwin Core Archive 入口'}],
     'access_policy_ids':['pol-gbif-ebird']},
    {'/title':(source('gbif','/title'),''),
     '/asset_kind':(source('gbif','/type'),'仓库 sampling event dataset 在项目按 dataset 编目。'),
     '/identifiers/0':(source('gbif','/doi'),'DOI 指整体持续更新的 GBIF 数据集条目，本次无版本 DOI 证据。'),
     '/identifiers/1':(source('gbif','/key'),'GBIF 数据集记录键，保留来源命名范围。'),
     '/source':(source('gbif','/key'),'保留 GBIF API、名称和记录键。'),
     '/agents/0':(source('gbiforg','/title'),'GBIF 组织记录与发布数据集外键对齐。',source('gbif','/publishingOrganizationKey')),
     '/research_context/observation_unit':(source('gbif','/type'),'仅说明来源登记的抽样事件级组织方式。'),
     '/scale/0':(gbif_count,'记录 count 字段及筛选范围、计量单位、提取时点；2xx API 元数据响应。'),
     '/distributions/0':(source('gbif','/endpoints/0/url'),'仅登记为仓库提供的打包入口，不执行下载。',source('gbif','/endpoints/0/type')),
     '/access_policy_ids/0':(source('gbif','/license'),'为同一 GBIF 记录建立项目许可政策 ID。')})
add(ebird,'access_policy','pol-gbif-ebird',
    {'dataset_id':'ds-gbif-ebird','scope':{'kind':'asset','description':'GBIF 的 EOD 数据集登记范围'},
     'licenses':[{'label':'CC BY 4.0','uri':ccurl,'identifier':'CC-BY-4.0'}]},
    {f'/{k}':(source('gbif','/license'),'GBIF 记录声明 CC BY 4.0；从官方法律文本确认许可身份，动作授权不另作推断。',
               source('ccby','Legal code heading','Attribution 4.0 International','section')) for k in ('dataset_id','scope','licenses')})
add(ebird,'scientific_entity','taxon-progne-chalybea',
    {'entity_kind':'taxon','label':'Progne chalybea',
     'identifiers':[ident('repository_key','2489133','record','GBIF','https://www.gbif.org/species/2489133')],
     'terms':[{'system':'GBIF Backbone Taxonomy','term':'gbif:2489133','version':'lastInterpreted 2023-08-22T22:19:33.379+00:00; HTTP snapshot'}]},
    {'/label':(source('gbiftaxon','/canonicalName'),''),
     '/entity_kind':(source('gbiftaxon','/rank'),'来源 rank 物种，映射到 taxon。'),
     '/identifiers':(source('gbiftaxon','/key'),'数字转换为 GBIF key 字符串及解析链接。'),
     '/terms':(source('gbiftaxon','/taxonID'),'用 GBIF Backbone 来源及 lastInterpreted 字段标记此条术语快照。',
               source('gbiftaxon','/lastInterpreted'))})
add(ebird,'scientific_entity','event-ebird-s20491187',
    {'entity_kind':'sampling_event','label':eid,'identifiers':[ident('repository_key',eid,'record','eBird within GBIF dataset '+gid)]},
    {f'/{k}':(source('gbifone','/eventID'),'记录同 eBird 档案范围内的抽样事件标识；没有添加现场调查努力。',source('gbifone','/datasetKey'))
     for k in ('entity_kind','label','identifiers')})
add(ebird,'relationship','rel-ebird-taxon-detection',
    {'subject':endpoint('scientific_entity','taxon-progne-chalybea'),'predicate':'observed_in',
     'object':endpoint('scientific_entity','event-ebird-s20491187'),'epistemic_type':'field_observation',
     'context':{'scope':'GBIF occurrence 1195119796; survey date 2025-01-18',
                'method':'GBIF interpreted basisOfRecord: HUMAN_OBSERVATION',
                'sampling_event_id':'event-ebird-s20491187','occurrence_status':'detected'}},
    {'/subject':(source('gbifone','/taxonKey'),'源分类标识映射到同一知识节点。'),
     '/object':(source('gbifone','/eventID'),'按该记录的事件标识连接抽样事件。'),
     '/predicate':(source('gbifone','/basisOfRecord'),'HUMAN_OBSERVATION 映射为现场观察关系。'),
     '/epistemic_type':(source('gbifone','/basisOfRecord'),'仅填现场观察类别，保留依据的源枚举。'),
     '/context/scope':(source('gbifone','/eventDate'),'与 GBIF occurrence key 组合，限制检测证据为单条记录。',source('gbifone','/key')),
     '/context/method':(source('gbifone','/basisOfRecord'),'加解释前缀保留源枚举。'),
     '/context/sampling_event_id':(source('gbifone','/eventID'),'以抽样事件源键连接本地节点。'),
     '/context/occurrence_status':(source('gbifone','/occurrenceStatus'),'GBIF DETECTED 映射 detected，仅适用于所引用调查事件。')})

neon=bundle()
n_code='DP4.00067.001'
n_bundle='DP4.00200.001'
neon_title=source('neon','/data/productName')
neon_text=source('neon','/data/productDescription')
neon_method=source('neon','/data/productAbstract')
add(neon,'dataset','ds-neon-carbon-flux',
    {'title':'Carbon dioxide flux','asset_kind':'data_product',
     'identifiers':[ident('accession',n_code,'concept','NEON')],
     'source':source_record('NEON','neon',n_code),
     'content':{'origin_types':['computational_derivation'],'formats':[{'label':'HDF5'}],
                'generation_method':'Tower-based eddy covariance and storage estimates based on wind and CO2 measurements.'},
     'access_policy_ids':['pol-neon-nonstandalone']},
    {'/title':(neon_title,''),
     '/asset_kind':(source('neon','/data/productCategory'),'Level 4 Data Product → data_product。'),
     '/identifiers':(source('neon','/data/productCode'),'NEON 产品代码标识跨发布记录，不当成版本 DOI。'),
     '/source':(source('neon','/data/productCode'),'用 API 原始入口和产品代码。'),
     '/content/origin_types':(neon_text,'源文为根据仪器测量估算 flux，标为 computational_derivation。'),
     '/content/formats':(neon_method,'抽取产品说明明示 HDF5。'),
     '/content/generation_method':(neon_method,'简述源文 flux 计算方式并保留全文定位。'),
     '/access_policy_ids':(neon_text,'将源说明中的独立下载限制关联到该产品。')})
add(neon,'access_policy','pol-neon-nonstandalone',
    {'dataset_id':'ds-neon-carbon-flux',
     'scope':{'kind':'asset','description':'DP4.00067.001 的独立下载；源说明列为随 DP4.00200.001 发布。'},
     'access_mode':'unavailable'},
    {f'/{k}':(neon_text,'仅针对独立下载背书；保留捆绑和元数据入口的不同范围。') for k in ('dataset_id','scope','access_mode')})
bundle_doi=source('neonbundle','/data/releases/5/productDoi/url')
neon_bundle_concept={'title':'Bundled data products - eddy covariance','asset_kind':'data_product',
                     'identifiers':[ident('accession',n_bundle,'concept','NEON')],
                     'source':source_record('NEON','neonbundle',n_bundle)}
neon_bundle_sources={
    '/title':(source('neonbundle','/data/productName'),''),
    '/asset_kind':(source('neonbundle','/data/productCategory'),'NEON Data Product → data_product。'),
    '/identifiers/0':(source('neonbundle','/data/productCode'),'保留 NEON 的无版本产品号。'),
    '/source':(source('neonbundle','/data/productCode'),'保留产品 API 名称、入口和键。'),
}
add(neon,'dataset','ds-neon-eddy-bundle',neon_bundle_concept,neon_bundle_sources)
add(neon,'dataset','ds-neon-eddy-release-2026',
    {**neon_bundle_concept,'identifiers':[ident('DOI',bundle_doi[0].split('doi.org/')[1],'version','NEON',bundle_doi[0])],
     'version':{'label':'RELEASE-2026'}},
    {**neon_bundle_sources,'/identifiers/0':(bundle_doi,'从官方 RELEASE-2026 productDoi URL 提取 DOI。'),
     '/version/label':(source('neonbundle','/data/releases/5/release'),'')})
add(neon,'relationship','rel-neon-bundle',
    {'subject':endpoint('dataset','ds-neon-carbon-flux'),'predicate':'packaged_in',
     'object':endpoint('dataset','ds-neon-eddy-bundle'),'epistemic_type':'provenance_statement',
     'context':{'scope':'归包关系仅适用于产品概念层。',
                'method':'NEON 官方产品描述明确说明随 DP4.00200.001 提供。'}},
    {f'/{k}':(neon_method,'源说明中的 bundled 与 products 标识建立分发归包边；不推断确切文件或载荷。',
               source('neonbundle','/data/productCode'))
     for k in ('subject','predicate','object','epistemic_type','context')})
add(neon,'relationship','rel-neon-bundle-version',
    {'subject':endpoint('dataset','ds-neon-eddy-release-2026'),'predicate':'version_of',
     'object':endpoint('dataset','ds-neon-eddy-bundle'),'epistemic_type':'provenance_statement',
     'context':{'scope':'DP4.00200.001 的正式 RELEASE-2026',
                'method':'NEON 产品 API releases 明示该版本及其 DOI。'}},
    {f'/{k}':(source('neonbundle','/data/releases/5/release'),'由产品 API 的 releases 集合建立版本至产品概念的边。',
               source('neonbundle','/data/productCode'))
     for k in ('subject','predicate','object','epistemic_type','context')})
add(neon,'provenance','prov-neon-flux-computation',
    {'activity_kind':'computation','label':'Eddy covariance flux estimation',
     'outputs':[endpoint('dataset','ds-neon-carbon-flux')],
     'agents':[{'name':'Terrestrial Instrument System (TIS)','role':'responsible_team'}],
     'method':'Eddy covariance with vertical wind velocity and CO2 concentration plus tower-profile storage flux.'},
    {'/activity_kind':(neon_method,'由 described estimation 映射到 computation。'),
     '/label':(neon_method,'抽取方法名称。'),
     '/outputs':(neon_method,'NEON 产品说明支持该计算生成产品中的通量估计。'),
     '/agents':(source('neon','/data/productScienceTeam'),'直接保留来源登记的科学团队。'),
     '/method':(neon_method,'保留源叙述中的核心计算方法。')})

bio=bundle()
study_title=source('biostudy','/section/attributes/0/value')
study_desc=source('biostudy','/section/attributes/3/value')
add(bio,'dataset','ds-emtab-mouse-gastrulation',
    {'title':study_title[0],'asset_kind':'dataset',
     'identifiers':[ident('accession','E-MTAB-6967','record','EMBL-EBI ArrayExpress')],
     'source':source_record('EMBL-EBI ArrayExpress','biostudy','E-MTAB-6967'),
     'version':{'release_date':'2018-12-05'},
     'research_context':{'study_design':'Time course during mouse gastrulation and organogenesis',
                         'observation_unit':'single cell','temporal_scope':'embryonic days 6.5 to 8.5'}},
    {'/title':(study_title,''),
     '/asset_kind':(source('biostudy','/accno'),'ArrayExpress 实验数据提交登记为 dataset。'),
     '/identifiers':(source('biostudy','/accno'),'EMBL-EBI ArrayExpress 的 accession。'),
     '/source':(source('biostudy','/accno'),'保留登记 API 和 accession。'),
     '/version/release_date':(source('biostudy','/attributes/1/value'),''),
     '/research_context/study_design':(study_desc,'用来源全文简述研究设计和发育时窗。'),
     '/research_context/observation_unit':(source('biostudy','/section/attributes/1/value'),'仓库 Study type 明确说明来自 single cells。'),
     '/research_context/temporal_scope':(study_desc,'按原始元数据的胚胎发育日保留本地时段。')})
bio_doi='10.1038/s41586-019-0933-9'
bio_paper=source('biostudy','/section/subsections/5/attributes/2/value')
add(bio,'scientific_entity','pub-mouse-gastrulation',
    {'entity_kind':'literature','label':'A single-cell molecular map of mouse gastrulation and early organogenesis.',
     'identifiers':[ident('DOI',bio_doi,'publication','Crossref','https://doi.org/'+bio_doi)]},
    {'/entity_kind':(source('biostudy','/section/subsections/5/type'),'Publication 映射到 literature。'),
     '/label':(source('biopublication','/resultList/result/0/title'),''),
     '/identifiers':(bio_paper,'取 BioStudies 的论文 DOI，与 Europe PMC 交叉核验。',
                     source('biopublication','/resultList/result/0/doi'))})
add(bio,'relationship','rel-mouse-cites',
    {'subject':endpoint('dataset','ds-emtab-mouse-gastrulation'),'predicate':'cites',
     'object':endpoint('scientific_entity','pub-mouse-gastrulation'),'epistemic_type':'provenance_statement',
     'context':{'scope':'ArrayExpress E-MTAB-6967 项目及研究论文','method':'BioStudies section.subsections Publication'}},
    {f'/{k}':(bio_paper,'项目提交记录的 Publication 对象直接连接关联论文。',source('biostudy','/accno'))
     for k in ('subject','predicate','object','epistemic_type','context')})

bio_internal=deepcopy(bio)
bio_internal['profile']='internal'
evidence(bio_internal,'dataset','ds-emtab-mouse-gastrulation','/research_context/developmental_stages','unavailable',
         note='Phase 05 指出 HCA 项目标签与胚胎描述可能冲突。当前 HCA dcp49 项目端点返回 404，无法复核该标签。BioStudies 仅发布独立支持的日龄时窗，不将 HCA adult 或具体术语补入。',
         basis='direct_observation',sources=[source('hca','GET HCA Azul projects/{project}?catalog=dcp49','HTTP 404 on requested HCA catalog endpoint','http_response')[1]])

zip_path=next(Path('/workspace/attachments').glob('*/Phase05_AE_Data_Demand_Research_V0.2.zip'))
with zipfile.ZipFile(zip_path) as archive:
    if archive.testzip():
        raise ValueError('Phase 05 ZIP member CRC failure')
    entry='phase05_batch02/data_demand_registry_v0.2.csv'
    csv_bytes=archive.read(entry)
    candidates=list(csv.DictReader(io.StringIO(csv_bytes.decode('utf-8-sig'))))
    assert len(candidates)==len({c['demand_id'] for c in candidates})==698
    phase05_themes = {
        'DREQ-0168':(['openneuro_release','openneuro_internal'],'试次、任务与扫描时序用于设计条件和范围，未证实行为试次数或匹配键。'),
        'DREQ-0216':(['ebird_release'],'调查事件与分类单元关联，仅纳入一条有证据的出现记录。'),
        'DREQ-0237':(['ebird_release'],'检测状态与调查努力分别处理，测试数据只支持一个已检测记录。'),
        'DREQ-0240':(['neon_release'],'区分通量推导、实测输入、产品粒度及捆绑。'),
        'DREQ-0128':(['biostudies_release','biostudies_internal'],'独立读取胚胎日龄，关联文献，保留上游发展阶段标签的不可复核状态。'),
    }
    candidate_records=[]
    for index,row in enumerate(candidates, start=2):
        if row['demand_id'] in phase05_themes:
            related, points=phase05_themes[row['demand_id']]
            candidate_records.append({**{k:row[k] for k in ['demand_id','name_zh','name_en','observation_unit','scientific_context','ai_tasks_candidate']},
                                      'csv_record_line':index,'fixture_ids':related,'test_selection_rationale':points})

knowledge=bundle('internal')
for key,kind in [('example-sample','sample'),('example-parent-sample','sample'),
                 ('example-experiment','experiment'),('example-model','model'),('example-term','ontology_term')]:
    node={'id':key,'schema_version':'0.1.0','entity_kind':kind,
          'label':'Synthetic validation control: '+kind,
          'identifiers':[ident('repository_key',key,'record','synthetic-validation-fixture')]}
    if key=='example-sample':
        node['sample_context']={'parent_sample_id':'example-parent-sample','specimen_role':'aliquot'}
    knowledge['records']['scientific_entity'].append(node)
for pred,epi in [('associated_with','scientific_association'),('causes','causal_assertion'),
                 ('measured_in','experimental_measurement'),('predicts','model_prediction'),
                 ('curated_link','human_curation'),('inferred_from','statistical_inference')]:
    key=pred.replace('_','-')
    context={'scope':'Synthetic test fixture','method':'Structural test only',
             'experiment_id':'example-experiment','sample_id':'example-sample','model_id':'example-model'}
    knowledge['records']['relationship'].append({'id':'example-'+key,'schema_version':'0.1.0',
        'subject':endpoint('scientific_entity','example-sample'),'object':endpoint('scientific_entity','example-term'),
        'predicate':pred,'epistemic_type':epi,'context':context})

fixtures={'openneuro_release':openneuro,'openneuro_internal':on_internal,'ebird_release':ebird,
          'neon_release':neon,'biostudies_release':bio,'biostudies_internal':bio_internal,
          'synthetic_knowledge_shapes_internal':knowledge}
cases=[dict(id=x,fixture=x,expected_codes=[]) for x in fixtures]
D='/records/dataset/0'
E='/records/evidence'
R='/records/relationship/0'
A='/records/access_policy/0'
P='/records/provenance/0'
def test(id,fixture,changes,expected):
    cases.append(dict(id=id,fixture=fixture,changes=[{'operation':op,'pointer':p,**({'value':v[0]} if v else {})}
                                  for op,p,*v in changes],expected_codes=expected))

test('missing-original-evidence','openneuro_release',[('remove',E+'/0')],['missing_evidence'])
test('changed-title-rejected','openneuro_release',[('set',D+'/title','Different title')],['evidence_value'])
test('wrong-relative-pointer','openneuro_release',[('set',E+'/0/target/pointer','/identifiers/00/value')],['evidence_value','missing_evidence'])
test('project-design-cannot-be-released','openneuro_release',[('set',E+'/0/basis','project_design')],['release_evidence','missing_evidence'])
test('phase05-attachment-not-source-of-fact','openneuro_release',[('set',E+'/0/sources/0/source_kind','project_attachment')],['release_evidence'])
test('invalid-date','openneuro_release',[('set',E+'/0/reviewed_at','2026-14-99T99:00:00Z')],['schema'])
test('review-before-retrieval','openneuro_release',[('set',E+'/0/reviewed_at','2020-01-01T00:00:00Z')],['time_order'])
test('changed-raw-without-transform','openneuro_release',[('set',E+'/0/raw','Different source text')],['normalization'])
value_idx=next(i for i,e in enumerate(openneuro['records']['evidence']) if e['target']['pointer'].endswith('/value') and 'normalized_unit' in e)
test('normalized-unit-mismatch','openneuro_release',[('set',E+f'/{value_idx}/normalized_unit','ms')],['evidence_unit'])
test('license-conflict-cannot-enter-release','openneuro_internal',[('set','/profile','release')],['empty_release_policy','release_evidence','missing_evidence'])
test('schema-rejects-disguised-causal-claim','ebird_release',[('set',R+'/predicate','causes')],['schema'])
test('undocumented-absence-is-not-detection','ebird_release',[('set',R+'/context/occurrence_status','not_detected')],['evidence_value'])
test('occurrence-cannot-move-to-ungrounded-event','ebird_release',[('set',R+'/context/sampling_event_id','unknown-event')],['reference','occurrence_scope','evidence_value'])
test('archive-url-is-not-download-verification','ebird_release',[('set',A+'/observations',[{'status':'accessible','target':'https://hosted-datasets.gbif.org/ebird/ebird2025.tar.zst',
    'checked_at':now,'method':'http_get','http_status':200}])],['missing_evidence'])
test('synthetic-training-approval-rejected','ebird_release',[('set',A+'/restrictions',[{'action':'training','determination':'permitted','clause':'Invented approval','authority_url':ccurl}])],['missing_evidence'])
test('bundling-cannot-infer-derivation','neon_release',[('set',R+'/predicate','derived_from')],['evidence_value'])
test('provenance-missing-endpoint','neon_release',[('set',P+'/outputs/0/record_id','unknown-asset')],['reference','evidence_value'])
test('derived-cycle','neon_release',[('set',R+'/predicate','derived_from'),('set',R+'/object/record_id','ds-neon-carbon-flux')],['derivation_cycle','evidence_value'])
test('undefined-standard','openneuro_release',[('set',D+'/content/profiles/0/standard_id','unregistered-standard')],['unknown_standard','evidence_value'])
test('invented-a-classification','openneuro_release',[('set',D+'/classification',[{'scheme':'A','code':'DREQ-0168','scheme_version':'invented'}])],['schema'])
test('proposed-ai-use-release-rejected','biostudies_release',[('set',D+'/ai_uses',[{'purpose':'training','role':'input','qualification':'proposed','context':'Synthetic proposed use'}])],['proposed_ai_use','missing_evidence'])
test('internal-hca-unavailability-is-not-a-publishable-fact','biostudies_internal',[('set','/profile','release')],['release_evidence'])

test('no-model-for-prediction','synthetic_knowledge_shapes_internal',
     [('remove','/records/relationship/3/context/model_id')],['schema'])
test('sample-parent-cycle','synthetic_knowledge_shapes_internal',
     [('set','/records/scientific_entity/1/sample_context',{'parent_sample_id':'example-sample'})],['sample_cycle'])
test('rights-conflict-cannot-be-silently-selected','openneuro_internal',
     [('set','/records/access_policy/1/licenses',[{'label':'CC0'}]),('set','/profile','release')],
     ['release_evidence','missing_evidence','unresolved_conflict'])
test('primary-selection-requires-review-record','openneuro_internal',
     [('set',E+'/0/resolution',{'decision':'selected_primary','rationale':'Synthetic testing only'})],['conflict_resolution'])
test('conflicting-usage-terms','ebird_release',
     [('set',A+'/restrictions',
       [{'action':'redistribution','determination':item,'clause':'Synthetic control','authority_url':ccurl}
        for item in ('permitted','prohibited')])],['missing_evidence','policy_conflict'])
test('invalid-transport-host','openneuro_release',[('set',D+'/distributions/0/url','https://:123')],['schema'])

dump_json(OUT/'validation_cases.json',{
    'fixtures_version':'0.1.0',
    'fixture_profiles':{'internal':'允许保留证据处理轨迹。synthetic_knowledge_shapes_internal 仅用合成节点检查类型。',
                        'release':'真实资源的正式元数据形态样例，逐叶验证。所有命名的变更步骤均为测试对照。'},
    'attachment':{'filename':zip_path.name,'sha256':hashlib.sha256(zip_path.read_bytes()).hexdigest(),
                  'entry':entry,'entry_sha256':hashlib.sha256(csv_bytes).hexdigest(),
                  'verified_unique_candidate_count':len(candidates),'candidate_samples':candidate_records,
                  'usage':'压缩包只读；候选需求仅决定测试重点和上下文，不是正式数据类型或许可、质量及科学断言的证据。'},
    'fixture_source_receipts':{key:fetch[key] for key in sorted(used_sources)},
    'fixtures':fixtures,'cases':cases,
})
