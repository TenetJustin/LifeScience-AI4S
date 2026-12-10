import csv
from pathlib import Path
import gzip
import json
import re
from html import unescape

TMP = Path('/tmp/phase07a')
OUT = Path('/workspace/phase07a')
fetch = json.loads((TMP/'fetch.json').read_text())
entries = []
mappings = []

def mark(key, locator, proof):
    data = fetch[key]
    raw = (TMP/(key+'.raw')).read_bytes()
    content = (gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw).decode(errors='replace')
    clean = re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', content)))
    normalized = re.sub(r'\s+', ' ', unescape(proof))
    if normalized.lower() not in content.lower() and normalized.lower() not in clean.lower():
        raise ValueError((key, proof))
    return {'source_id': key, **data, 'locator': locator, 'verified_excerpt': proof}

def add(id, title, owner, kind, ver, ver_type, purpose, scope, hierarchy, obligation, ids, limits, sources, fields):
    facts = [mark(*v) for v in sources]
    items = []
    for path, description, cardinality, key, locate, target, level, rule, loss in fields:
        fact = next(v for v in facts if v['source_id'] == key)
        items.append(dict(field=path, definition=description, constraint=cardinality,
                          evidence={'source_id':key,'locator':locate}))
        mappings.append(dict(standard_id=id,standard_version=ver,external_field=path,external_constraint=cardinality,
                             local_field=target,mapping=level,conversion=rule,loss_or_condition=loss,
                             evidence_url=fact['url'],evidence_locator=locate))
    entries.append(dict(id=id,name=title,authority=owner,category=kind,applicable_version=ver,
                        version_basis=ver_type,purpose=purpose,scope=scope,hierarchy=hierarchy,
                        obligations=obligation,identifiers=ids,limitations=limits,
                        official_url=facts[0]['url'],evidence=facts,field_definitions=items))

add('fair','FAIR Guiding Principles','Wilkinson 等','principles','2016 原则论文','original_paper',
    '使数字对象可发现、可访问、可互操作、可复用，强调机器行动能力。','通用数据与元数据。',
    'F、A、I、R 四组原则；A1、R1 等具有子项。','原则没有字段级必填或通用验证器。',
    'F1 全球唯一且持久的标识；F3 元数据显式含其所描述数据的标识。','FAIR 允许适当认证授权，不代表开放或训练许可。',
    [('fair','Box 2 The FAIR Guiding Principles; DOI 10.1038/sdata.2016.18','The FAIR Guiding Principles')],
    [
    ('F1/F3','数据和元数据使用持久标识，元数据明确引用资产标识。','原则','fair','Box 2, F1 and F3','dataset:/identifiers/*','partial','标注标识作用域与机构。','持久性和可解析性另行核验。'),
    ('A1/A2','标准协议获取对象，元数据在数据不可用后可继续访问。','原则','fair','Box 2, A1 and A2','access_policy:/observations/*','partial','检查有范围与时点的端点。','持久保留属于平台运营。'),
    ('I1/I3','使用共享语言以及具限定语义的关联。','原则','fair','Box 2, I1 and I3','relationship:/predicate','partial','按谓词及上下文输出关联。','本地谓词需要互操作映射。'),
    ('R1.1/R1.2','明确可访问的使用许可并记录详细溯源。','原则','fair','Box 2, R1.1 and R1.2','access_policy:/licenses/*|provenance:/activity_kind','partial','许可与处理活动分别发布。','许可证不推导额外训练授权。'),
    ])
add('datacite','DataCite Metadata Schema','DataCite Metadata Working Group','citation_schema','4.7','release_2026-03-03',
    '支撑科研资源 DOI 注册、查找、引证与互联。','研究数据、软件及其他注册对象。',
    'resource 根→顶级属性→重复元素与子属性。','六个 Mandatory 顶级属性，加条件及重复约束；按对应版本的文档与 XSD 验证。',
    'Identifier 使用 DOI；alternateIdentifier 和 relatedIdentifier 显式记录体系与角色。','引证元数据不足以推出数据访问、学科实验上下文或许可证适用性。',
    [('dc47','Release header and documentation','Released 3 Mar 2026'),('dcx','XML XSD: resource/xs:all','name="publicationYear"'),('datacite','Schema landing','Schema 4.7'),('dcversiondoc','Version update, new subproperties','relationTypeInformation')],
    [
    ('Identifier','注册资源的 DOI。','1 Mandatory','dcx','resource/identifier','dataset:/identifiers/*','direct','scheme=DOI，区分概念 DOI 和版本 DOI。','内部 ID 另存。'),
    ('Creator','有序作者及其名称和可选机构标识。','1..n Mandatory','dcx','resource/creators/creator','dataset:/agents/*','partial','role=creator，保留源序和 ORCID。','无角色细分时保留原始片段。'),
    ('Title','资源一个或多个标题。','1..n Mandatory','dcx','resource/titles/title','dataset:/title','partial','选明确的主标题。','替代标题、语言和类型保留在来源证据中。'),
    ('Publisher','使资源可用的发布实体。','1 Mandatory','dcx','resource/publisher','dataset:/agents/*','direct','role=publisher，解析可用 ROR。','不与著者合并。'),
    ('PublicationYear','可公开取得的年份。','1 Mandatory','dcx','resource/publicationYear','dataset:/version/publication_year','direct','保留来源的四位年份，精确发布日期另给。','不补造月日。'),
    ('ResourceType','通用枚举加可选细化标签。','1 Mandatory','dcx','resource/resourceType','dataset:/asset_kind','conditional','对已定义的资产种类做受控映射。','自由文本或其他资源留在原资料。'),
    ('Version','对象版本标签。','0..1 Optional','dcx','resource/version','dataset:/version/label','direct','保留版本原文。','版本标签不一定与 DOI 批次相同。'),
    ('Rights','许可证或权利声明。','0..n Optional','dcx','resource/rightsList/rights','access_policy:/licenses/*','conditional','确认适用范围后映射 URI 或许可标识。','无条目不表示开放。'),
    ('RelatedIdentifier','带 relationType 的相关资源标识。','0..n Recommended','dcx','resource/relatedIdentifiers/relatedIdentifier','relationship:/predicate','conditional','按关系类型和方向生成边。','实验因果与引证关系分离。'),
    ])
