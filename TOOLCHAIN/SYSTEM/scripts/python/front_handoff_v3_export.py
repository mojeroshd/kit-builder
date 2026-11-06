"""Scoped consent and deterministic export for v3; no media render or publication."""
from pathlib import Path
import re
from front_common import encode, load, project, require, safe, sha
import front_safety

SCOPE='handoff-export-v3'
CONSENT='.front-runtime/HANDOFF_V3_CONSENT.json'
SCHEMA='timeledger.handoff-v3-export-consent.v1'
BINDINGS={'script_sha256','master_sha256','timing_sha256','shots_sha256'}

def _bindings(value):
    require(type(value) is dict and set(value)==BINDINGS and all(type(v) is str and re.fullmatch('[0-9a-f]{64}',v) for v in value.values()), 'Exact input hashes required')
    return value

def _identity(root):
    p=project(root);pid=p.get('authorization_origin',{}).get('project_id');run=p.get('run_key')
    require(isinstance(pid,str) and pid.strip() and isinstance(run,str) and run.strip(), 'Project identity required')
    return pid,run

def require_export_consent(root,bindings):
    """Both existing general consent and this exact action/input grant are required."""
    _bindings(bindings)
    front_safety.require_consent(root)
    pid,run=_identity(root);doc=load(safe(root,CONSENT));current=sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())
    require(type(doc) is dict and set(doc)=={'schema','scope','project_id','run_key','bindings','owner_message','intent_ref','front_consent_sha256'}, 'Invalid v3 export consent record')
    require(doc['schema']==SCHEMA and doc['scope']==SCOPE and doc['project_id']==pid and doc['run_key']==run, 'V3 export consent scope or project mismatch')
    require(doc['bindings']==bindings and doc['front_consent_sha256']==current, 'V3 export consent input or grant mismatch')
    require(isinstance(doc['owner_message'],str) and bool(doc['owner_message'].strip()) and isinstance(doc['intent_ref'],str) and bool(doc['intent_ref'].strip()), 'Actual owner message and reference required')
    return doc

def _record_scope(root,bindings,message,intent_ref):
    _bindings(bindings);front_safety.require_consent(root);pid,run=_identity(root)
    require(isinstance(message,str) and message.strip() and isinstance(intent_ref,str) and intent_ref.strip(), 'Actual owner message and reference required')
    doc={'schema':SCHEMA,'scope':SCOPE,'project_id':pid,'run_key':run,'bindings':bindings,'owner_message':message,'intent_ref':intent_ref,'front_consent_sha256':sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())}
    target=safe(root,CONSENT,False)
    require(not target.exists(), 'Export consent already exists; never overwrite')
    with target.open('xb') as f:f.write(encode(doc))
    return doc
