#!/usr/bin/env python3
"""Generate or check the M1 classification overlay on the Phase 07-A field dictionary."""

import argparse
import json
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parent / "dataset.schema.json"
BASE_DICTIONARY = HERE.parents[1] / "phase07a_v0.1.0/common_metadata_dictionary.json"
OUTPUT = HERE / "classification_field_dictionary.json"
VERSION = "0.2.0-m1"
ROOTS = ("schema_version", "classification", "classification_candidates", "classification_history", "classification_references")
RULES = (
    "additionalProperties", "minProperties", "maxProperties", "minItems", "maxItems", "uniqueItems",
    "enum", "const", "minLength", "pattern", "format", "default",
)
DEFINITIONS = {
    "A": "A 轨正式主分类。提供时必须与 A 轨已发布注册表一致。",
    "E": "E 轨正式主分类。提供时必须与 E 轨已发布注册表一致。",
    "registry_id": "精确指向正式发布注册项的项目标识。",
    "scheme_version": "该注册项采用的正式分类发行版。",
    "code": "该轨、该已登记发行版内的正式分类号。",
    "classification_candidates": "待验证的研究路径，保留原候选轨、树版本、节点及依据。",
    "classification_candidates/*": "一条待验证的研究候选路径。",
    "classification_history": "曾采用的研究路径或正式分类号，按两种记录形态分别留存。",
    "classification_history/*": "一条历史分类，kind 决定采用研究路径还是正式注册项。",
    "classification_references": "辅助导航所需的研究节点关系。",
    "classification_references/*": "一条带关系类型的辅助导航路径。",
    "scheme": "分类路径所属的 A 或 E 轨。",
    "taxonomy_version": "研究节点所属的精确树版本，独立于正式分类发行版。",
    "node_id": "所给研究树版本和所属轨内的节点标识。",
    "reason": "可由适用证据回查的候选、历史判断或参见理由。",
    "kind": "历史记录形态，区分先前研究分类和先前正式分类。",
    "relation": "辅助导航关系，支持参见、范围重叠和相关。",
}


def json_text(document):
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def json_load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def schema_type(schema):
    if "type" in schema:
        return schema["type"]
    if "const" in schema:
        return "constant"
    if "enum" in schema and all(isinstance(value, str) for value in schema["enum"]):
        return "string"
    if "oneOf" in schema and all(branch.get("type") == "object" for branch in schema["oneOf"]):
        return "object"
    raise ValueError(f"Field type needs a dictionary rule for {schema}")


def field_row(schema, path, required):
    name = path.rsplit("/", 1)[1]
    definition = schema.get("description") or DEFINITIONS.get(path[1:]) or DEFINITIONS[name]
    field_type = schema_type(schema)
    release_evidence = "required_for_scalar"
    if path == "/schema_version":
        release_evidence = "project_managed_identifier_or_schema_version"
    elif field_type in ("object", "array"):
        release_evidence = "verified_for_each_present_scalar_leaf"
    return {
        "record_type": "dataset",
        "pointer_pattern": path,
        "definition": definition,
        "type": field_type,
        "required_in_parent": required,
        "release_evidence": release_evidence,
        **{key: schema[key] for key in RULES if key in schema},
    }


def expand(schema, path, required):
    row = field_row(schema, path, required)
    if "oneOf" in schema:
        row["one_of"] = schema["oneOf"]
        yield row
        yield from history_fields(schema["oneOf"], path)
        return
    yield row
    for name, child in schema.get("properties", {}).items():
        yield from expand(child, f"{path}/{name}", name in schema.get("required", []))
    if "items" in schema:
        yield from expand(schema["items"], f"{path}/*", True)