add('dcat','W3C Data Catalog Vocabulary','W3C','rdf_vocabulary','DCAT 3','recommendation_2024-08-22',
    '统一 RDF 数据目录、分发、API 和版本系列描述。','数据目录、数据资产、分发与数据服务。',
    'Catalog→Dataset/DatasetSeries、Distribution、DataService；CatalogRecord 可表达编目描述本身。',
    'RDF 词表定义域、值域与约束；项目实际必填由应用剖面确定。','资源用 IRI 或 dct:identifier；描述符和分发可独立识别。',
    '分发 accessURL 存在只声明入口；各司法辖区剖面不能直接互认。',
    [('dcat','W3C recommendation header, §§ 6, 11–12','2024-08-22')],
    [
    ('dcat:Dataset','由一个主体发布或管理的数据集合。','应用剖面决定','dcat','§6 Class: Dataset','dataset:/asset_kind','partial','映射数据集、集合或数据产品。','目录记录身份需另解。'),
    ('dcat:distribution / dcat:accessURL','表现形式和可访问资源的入口。','应用剖面决定','dcat','§6 Distribution: access URL','dataset:/distributions/*','partial','保留分发身份并映射入口类型。','不能替代可达实测。'),
    ('dcat:downloadURL / dcat:accessService','直接下载入口或访问服务。','应用剖面决定','dcat','§6 Distribution: download URL and access service','dataset:/distributions/*','conditional','按链接所指粒度标注 download 或 api。','应用页面不等于下载。'),
    ('dct:license / dct:accessRights','许可与访问权利，按资源范围陈述。','应用剖面决定','dcat','§6 Resource/Distribution rights','access_policy:/licenses/*|access_policy:/access_mode','partial','保持资产或分发级粒度。','缺少动作级授权及实测。'),
    ('dcat:version / dcat:previousVersion','版本标签、上一版本。','应用剖面决定','dcat','§11 Versioning','dataset:/version/label|dataset:/version/supersedes/*','partial','对齐版本节点与上游版本 ID。','版本关系不等同加工。'),
    ])
add('prov','W3C PROV','W3C','provenance_model','PROV-DM / PROV-O 2013-04-30','recommendations',
    '在系统间表达实体、活动、主体和可追踪生成。','任意数字对象、现实对象或处理活动。',
    'Entity/Activity/Agent 与 Usage、Generation、Derivation、Association 等，有限定关系可补角色、时间及计划。',
    '可选性和一致性按 PROV 数据模型与约束检查，不能以 RDF 缺失断言推断否定。',
    'PROV-DM 标识符；PROV-O 用 IRI 指明节点和属性。','加工血缘区别于科学因果与质量或真实性背书。',
    [('prov','Recommendation and Core Structures','30 April 2013'),('provo','Recommendation PROV-O, terms','qualifiedGeneration')],
    [
    ('prov:Activity','产生、使用或改变实体的过程。','活动说明可限定时段','provo','Starting Point terms Activity','provenance:/activity_kind','partial','保留方法、主体和运行标识。','活动类型为本项目枚举。'),
    ('prov:used / prov:wasGeneratedBy','活动使用实体，以及实体由活动生成。','方向性','provo','Properties used and wasGeneratedBy','provenance:/inputs/*|provenance:/outputs/*','direct','统一以活动为中心保存输入输出。','原关系限定项需要映射到相应活动上下文。'),
    ('prov:wasDerivedFrom / prov:wasRevisionOf','实体间衍生或修订。','方向性','prov','Derivation; A Revision','relationship:/predicate','conditional','分别映射衍生与版本。','修订不说明所有中间步骤。'),
    ('prov:wasAssociatedWith','agent 对活动承担责任。','可有角色与 plan','provo','qualifiedAssociation','provenance:/agents/*','partial','保留责任人和角色。','完整 Plan 对象可保留源记录。'),
    ])
