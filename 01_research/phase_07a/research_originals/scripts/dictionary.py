import json
from pathlib import Path
import sys

out=Path('/workspace/phase07a')
sys.path.insert(0,str(out))
from validate import BundleValidator, SCHEMA_TYPES, dump_json

runner=BundleValidator(out)
schemas=runner.schemas

def resolve(ref, root):
    file, sep, fragment=ref.partition('#')
    root = file.removesuffix('.schema.json') if file else root
    target=schemas[root]
    if fragment:
        for part in fragment.lstrip('/').split('/'):
            target=target[part]
    return target, root

fields=[]
enums={}
def expand(schema, root, record_kind, path, required):
    if '$ref' in schema:
        dest, root=resolve(schema['$ref'],root)
        schema={**dest,**{k:v for k,v in schema.items() if k!='$ref' and v}}
    item={'record_type':record_kind,'pointer_pattern':path,'definition':schema.get('description','项目 Schema 定义。'),
          'type':schema.get('type','constant' if 'const'in schema else 'object'),
          'required_in_parent':required}
    if path not in ('/schema_version','/id') and record_kind!='evidence':
        item['release_evidence']='required_for_scalar'
    elif record_kind=='evidence':
        item['release_evidence']='evidence_record_metadata'
    else:
        item['release_evidence']='project_managed_identifier_or_schema_version'
    any_of=schema.get('anyOf')
    for key in ('enum','const','format','pattern','minItems','maxItems','uniqueItems','minProperties','minimum','maximum','exclusiveMinimum','exclusiveMaximum','minLength'):
        if key in schema:
            item[key]=schema[key]
    if 'enum' in schema:
        enums[f'{record_kind}:{path}']=schema['enum']
    if any_of:
        item['any_of']=any_of
    if 'allOf' in schema:
        item['conditional_rules']=schema['allOf']
    if path:
        if item['release_evidence']=='required_for_scalar' and item['type'] in ('object','array'):
            item['release_evidence']='verified_for_each_present_scalar_leaf'
        fields.append(item)
    required_fields=schema.get('required',[])
    for key,child in schema.get('properties',{}).items():
        expand(child,root,record_kind,path+'/'+key,key in required_fields)
    if 'items'in schema:
        expand(schema['items'],root,record_kind,path+'/*',True)

for kind in SCHEMA_TYPES:
    expand(schemas[kind],kind,kind,'',True)

dump_json(out/'common_metadata_dictionary.json',{
    'dictionary_version':'0.1.0',
    'schema_dialect':'https://json-schema.org/draft/2020-12/schema',
    'pointer_convention':'RFC 6901 形式；字典 / 映射中的 * 表示任一数组索引，证据实例必须写实际索引。',
    'required_convention':'required_in_parent 约束已存在父对象。数组存在时按 minItems / maxItems 验证。conditional_rules 复制所在父级对象的 JSON Schema 条件；根对象约束见 root_rules。',
    'profile_rules':{
        'internal':'允许草稿值与保留证据处理状态；只有 verified 状态要求证据标准化值精确吻合存在字段。',
        'release':'所有非管理原子值关联 verified 来源陈述或实际观察；内部草稿、未处理授权争议和候选分类不能发布。已授权范围需逐项证明。',
        'schema_version':'0.1.0',
        'unknown_handling':'缺少的字段留空缺；证据记录状态与原因独立保存。禁止用零、空字符串、unknown 或默认枚举填补源资料。',
        'evidence_boundary':'raw 是原值或明确范围内的来源片段，normalized 是指针对应的原子值；数值型单位转化改变单位时必须注明。说明句和作用范围也需要依据。',
        'role_boundary':'科学产生方式 content.origin_types，与 evidence.basis 证据来源方式、关系 epistemic_type、权利授权与 AI 适用用途分别记录。',
    },
    'field_groups':{
        'dataset':{'identity':['/id','/identifiers','/source','/version','/agents'],'science':['/research_context','/content','/quality','/uncertainty','/scale'],
                   'distribution':['/distributions','/access_policy_ids'],'reuse_and_change':['/ai_uses','/update','/classification']},
        'evidence':{'claim':['/target','/raw','/normalized','/raw_unit','/normalized_unit'],
                    'audit':['/sources','/reviewed_at','/reviewer','/basis','/state','/resolution']},
        'relationship':{'claim':['/subject','/object','/predicate','/epistemic_type','/context']},
    },
    'root_rules':{kind:{key:schemas[kind][key] for key in ('required','anyOf','allOf') if key in schemas[kind]} for kind in SCHEMA_TYPES},
    'controlled_enumerations':enums,'fields':fields,
})
print(len(fields),len(enums))
