"""Derive the M1 dataset schema from the preserved Phase 07-A research schema."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE.parent / "phase07a_v0.1.0"
VERSION = "0.2.0-m1"


def object_schema(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def array_schema(items):
    return {"type": "array", "minItems": 1, "uniqueItems": True, "items": items}


def build():
    schema = json.loads((UPSTREAM / "dataset.schema.json").read_text())
    schema["$id"] = schema["$id"].replace("/0.1.0/", f"/{VERSION}/")
    fields = schema["properties"]
    fields["schema_version"]["const"] = VERSION
    text = {"type": "string", "minLength": 1}
    scheme = {"enum": ["A", "E"]}
    formal = {
        "registry_id": text,
        "scheme_version": text,
        "code": {"type": "string", "pattern": r"^(?![Dd][Rr][Ee][Qq]-)\S+$"},
    }
    candidate = {
        "scheme": scheme,
        "taxonomy_version": {"enum": ["phase03-v1.0", "m1-draft.1"]},
        "node_id": {"type": "string", "pattern": r"^(?:A|E)(?:-ROOT|[0-9]{2}(?:\.[0-9]{2})*)$"},
        "reason": text,
    }
    fields["classification"] = {
        "description": "按轨键控的正式主分类，每轨单一活动版本；未正式分类时省略。",
        "type": "object", "minProperties": 1, "additionalProperties": False,
        "properties": {track: object_schema(formal) for track in ("A", "E")},
    }
    fields["classification_candidates"] = array_schema(object_schema(candidate))
    fields["classification_history"] = array_schema({
        "oneOf": [
            object_schema({"kind": {"const": "previous_candidate"}, **candidate}),
            object_schema({"kind": {"const": "previous_formal"}, "scheme": scheme, **formal, "reason": text}),
        ],
    })
    fields["classification_references"] = array_schema(object_schema({
        **candidate, "relation": {"enum": ["see_also", "overlaps", "related"]}
    }))
    return schema


if __name__ == "__main__":
    (HERE / "dataset.schema.json").write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n")