add('bioschemas','Bioschemas Dataset profile','Bioschemas Community','schema_org_profile','Dataset 1.0-RELEASE','release_2022-07-12',
    '基于 Schema.org 提升生物科学资源的网页发现和机器索引。','用于生物数据集的结构化页面标记。',
    'JSON-LD Dataset 节点；Distribution 等 Schema.org 对象；各 Profile 有独立版本和边界。',
    '按 Profile 的 Minimum、Recommended、Optional 边际性与 ONE/MANY 基数。',
    'JSON-LD @id 与 identifier。','网页发布标记不表达详细实验条件、权利裁决或全量溯源。',
    [('bioschemas','Version header and full specification','1.0-RELEASE (12 July 2022)')],
    [
    ('name','数据集名称。','Minimum / ONE','bioschemas','Full specification: name','dataset:/title','direct','直接复用发布名称。','保持主名称语言。'),
    ('description','资源内容及目的。','Minimum / ONE','bioschemas','Full specification: description','dataset:/description','direct','保留所标记的描述。','不能提供摘要未写出的科学事实。'),
    ('identifier','数据集标识。','Minimum / MANY','bioschemas','Full specification: identifier','dataset:/identifiers/*','conditional','保留 DOI、仓库登录号或其他明确体系。','@id 与 identifier 不一定同指粒度。'),
    ('license','资源许可的 URL 或 CreativeWork。','Minimum / ONE','bioschemas','Full specification: license; 1.0 change log','access_policy:/licenses/*','partial','保留许可 URI 与资料范围。','复用权不从页面访问状态推断。'),
    ('distribution','数据集的可下载形式。','Recommended / MANY','bioschemas','Full specification: distribution','dataset:/distributions/*','partial','保留 DataDownload 类型和 contentUrl。','通用入口不可自动映射为可下载形式。'),
    ])
add('isa','ISA Metadata Framework','ISA Community','experimental_model','ISA Model/Serialization 1.0; isa-specs v1.1','model_and_documentation_release',
    '表达多组学及多种技术实验的研究设计、材料及数据生成。','项目、研究、检验、样本、协议、过程及相关文件。',
    'Investigation→Study→Assay；材料和数据节点经过程连接，可含分支。',
    '按 ISA-JSON 对象的 schema 或 ISA-Tab 文件及表头约束，两个序列化有独立表示规则。',
    'ISA-JSON @id 及各对象 identifier；ISA-Tab 样本、协议、文件等名称用于跨表连接。',
    '横向整合 ISA 需要保留重复、处理步骤及样本身份；对应组学还需专业剖面。',
    [('isarepos','Release v1.1 and recommended citation','minor update to v1.0'),('isa','ISA Abstract Model','Investigation'),('isajson','ISA-JSON serialization','processSequence'),('isaref','ISA-Tab Study and Assay serializations','Sample Name')],
    [
    ('Investigation / Study / Assay','项目、较细粒度研究与实验技术测定。','结构规则见序列化','isa','ISA Abstract Model','scientific_entity:/entity_kind|dataset:/research_context/study_design','partial','建立实验节点并保留 ISA 对象粒度。','通用资产记录不完整回写 ISA。'),
    ('materials.samples / Sample Name','研究样本与上下游过程引用。','随文件及对象类型','isajson','Study / Materials','scientific_entity:/sample_context','partial','对样本发稳定 ID，保持源名与作用域。','旧表样本名不可跨研究直接拼接。'),
    ('processSequence / executesProtocol','材料经过的协议与活动。','随对象或流程','isajson','Process object and processSequence','provenance:/method|provenance:/inputs/*|provenance:/outputs/*','partial','展开为有方向的输入输出。','保留实际参数和引用。'),
    ('Characteristics / Factor Value','材料性质及实验因素取值。','模板决定','isaref','Study and Assay files / column rules','dataset:/research_context/conditions/*','partial','区分参数、设计因素、描述性属性。','不同层级不要合并。'),
    ])
add('obi','Ontology for Biomedical Investigations','OBI Consortium','ontology','v2026-11-03','release_api_and_owl_versionIRI',
    '统一表示生物医学研究中计划过程、实验测量、输入产物和目标。','实验、测定、仪器及研究过程语义。',
    'OWL 类、公理、关系、导入本体；以计划过程、材料等语义组织。',
    'OWL 公理用于推理，数据记录必填由 ISA 或项目剖面规定。','OBI 编号，OBO PURL 与带日期的 ontology versionIRI。',
    '不能用术语出现代替实验执行证据；OWL 开放世界与本项目闭世界校验不同。',
    [('obir','GitHub release tag','v2026-11-03'),('obipin','OWL ontology header and classes','http://purl.obolibrary.org/obo/obi/2026-11-03/obi.owl')],
    [
    ('OBI:0000070','assay，有具体目的的实验测定语义。','词项/OWL 公理','obipin','OWL class OBI_0000070','dataset:/research_context/protocols/*','conditional','用 OBI 受控术语标明测定。','不要把类作为测定的具体实例。'),
    ('OBI:0000011','planned process。','词项/OWL 公理','obipin','OWL class OBI_0000011','provenance:/activity_kind','partial','具体活动对应有源证据的术语。','项目枚举无法保留完整 OWL 公理。'),
    ('OBI:0000293 / OBI:0000299','has specified input / output。','对象性质','obipin','OWL ObjectProperty OBI_0000293 and OBI_0000299','provenance:/inputs/*|provenance:/outputs/*','partial','在语义满足时映射过程端点。','一般性项目边可能缺少 specified 的限定。'),
    ])
