"""Dependency-free validator for the explicitly documented JSON Schema subset."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def validate(value, schema, path='$'):
    # These schemas deliberately use only this subset; not a general JSON Schema engine.
    kinds = {'object': lambda v: isinstance(v, dict),
             'array': lambda v: isinstance(v, list),
             'string': lambda v: isinstance(v, str),
             'integer': lambda v: type(v) is int,
             'number': lambda v: type(v) is int,
             'boolean': lambda v: type(v) is bool,
             'null': lambda v: v is None}
    if 'type' in schema:
        types = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        if not any(kinds[t](value) for t in types):
            raise ValueError(path + ': wrong type')
    if 'const' in schema and (type(value) is not type(schema['const']) or value != schema['const']):
        raise ValueError(path + ': unsupported constant')
    if 'enum' in schema and value not in schema['enum']:
        raise ValueError(path + ': unsupported value')
    if isinstance(value, dict):
        missing = set(schema.get('required', [])) - set(value)
        if missing: raise ValueError(path + ': missing ' + ','.join(sorted(missing)))
        props = schema.get('properties', {})
        if schema.get('additionalProperties') is False and set(value) - set(props):
            raise ValueError(path + ': unknown fields ' + ','.join(sorted(set(value) - set(props))))
        for k, v in value.items():
            if k in props: validate(v, props[k], path + '.' + k)
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0): raise ValueError(path + ': too few items')
        if len(value) > schema.get('maxItems', 100000): raise ValueError(path + ': too many items')
        if schema.get('uniqueItems') and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise ValueError(path + ': duplicate items')
        if 'items' in schema:
            for i, item in enumerate(value): validate(item, schema['items'], path + '[' + str(i) + ']')
    if isinstance(value, str):
        if len(value) < schema.get('minLength', 0): raise ValueError(path + ': empty value')
        if len(value) > schema.get('maxLength', len(value)): raise ValueError(path + ': value too long')
        if 'pattern' in schema and not re.search(schema['pattern'], value):
            raise ValueError(path + ': invalid format')
    if type(value) is int and value < schema.get('minimum', value):
        raise ValueError(path + ': below minimum')

def contract(name, value):
    validate(value, json.loads((ROOT / 'schemas' / name).read_text(encoding='utf-8')))
