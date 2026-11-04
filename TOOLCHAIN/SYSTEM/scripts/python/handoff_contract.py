"""Dependency-free validator for the exact JSON-Schema vocabulary used by v1.
Not a general JSON Schema implementation. Unknown validation keywords fail.
"""
import math,re

def validate(value, schema, path='$'):
    known={'$schema','$id','type','required','properties','additionalProperties','items','minItems',
           'minProperties','minLength','pattern','minimum','exclusiveMinimum','maximum','const','enum','anyOf'}
    if set(schema)-known:raise ValueError('Unsupported schema keyword at '+path)
    if 'anyOf' in schema:
        for sub in schema['anyOf']:
            try:validate(value,sub,path);break
            except ValueError:pass
        else:raise ValueError('Schema anyOf mismatch at '+path)
        return
    if 'const' in schema and (type(value) is not type(schema['const']) or value!=schema['const']):
        raise ValueError('Schema const mismatch at '+path)
    if 'enum' in schema and value not in schema['enum']:raise ValueError('Schema enum mismatch at '+path)
    tests={'object':lambda:type(value) is dict,'array':lambda:type(value) is list,
           'string':lambda:type(value) is str,'integer':lambda:type(value) is int,
           'number':lambda:type(value) in (int,float) and math.isfinite(value),
           'boolean':lambda:type(value) is bool,'null':lambda:value is None}
    types=schema.get('type',[]);types=types if isinstance(types,list) else [types]
    if types and not any(tests[t]() for t in types):raise ValueError('Schema type mismatch at '+path)
    if isinstance(value,dict):
        if not set(schema.get('required',[]))<=set(value):raise ValueError('Schema required field missing at '+path)
        if len(value)<schema.get('minProperties',0):raise ValueError('Schema object too small at '+path)
        props=schema.get('properties',{});extra=schema.get('additionalProperties',True)
        for k,v in value.items():
            if k in props:validate(v,props[k],path+'.'+k)
            elif extra is False:raise ValueError('Schema unknown property at '+path+'.'+k)
            elif isinstance(extra,dict):validate(v,extra,path+'.'+k)
    if isinstance(value,list):
        if len(value)<schema.get('minItems',0):raise ValueError('Schema array too small at '+path)
        for i,v in enumerate(value):
            if 'items' in schema:validate(v,schema['items'],path+'['+str(i)+']')
    if isinstance(value,str):
        if len(value)<schema.get('minLength',0):raise ValueError('Schema string too short at '+path)
        if 'pattern' in schema and re.search(schema['pattern'],value) is None:raise ValueError('Schema pattern mismatch at '+path)
    if type(value) in (int,float):
        if 'minimum' in schema and value<schema['minimum']:raise ValueError('Schema minimum at '+path)
        if 'exclusiveMinimum' in schema and value<=schema['exclusiveMinimum']:raise ValueError('Schema exclusiveMinimum at '+path)
        if 'maximum' in schema and value>schema['maximum']:raise ValueError('Schema maximum at '+path)
    return True