add('edam','EMBRACE Data and Methods ontology (EDAM)','EDAM maintainers','ontology','1.25.20260626T1230Z','release_api_and_owl_versionIRI',
    '给生命科学数据、格式、工具操作及主题提供机器可读词汇。','生物信息流程、数据内容和文件格式。',
    'Topic、Operation、Data（含 Identifier）、Format 等主要分支。',
    '词项与语义关系；字段基数由采用该本体的应用剖面定义。','EDAM 词项以 namespace + 类型和编号稳定识别。',
    'EDAM 缺少项目的样本事实及用途授权；Format 与 Data 分开判断。',
    [('edamr','Release tag and official download','1.25.20260626T1230Z'),('edamasset','Ontology header and idspace branches','http://edamontology.org/EDAM_1.25-20260626T1230Z')],
    [
    ('EDAM data','计算所使用或产生的数据类别。','词项可多值','edamasset','EDAM_data idspace','dataset:/content/modalities/*','conditional','仅对已证实、相符的数据含义映射。','Data 类粒度可能不同于模态。'),
    ('EDAM format','文件的表示与编码格式。','词项可多值','edamasset','EDAM_format idspace','dataset:/content/formats/*/profile','direct','格式 URI 与版本一起保留。','不从扩展名断言实际格式。'),
    ('EDAM operation','处理操作类别。','词项可多值','edamasset','EDAM_operation idspace','provenance:/operation_terms/*','direct','保留术语 ID 与版本。','操作图需要结合活动及输入输出。'),
    ('EDAM topic','具层级的学术或分析主题。','词项可多值','edamasset','EDAM_topic idspace','','retain_source','可供检索索引。','不注入正式 A/E 编码。'),
    ])
add('ncbitaxon','NCBI Taxonomy','NCBI','taxonomy','taxdmp_2026-12-01 (recommended dated snapshot)','archive_index_and_download_documentation',
    '为生物资源组织种名、同义词与谱系。','与 INSDC 及 NCBI 库记录关联的分类单元。',
    'nodes 父子关系、names 附名称类、merged/delnodes 处理变更；rank 明确而非固定深度。',
    'taxdump 行结构约束；不规定资产字段必填。','整数 TaxId 与 NCBITaxon CURIE；合并 ID 跟踪；使用下载快照标识。',
    '分类命名会变；同义名搜索不能单独证明样本身份；不以 API 上传时间代替分类快照。',
    [('taxdump','NCBI taxdump readme nodes/names files','merged.dmp'),('taxarchive','NCBI monthly archive listing, classic taxdump','taxdmp_2026-12-01.zip')],
    [
    ('nodes.dmp: tax_id','分类节点的标识。','每行一 ID','taxdump','nodes.dmp column list','scientific_entity:/identifiers/*','direct','保留 TaxId 和作用域。','另行记录快照。'),
    ('nodes.dmp: parent tax_id, rank','父节点标识与等级。','每节点结构字段','taxdump','nodes.dmp column list','','retain_source','保留源谱系供版本解析。','不写入 A/E 树。'),
    ('names.dmp: name_txt, name class','节点的科学名或其他名称类型。','每 TaxId 可多行','taxdump','names.dmp column list','scientific_entity:/label','partial','优先标示为 scientific name 的名称，并保留来源类型。','替代名仍存在于快照。'),
    ('merged.dmp / delnodes.dmp','旧到新或删除的 TaxId。','记录以变更为准','taxdump','merged.dmp and delnodes.dmp','','retain_source','建立迁移审计，避免静默替换。','当前通用记录不携带整个历史图。'),
    ])
add('go','Gene Ontology','Gene Ontology Consortium','ontology','releases/2026-07-26 (go-basic)','observed_OBO_header',
    '描述基因产物相关功能、过程及细胞位置。','基因功能术语及具证据的注释。',
    'molecular function、biological process、cellular component 三个方面，各自为具有多种关系的图。',
    '本体定义 term；GO 注释格式另有参考文献、证据代码与其余列要求。','GO:NNNNNNN；独立标识基因产物与术语。',
    'GO ID 不等于基因 ID；gobasic 只选用部分图关系；注释不能直接推断因果。',
    [('go','OBO header and term stanzas','data-version: releases/2026-07-26'),('gohome2','Ontology Documentation','molecular function')],
    [
    ('Term.id / name','术语 ID 和展示名称。','每术语一个主 ID','go','[Term] stanza id/name','scientific_entity:/terms/*','direct','按术语版本固定 ID 与 label。','标签同名时用 ID 区分。'),
    ('Term.namespace','三个 GO 方面之一。','每术语一个','go','[Term] namespace','scientific_entity:/entity_kind','conditional','仅 biological_process 可统一为同名实体类别，其他按本体术语。','方面仍从 term 回查。'),
    ('Term.is_a / relationship','图中的层次或其他明示关系。','零至多','gohome2','GO relations and ontology structure','relationship:/external_predicate','conditional','明确谓词和方向并提供源证。','勿把 part_of 等同 is_a。'),
    ])
add('mesh','Medical Subject Headings','NLM','thesaurus','2026 production; 2027 separately displayed','observed_NLM_notice',
    '对生物医学文献进行主题标引、检索与分面。','主题 Descriptor、Qualifiers 和 Supplementary Concept Records。',
    '描述词可进入多个编号树路径；Supplementary Concept 映射到描述词。',
    '描述词记录结构与年度发布文件约束；不规定资产字段必填。','MeSH Unique ID（如 D 编号），树号表达位置。',
    '检索主题不等于科学实体身份；树号及主题关联可跨年变化。',
    [('mesh','MeSH homepage, production and previews','2026 MeSH files are now in production'),('meshtree','Tree structure introduction','tree')],
    [
    ('DescriptorUI / DescriptorName','描述词唯一 ID 与受控名称。','每 Descriptor 一个主标识','mesh','MeSH tools / Descriptor records','scientific_entity:/terms/*','partial','对主题建立带版次的术语注释。','检索主题不等于等价科学实体。'),
    ('TreeNumber','主题的一个或多个树位置。','可多值','meshtree','Tree structure / positions','','retain_source','树号仅作为源记录上下文，version 保存版次。','树号不得作为稳定 ID 或 A/E 分类。'),
    ('Qualifier / Supplementary Concept','限定文献主题的方面，或用于描述特定概念。','按记录类','mesh','MeSH vocabularies and data','scientific_entity:/terms/*','conditional','保存词项记录类与 ID。','不能以同名自动合并词项。'),
    ])