def history_fields(branches, path):
    by_kind = {branch["properties"]["kind"]["const"]: branch for branch in branches}
    names = dict.fromkeys(name for branch in branches for name in branch["properties"])
    for name in names:
        applicable = {kind: branch for kind, branch in by_kind.items() if name in branch["properties"]}
        options = [branch["properties"][name] for branch in applicable.values()]
        required_when = [kind for kind, branch in applicable.items() if name in branch["required"]]
        declaration = options[0]
        if name == "kind":
            declaration = {"type": "string", "enum": list(by_kind)}
        elif any(option != declaration for option in options):
            raise ValueError(f"Unexpected divergence of historical field {name}")
        universally_required = len(required_when) == len(by_kind)
        row = field_row(declaration, f"{path}/{name}", universally_required)
        if len(applicable) < len(by_kind):
            row["applicable_when"] = {"kind": list(applicable)}
        if required_when and not universally_required:
            row["required_when"] = {"kind": required_when}
        yield row


def derive():
    schema = json_load(SCHEMA)
    base = json_load(BASE_DICTIONARY)
    properties = schema["properties"]
    if properties["schema_version"]["const"] != VERSION or base["dictionary_version"] != "0.1.0":
        raise ValueError("Unexpected study dictionary or M1 schema version")
    fields = [
        row for name in ROOTS
        for row in expand(properties[name], "/" + name, name in schema["required"])
    ]
    return {
        "dictionary_version": VERSION,
        "schema_dialect": schema["$schema"],
        "scope": "classification_fields_delta_for_dataset_schema",
        "dataset_schema_id": schema["$id"],
        "schema_sha256": sha256(SCHEMA.read_bytes()).hexdigest(),
        "base_dictionary_version": base["dictionary_version"],
        "base_dictionary_sha256": sha256(BASE_DICTIONARY.read_bytes()).hexdigest(),
        "replace_dataset_pointer_prefixes": ["/" + name for name in ROOTS],
        "pointer_convention": base["pointer_convention"],
        "required_convention": "required_in_parent 约束已存在父对象，每个 * 是数组元素。适用范围和分支必填分别见 applicable_when 与 required_when。历史元素只满足 one_of 中的一支。",
        "profile_rules": {
            "schema_version": VERSION,
            "unknown_handling": "缺少分类时省略对应顶层字段。禁止使用 null、空对象、空列表、空字符串、假编码或默认枚举补齐。已有事实不完整时单独保留证据状态和理由。",
            "primary": "每轨至多一个正式主分类。出现 classification 时至少有一轨、至多两轨，每轨只能引用该轨的有效已发布注册项。",
            "research": "候选、历史和参见用于各自的记录目的。通过研究路径存在性、轨和版本检查只确认引用完整性。",
            "history": "previous_candidate 只用研究树版本和节点，previous_formal 只用正式注册项、发行版及编码。后者允许引用已退役版本。",
            "release_evidence": "沿用字段级证据剖面。候选值、历史值及参见项均不产生正式主分类或发布授权。",
            "unit_scope": "这些字段不承载计量值及单位，继承字典的其他字段单位规则。",
        },
        "controlled_enumerations": {
            f"dataset:{row['pointer_pattern']}": row["enum"] for row in fields if "enum" in row
        },
        "fields": fields,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the dictionary for an intentional schema update.")
    args = parser.parse_args()
    expected = derive()
    if args.write:
        OUTPUT.write_text(json_text(expected), encoding="utf-8")
    actual = json_load(OUTPUT)
    paths = [row["pointer_pattern"] for row in actual["fields"]]
    if len(paths) != len(set(paths)) or actual != expected:
        raise ValueError("Field paths or recorded schema rules differ from the M1 declaration")
    print(json_text({
        "version": actual["dictionary_version"],
        "schema_sha256": actual["schema_sha256"],
        "dictionary_sha256": sha256(OUTPUT.read_bytes()).hexdigest(),
        "verified_paths": len(paths),
        "controlled_enum_paths": len(actual["controlled_enumerations"]),
        "passed": True,
    }), end="")


if __name__ == "__main__":
    main()