add('uberon','Uberon','OBO Phenotype Ontology maintainers','ontology','v2026-11-05','release_api',
    '跨物种表达解剖实体、结构及映射关系。','后生动物等解剖组织、器官、系统与发育相关结构。',
    'OWL 类、关系及物种约束；术语可因交叉引用连接物种专有本体。',
    '本体公理不自动变成资产字段必填。','UBERON CURIE 和 OBO PURL；以日期版本固定解释。',
    '器官等价性、物种适用性及发育阶段须通过证据和约束确定。',
    [('uberon','Release API tag_name','v2026-11-05'),('uberonhome','Uberon official introduction','anatomy')],
    [
    ('UBERON term ID/name','解剖实体 ID 与名称。','每主词项一 ID','uberonhome','ontology overview terms','scientific_entity:/terms/*','direct','以 anatomy 节点和带版本术语表达。','保留原始解剖标签。'),
    ('is_a / part_of','解剖分组及组成关系。','可多条','uberonhome','ontology and browser entry points','relationship:/external_predicate','conditional','保留精确方向和角色。','不把上层术语当作直接采样组织。'),
    ('xref / taxon constraints','相关本体引用及分类单元适用范围。','按术语公理','uberon','Release notes Mappings removed; Obsoletions','relationship:/context/scope','partial','保留种属语境及映射限定。','交叉引用本身不能作等价映射。'),
    ])
add('cl','Cell Ontology','Cell Ontology Consortium','ontology','v2026-11-13','release_api',
    '统一跨研究的细胞类型术语。','细胞类型注释与研究样本元数据。',
    'OWL 的细胞类与相关术语关系；包含持续维护的人类、动物等类型。',
    '词汇或公理；标注要求和证据强度由具体数据剖面规定。','CL CURIE 与 OBO PURL，跟踪 obsolete 和替代说明。',
    '细胞类型、瞬时状态、分化阶段和模型分类置信度应分离。',
    [('cl','Release API tag_name','v2026-11-13'),('clhome','Cell Ontology overview','cell types')],
    [
    ('CL ID/name','标准细胞类型名称与持久语义标识。','每主词项一 ID','clhome','Ontology and scope','scientific_entity:/terms/*','direct','映射 cell_type 节点，锁定术语版本。','细胞是样本个体时另存样本 ID。'),
    ('class parent','细胞类的层级关系。','零至多','cl','Release notes subclass counts','relationship:/external_predicate','conditional','证据核验父类和版本。','不同类别的组成关系不能折叠成继承。'),
    ('synonym / obsoletion','检索同义名与退役词项。','用于维护和检索','cl','Release notes annotation changes','scientific_entity:/label','partial','以首选 label 发布，并回存来源标签。','同义名只能作为候选实体消歧输入。'),
    ])
add('mixs','Minimum Information about any (x) Sequence','Genomic Standards Consortium','checklist_and_model','7.0.1','release_api_and_pinned_LinkML',
    '统一记录序列项目与来源样品的最低研究和环境上下文。','序列研究数据及配套环境扩展。',
    '主检查表、环境扩展与组合类；LinkML 类、slot、使用约束及单位。',
    '按主检查表与扩展组合解释 required、recommended、范围与基数，不能使用全局必填表。',
    'MIxS slot 的稳定标识及 LinkML 模型命名；库的项目和样本登录号独立。',
    '仅有 MIxS 项目上下文无法保证实验复现或训练许可；第 6、7 版需迁移验证。',
    [('mixs','Release API v7.0.1 with compatibility notes','v7.0.1'),('mixsy','LinkML version and slot_usage','version: 7.0.1')],
    [
    ('collection_date','样本采集的日期或时间。','组合类决定；保留精度','mixsy','slots.collection_date','dataset:/research_context/temporal_scope','partial','保留时点、时间范围及其精度。','单样本值不能提升成全数据集的实际采集时点。'),
    ('lat_lon','样本位置的纬度/经度。','按 checklist / extension','mixsy','slots.lat_lon','dataset:/research_context/spatial_scope','partial','保留坐标系、顺序及隐私范围。','地理敏感坐标不能直接公开。'),
    ('geo_loc_name / env_broad_scale','地名与广义环境情境。','按 checklist / extension','mixsy','slots.geo_loc_name and env_broad_scale','dataset:/research_context/spatial_scope|dataset:/research_context/conditions/*','conditional','环境用有版术语，来源地名保留文本。','地名不填补缺失坐标。'),
    ])
add('minseqe','MINSEQE','FGED Society','minimum_information','FGED published checklist (unnumbered snapshot)','maintainer_checklist',
    '为高通量测序研究提供解释和复现的最低信息。','已发表高通量测序实验及配套原始、处理后数据。',
    '五组信息：生物系统与变量、读段、处理结果、实验与样本映射、实验和处理协议。',
    'FGED 发布的最低项为语义层要求；格式、基数及提交限制由具体库规定。',
    '由相应仓库赋予 accession，协议和论文可另引用；最低项本身没有 PID 方案。',
    '按检测输出和源研究共同核验；MINSEQE 与 MIxS 的环境上下文重点有别。',
    [('minfged','FGED MINSEQE five elements','The five elements of experimental description')],
    [
    ('Biological system / variables','生物来源及变量。','最低信息项','minfged','Five elements: biological system','dataset:/research_context/study_design','partial','关联样本与实验因素。','字段不替代样本表。'),
    ('Sequence reads / quality','测得读段与可用的质量分值。','最低信息项；质量信息按来源可得','minfged','Five elements: sequence reads','dataset:/quality/*','partial','仅映射有证据的质量说明和指标。','验证可仅用元数据，通用记录不含读段。'),
    ('Processed results','支撑结论的最终处理数据。','最低信息项','minfged','Five elements: final processed data','dataset:/content/origin_types/*|relationship:/predicate','conditional','以计算衍生表达，并关联输入资产。','独立保留原始和派生资产身份。'),
    ('Sample-data relationships / protocols','样本至数据的映射和必要协议。','最低信息项','minfged','Five elements: sample-data relationships and protocols','relationship:/predicate|provenance:/method','partial','材料与处理过程建立链接。','无法用一段自由文本证明所有流程映射。'),
    ])
add('miame','Minimum Information About a Microarray Experiment','MGED/FGED community; Brazma 等','minimum_information','2001 original paper','original_paper_DOI',
    '确保微阵列数据可解释和独立核查。','微阵列实验及原始影像/强度、处理后结果和平台。',
    'FGED 六项：逐杂交原始数据、最终归一化数据、样本与实验因素注释、试验设计及样本映射、阵列注释、必要实验和数据处理协议。',
    '最低信息建议，具体提交必填由库模板和数据表示决定。',
    'MIAME 无全球发号机制；GEO 等平台分配系列、样本和平台登录号。',
    '不要把阵列强度、已归一化表达和测序计数混合；原始论文并非 XML/JSON 约束。',
    [('miame','Brazma et al. doi:10.1038/ng1201-365; abstract','Minimum Information About a Microarray Experiment (MIAME)'),('fgedmiame','FGED checklist six elements','The six most critical elements contributing towards MIAME')],
    [
    ('Experiment design / samples','实验安排与样本的来源和处理。','最低说明范围','fgedmiame','FGED MIAME six critical elements','dataset:/research_context/study_design|dataset:/research_context/objects/*','partial','保留解析类型和样本身份。','通用资产元数据不能回写完整阵列设计。'),
    ('Array design / hybridization','阵列成分或探针、杂交条件。','最低说明范围','fgedmiame','FGED MIAME six critical elements','dataset:/research_context/conditions/*','partial','保存平台标识和测量条件。','平台 ID 与化验 ID 作用域独立。'),
    ('Measurement / normalization controls','扫描测量及归一化方式。','最低说明范围','fgedmiame','FGED MIAME six critical elements','provenance:/method|dataset:/quality/*','partial','将归一化作为加工活动。','与样本制备及原始测量过程分别记录。'),
    ])
add('rembi','Recommended Metadata for Biological Images','REMBI Working Group / EMBL-EBI BioImage Archive','recommendations_and_repository_profile','2021 REMBI paper; BioImage Archive model 1.5','original_paper_and_implementation',
    '使生物图像具可解释、可复用的科学与成像上下文。','光学、电子显微等生物图像及相关测量、注释与分析。',
    'Study→StudyComponent→Biosample、Specimen、ImageAcquisition；可有关联图像、分析及注释。',
    'REMBI 提供推荐；BioImage Archive model 1.5 以 Required true/false 及子对象适用性定义录入约束。',
    '样本、标本及组件本地连接；仓库为提交数据分配 accession。',
    '原论文框架与 BioImage Archive 表单有各自版本，不由仓库字段推断仪器参数。',
    [('rembi','Original paper doi:10.1038/s41592-021-01166-8','REMBI'),('rembim','BioImage Archive reference header and required flags','REMBI version: 1.5')],
    [
    ('study / study_components','REMBIStudy 的研究及组成部分。','BIA model required','rembim','REMBIStudy fields','dataset:/research_context/study_design','partial','把组件保留为独立实验上下文。','项目根数据集不必等同组件。'),
    ('biosample / specimen','样本与成像用标本。','BIA model required in StudyComponent','rembim','StudyComponent fields','scientific_entity:/sample_context','partial','按两个标识层级与分装关系建节点。','数字图像不等于标本。'),
    ('image_acquisition','成像仪器、方式和相关取得参数。','BIA model required in StudyComponent','rembim','StudyComponent / ImageAcquisition','dataset:/research_context/conditions/*','partial','含单位与作用范围。','成像参数没有概括足够证据时不提升到资产全局。'),
    ('image_correlation / image_analysis / annotations','跨图像关联、衍生分析与注释。','BIA model 可选，存在时检查子字段','rembim','StudyComponent optional sections','relationship:/predicate|provenance:/method','partial','保留配准、来源或分析方法。','关系上下文需记录配准或样本映射。'),
    ])
add('nwb','Neurodata Without Borders','NWB community','data_format_schema','nwb-schema 2.11.0','official_release_and_format_doc',
    '统一表达神经生理实验的数据与元数据。','电生理、光学成像、生理、行为与刺激等。',
    'NWBFile→acquisition、stimulus、processing、intervals、general；类型继承与 HDMF。',
    '类型定义控制 quantity、dtype、存储、单位和时间；核心与扩展应按对应 schema 验证。',
    'NWBFile.identifier 是文件内关联标识；DANDI 或 DOI 是独立外部标识。',
    '采样率、时钟与对齐须按具体数据类型提取；本通用层不验证 HDF5 负载。',
    [('nwb','GitHub release 2.11.0','2.11.0'),('nwbdoc','Format version and type definitions','2.11.0')],
    [
    ('NWBFile.identifier','唯一识别文件的字符串。','NWBFile 必需','nwbdoc','NWBFile identifier','dataset:/identifiers/*','conditional','按文件作用域和来源库保留。','不升格为版本 DOI。'),
    ('NWBFile.session_description / session_start_time','实验描述及起始时点。','NWBFile 必需','nwbdoc','NWBFile datasets','dataset:/research_context/study_design|dataset:/research_context/temporal_scope','partial','保留时间表达及实验范围。','会话时间与发布时点独立。'),
    ('TimeSeries.data/ unit / timestamps / starting_time / rate','描述信号、量纲和时钟。','根据类型及时间编码条件','nwbdoc','TimeSeries type and datasets','dataset:/research_context/conditions/*','partial','注明采样率适用流和原始单位。','时钟对齐关系不能由频率独立还原。'),
    ('processing / acquisition','加工输出或原始采集。','文件内组，内容按类型','nwbdoc','NWBFile processing and acquisition','dataset:/content/origin_types/*|provenance:/outputs/*','conditional','分辨具体的数据组产生方式。','不把加工输出当作独立实测。'),
    ])
add('bids','Brain Imaging Data Structure','BIDS community','dataset_organization_schema','1.11.2','observed_stable_documentation',
    '组织神经影像与相关数据的文件层级、文件命名与 sidecar。','MRI、EEG、MEG、iEEG 及其他版本支持的模态和衍生物。',
    '数据集→subject→可选 session→数据类型→文件实体及 sidecar；存在 Inheritance Principle。',
    'dataset_description.json 必须，Name 和 BIDSVersion REQUIRED；具体模态、文件和字段另有条件约束。',
    'sub-/ses- 标簇限于数据集；BIDS URI 标识数据路径；DatasetDOI 可标识整套资源。',
    '声明的 BIDSVersion 不等于已验证；应对实际文件用匹配版本的 BIDS Validator，不能用稳定文档倒推早期要求。',
    [('bids','Stable documentation title','Brain Imaging Data Structure 1.11.2'),('bidsd','dataset_description.json and derivatives','BIDSVersion REQUIRED'),('bidsdoc','MRI sidecar, RepetitionTime','RepetitionTime')],
    [
    ('dataset_description.json: Name / BIDSVersion','数据集名及实际使用的 BIDS 版。','1 each REQUIRED','bidsd','Dataset description table','dataset:/title|dataset:/content/profiles/*/version','direct','单独保存 BIDS 版本，标明仅来源声明或已验证。','数据发布版本独立。'),
    ('DatasetDOI / License','数据的 DOI 与许可声明。','DatasetDOI OPTIONAL；License RECOMMENDED','bidsd','Dataset description table','dataset:/identifiers/*|access_policy:/licenses/*','conditional','按发行与授权范围映射。','README、LICENSE、元数据不一致需要复核。'),
    ('RepetitionTime / VolumeTiming','fMRI 体积重复时间或采样时点。','按任务 fMRI sidecar 条件规则','bidsdoc','MRI Task imaging data: timing','dataset:/research_context/conditions/*','conditional','保留秒和 sidecar 作用范围。','不把单一 sidecar 的 RepetitionTime 推广到全部信号。'),
    ('GeneratedBy / SourceDatasets','记录派生过程及对应输入数据。','字段规则随原始或派生数据集','bidsd','GeneratedBy / SourceDatasets','provenance:/software/*|provenance:/inputs/*','partial','保留上游版本及软件。','无正向证据不生成关系。'),
    ])
add('darwin-core','Darwin Core','TDWG','biodiversity_vocabulary','List of Terms 2026-10-13 / occurrenceStatus term 2026-05-26','dated_terms_and_specific_term_versions',
    '交换生物多样性采样、出现、分类和相关时空证据。','观察与采样事件、标本、物种、测量和环境上下文。',
    'Event、Occurrence、Organism、MaterialEntity、Identification、Taxon、Location 等；Archive/发布剖面决定记录核心。',
    'TDWG 核心词表不设各数据集统一字段必填；GBIF、Archive 与转化剖面有各自要求。',
    'eventID、occurrenceID、taxonID 等按对象身份和发布者范围使用，GBIF key 是另一标识。',
    '新版推荐 detected/notDetected。历史 present/absent 仅在上下文与覆盖条件符合时迁移；未调查与空缺不能转为 notDetected。',
    [('dwcl','List of Terms header and occurrenceStatus term','2026-10-13'),('dwcstatus','dwc:occurrenceStatus term and notes','detected and notDetected'),('dwc','Quick Reference Guide terms','occurrenceStatus')],
    [
    ('eventID / samplingEffort / samplingProtocol','调查事件标识、调查努力、采样方法。','由交换剖面决定','dwcl','dwc:eventID, dwc:samplingEffort, dwc:samplingProtocol','scientific_entity:/identifiers/*|dataset:/research_context/sampling_frame','partial','分别保留事件 ID、范围与采样努力文字。','不能把调查范围扩展到库未覆盖区域。'),
    ('occurrenceID / occurrenceStatus','出现记录 ID、指定调查事件的检测状态。','词条推荐 detected/notDetected','dwcl','dwc:occurrenceStatus term definition and notes','relationship:/context/occurrence_status|relationship:/context/sampling_event_id','conditional','先保留原枚举和映射版本；记录需关联具体 Event。','无采样努力或调查证据时不可断言未检测。'),
    ('taxonID / scientificName','分类标识或受控名称。','由交换剖面决定','dwcl','dwc:taxonID, dwc:scientificName','scientific_entity:/identifiers/*|scientific_entity:/label','conditional','按标识发行者和分类版本消歧。','名称不是稳定标识。'),
    ('decimalLatitude / decimalLongitude / coordinateUncertaintyInMeters','经纬度以及米制位置不确定性。','由交换剖面决定','dwcl','Location group','dataset:/research_context/spatial_scope|dataset:/uncertainty/*','partial','保留坐标系和观测范围及偏差单位。','公开范围得考虑敏感性。'),
    ])
add('eml','Ecological Metadata Language','NCEAS / EML Project','xml_schema','2.2.0','release_and_XSD',
    '描述生态科学数据包、实体字段、方法、覆盖和访问控制。','生态、环境及包含表格、空间数据或其他数据实体的数据包。',
    'eml 根→dataset/literature/software/protocol 与模块；dataset 下数据实体及其属性或分发。',
    'XML XSD 中必填按对应对象和继承类型；例如根 packageId 与 system，数据集继承 resource 的 title / creator。',
    'packageId+system 区分发号空间；模块 id/references 与 alternateIdentifier。',
    'EML 文档身份和资产 DOI 可以不同；基本数据集类型的 contact 有基数约束，原属性域、表级关系与 GBIF 应用剖面需按各自规范。',
    [('emlr','GitHub release tag','RELEASE_EML_2_2_0'),('emlrootpin','eml root attributes and namespace','packageId'),('emlds','Dataset module model','intellectualRights')],
    [
    ('eml/@packageId and @system','元数据文档包 ID及发号系统。','XSD required','emlrootpin','eml global element attributes','dataset:/source/record_key','conditional','按元数据记录身份保存。','不能未经库规则确认提升为资产 DOI。'),
    ('dataset/title / creator','生态数据描述及署名。','按 resource 基类 XSD','emlds','Dataset inherits ResourceBase group','dataset:/title|dataset:/agents/*','direct','区分作者、资料保管人和联系人。','同一主体可多角色。'),
    ('coverage / methods','时空和分类覆盖、方法。','XSD 按模块','emlds','Dataset model methods and coverage','dataset:/research_context/spatial_scope|dataset:/research_context/temporal_scope|provenance:/method','partial','分离覆盖和观测活动。','源坐标、单位与逐表字段仍保留。'),
    ('intellectualRights / licensed / distribution','知识产权、结构化许可和分发描述。','按相应资源实体节点','emlds','Dataset model intellectualRights and licensed','access_policy:/licenses/*|dataset:/distributions/*','conditional','按数据包、实体与分发分别映射。','不要将位置 / access 误当权利授予。'),
    ])
add('miappe','Minimum Information About a Plant Phenotyping Experiment','MIAPPE community','checklist_and_model','1.2','release_and_checklist_tsv',
    '统一描述用于解释和复现植物物候、表型及可控环境实验的最低信息。',
    '田间、温室及其他植物表型研究及其观测。',
    'Investigation→Study→Biological Material、Observation Unit、Observed Variable、Event 及数据文件。',
    '独立表格列出各实体作用范围与基数；以 1.2 checklist 为准。',
    '项目和研究 ID、材料和观测单元的唯一性按作用域；基因库或种质另有 accession。',
    'trait、method、scale 共同限定观测变量；材料 ID 不能用化名或无范围的样本名替换。',
    [('miapper','GitHub v1.2 release','v1.2'),('miappepin','Checklist TSV cardinality heading and sections','MIAPPE Check list')],
    [
    ('investigationTitle / studyId','研究项目标题和研究 ID。','checklist 区分实体及基数','miappepin','INVESTIGATION and STUDY rows','dataset:/title|scientific_entity:/identifiers/*','partial','当资源确为项目资产才复用其标题，研究节点独立。','项目标题与试验标题不强行合并。'),
    ('biologicalMaterialId / obsUnitLevelHierarchy','生物材料标识和实验观测单位的层级。','按各行 Cardinality','miappepin','BIOLOGICAL MATERIAL / STUDY','scientific_entity:/sample_context|dataset:/research_context/observation_unit','partial','材料、样地和观察单位分别保留范围。','自由文本层级不能完整替代嵌套单元图。'),
    ('variableId / traitName / method / scale','观测变量及其性状、方法、计量尺度。','按 OBSERVED VARIABLE 基数','miappepin','OBSERVED VARIABLE','relationship:/context/measurement|dataset:/research_context/conditions/*','partial','变量使用原 ID、方法与尺度，保留单位。','同一 trait 不代表不同方法结果一致。'),
    ])

(OUT/'metadata_standards_registry.json').write_text(json.dumps({
    'registry_version':'0.1.0',
    'verification_date_local':'2026-12-10',
    'verification_method':'通过 TLS GET 读取发布机构、维护方发布 API、固定版本文件或原始论文；按证据定位核对正文与可适用版本。sha256 对应实际获取的字节，可能随上游变化；证据字段记录 UTC。',
    'scope_note':'适用版本用于本阶段设计；滚动本体与年度资源保留来源实际观察到的版本，不对所有部署声明最新。字段映射是项目设计。',
    'standards':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (OUT/'standard_field_mapping.csv').open('w',encoding='utf-8-sig',newline='') as target:
    writer=csv.DictWriter(target,fieldnames=list(mappings[0]))
    writer.writeheader()
    writer.writerows(mappings)
print(len(entries),len(mappings))
