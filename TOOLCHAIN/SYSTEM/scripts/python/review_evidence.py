"""Offline review declarations; no provider calls, approvals, or speech generation.
Hash checks bind supplied bytes, not reviewer authenticity or actual listening.
"""
import hashlib
import json
import re
import time
from pathlib import Path

FRESH_CONSENT_BINDING='fresh-project-id@1'
FRESH_REVOCATION_FILE='PROJECT_CONSENT_REVOKED.json'

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def record_consent(project_root, provider, data_categories, condition, decision, intent_reference):
    """Record one explicit fresh-project processing decision without overwriting history.
    Fresh decisions bind to the project UUID and exact root, not mutable PROJECT.json bytes.
    A later revocation is an immutable tombstone and always takes precedence.
    """
    from current_consent import project as current_project
    located=current_project(project_root,required=True)
    root,cfg=located;root=root.resolve()
    project=root/'PROJECT.json';target=root/'PROJECT_CONSENT.json'
    revoked=root/FRESH_REVOCATION_FILE
    if project.is_symlink() or target.is_symlink() or revoked.is_symlink():
        raise ValueError('Project consent files must be regular, nonsymlink files')
    if provider!='Google' or decision not in ('GRANTED','REVOKED'):
        raise ValueError('Fresh consent supports only an explicit Google GRANTED or REVOKED decision')
    if (not isinstance(data_categories,list) or not data_categories
        or any(not isinstance(x,str) or not x.strip() for x in data_categories)
        or len(set(data_categories))!=len(data_categories)):
        raise ValueError('Unique nonempty data categories required')
    if not isinstance(condition,str) or not condition.strip():
        raise ValueError('Explicit processing condition required')
    if (not isinstance(intent_reference,str) or not intent_reference.startswith('current-chat:')
        or not 14<len(intent_reference)<1001):
        raise ValueError('Current-chat decision reference required; this record is not authentication')
    project_id=cfg['authorization_origin']['project_id']
    if revoked.exists():
        raise ValueError('A recorded revocation is final; no grant can replace it')
    if target.exists() and decision!='REVOKED':
        raise ValueError('Existing consent decision cannot be overwritten')
    if target.exists():
        try:
            existing=json.loads(target.read_text())
        except (OSError,ValueError):
            existing={}
        old=existing.get('google_processing',{}) if isinstance(existing,dict) else {}
        if (existing.get('project_binding')!=FRESH_CONSENT_BINDING
            or existing.get('project_root')!=str(root) or existing.get('project_id')!=project_id
            or old.get('state') not in ('GRANTED','REVOKED')):
            raise ValueError('Existing consent record is not a valid fresh-project decision')
        if old.get('state')=='REVOKED':
            raise ValueError('A recorded revocation is final; no decision can replace it')
        target=revoked
    elif decision=='REVOKED':
        # A first decision can live in PROJECT_CONSENT.json; this branch preserves its
        # established lookup path while keeping later revocation append-only.
        target=root/'PROJECT_CONSENT.json'
    now=int(time.time())
    record={'schema':'time-and-ledger.project-consent.v1',
            'project_root':str(root),'project_id':project_id,
            'project_binding':FRESH_CONSENT_BINDING,
            'google_processing':{'state':decision,'project_id':project_id,'provider':'Google',
                'data_categories':sorted(data_categories),'processing_condition':condition,
                'recorded_at':now,'intent_reference':intent_reference,
                'authentication':'CURRENT_CHAT_RECORDED_UNAUTHENTICATED'},
            'migration_is_new_consent':True,'execution_authorized':False,
            'publication_authorized':False}
    with target.open('x') as f:
        json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
    return {'record':target.name,'decision':decision,'project_id':project_id,
            'execution_authorized':False,'publication_authorized':False}


def migrate_consent(preferences_path, project_root, expected_project_sha256):
    """Preserve a known legacy grant by explicit local migration, not fresh consent.
    Root and exact PROJECT bytes distinguish a real continuation from ID reuse.
    Does not overwrite an existing grant/revocation or create execution authority.
    """
    root=Path(project_root).resolve();project=root/'PROJECT.json';target=root/'PROJECT_CONSENT.json'
    if project.is_symlink() or target.exists() or target.is_symlink():raise ValueError('Existing consent/revocation cannot be overwritten; project must be regular')
    if digest(project)!=expected_project_sha256:raise ValueError('Exact current PROJECT SHA256 required')
    pref=json.loads(Path(preferences_path).read_text());cfg=json.loads(project.read_text());c=pref.get('google_processing',{})
    if (pref.get('schema')!='time-and-ledger.owner-preferences.v1' or c.get('state') not in ('GRANTED','REVOKED')
        or not cfg.get('project_id') or cfg['project_id']!=c.get('project_id')):raise ValueError('Legacy consent/project scope mismatch')
    record={'schema':'time-and-ledger.project-consent.v1','project_root':str(root),'project_sha256':expected_project_sha256,
            'project_id':cfg['project_id'],'google_processing':c,'legacy_source_sha256':digest(preferences_path),
            'migration_is_new_consent':False,'execution_authorized':False,'publication_authorized':False}
    # Exclusive creation: a role update or repeated migration cannot resurrect a revocation.
    with target.open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
    return record

def consent_decision(preferences, project_id, provider, data_categories, condition, project_root=None):
    """Reusable preferences never grant consent. Always reread the current project record.
    The optional root extends the old interface; callers without it fail closed.
    Local records are operator declarations, not cryptographic owner authentication.
    """
    result={'decision':'NEW_DECISION_REQUIRED','execution_authorized':False,'checkpoint_B_approved':False,'publication_authorized':False}
    if project_root is None:return result
    try:
        root=Path(project_root).resolve();project=root/'PROJECT.json';file=root/'PROJECT_CONSENT.json'
        if project.is_symlink() or file.is_symlink():return result
        from current_consent import project as current_project
        fresh=current_project(root)
        if fresh is not None:
            root,cfg=fresh;root=root.resolve();project=root/'PROJECT.json';file=root/'PROJECT_CONSENT.json'
            actual_id=cfg['authorization_origin']['project_id']
            if project_id is not None and project_id!=actual_id:return result
            project_id=actual_id
            revoked=root/FRESH_REVOCATION_FILE
            if revoked.is_symlink():return result
            if revoked.exists():
                tombstone=json.loads(revoked.read_text())
                c=tombstone.get('google_processing',{}) if isinstance(tombstone,dict) else {}
                if (tombstone.get('schema')=='time-and-ledger.project-consent.v1'
                    and tombstone.get('project_binding')==FRESH_CONSENT_BINDING
                    and tombstone.get('project_root')==str(root)
                    and tombstone.get('project_id')==actual_id
                    and c.get('state')=='REVOKED' and c.get('project_id')==actual_id):
                    result['decision']='REVOKED'
                return result
            d=json.loads(file.read_text());c=d.get('google_processing',{})
            if (d.get('schema')!='time-and-ledger.project-consent.v1'
                or d.get('project_binding')!=FRESH_CONSENT_BINDING
                or d.get('project_root')!=str(root) or d.get('project_id')!=actual_id
                or c.get('project_id')!=actual_id):return result
        else:
            cfg=json.loads(project.read_text());d=json.loads(file.read_text());c=d.get('google_processing',{})
            if (d.get('schema')!='time-and-ledger.project-consent.v1' or d.get('project_root')!=str(root)
                or d.get('project_sha256')!=digest(project) or d.get('project_id')!=project_id
                or cfg.get('project_id')!=project_id):return result
        if c.get('state')=='REVOKED':result['decision']='REVOKED';return result
        if (c.get('state')=='GRANTED' and c.get('project_id')==project_id and provider=='Google'
            and isinstance(data_categories,list) and bool(data_categories) and isinstance(c.get('data_categories'),list)
            and all(isinstance(x,str) and x in c['data_categories'] for x in data_categories)
            and isinstance(condition,str) and bool(condition) and condition==c.get('processing_condition')):result['decision']='ALREADY_GRANTED'
    except (OSError,ValueError,TypeError,AttributeError):pass
    return result


def validate_prelisten(script_path, receipt_path):
    """Validate the post-B AI-mediated listening evidence; human records use script_locks.listen_lock.
    Receipt is a declaration from the responsible operator, not an authentication token.
    Audio/report files are local contained artifacts; this never sends them anywhere.
    """
    script = Path(script_path)
    receipt_path = Path(receipt_path)
    root = receipt_path.parent.resolve()
    if receipt_path.is_symlink():
        raise ValueError('PRELISTEN receipt symlink prohibited')
    d = json.loads(receipt_path.read_text())
    if not isinstance(d, dict):
        raise ValueError('PRELISTEN receipt must be an object')
    if d.get('schema') != 'time-and-ledger.prelisten.v1' or d.get('method') != 'AI-mediated audio review':
        raise ValueError('Expected AI-mediated PRELISTEN declaration, not human listening')
    if d.get('script_sha256') != digest(script):
        raise ValueError('PRELISTEN exact source bytes changed; keep lock PENDING')
    for key in ['structural_checks_passed', 'factual_checks_passed', 'narrative_review_completed',
                'actual_audio_reviewed', 'owner_acceptance']:
        if d.get(key) is not True:
            raise ValueError('PRELISTEN missing '+key)
    if d.get('scope') != 'full_script' or d.get('coverage_complete') is not True:
        raise ValueError('Sample or incomplete audio cannot clear a full-script lock')
    if d.get('human_listening_claimed') is not False:
        raise ValueError('AI-mediated review must not be labeled human listening')
    for key in ['reviewer', 'audio_capable_tool', 'model_id', 'english_result', 'owner_summary_fa']:
        if not isinstance(d.get(key), str) or not d[key].strip():
            raise ValueError('PRELISTEN missing '+key)
    if not re.search('[\u0600-\u06ff]', d['owner_summary_fa']):
        raise ValueError('Accessible Persian owner summary required')
    for key in ['audio', 'review_report', 'synthesis_settings']:
        item = d.get(key, {})
        if not isinstance(item, dict) or not isinstance(item.get('path'), str):
            raise ValueError('PRELISTEN artifact path required')
        p = Path(item['path'])
        if p.is_absolute() or '..' in p.parts or '\\' in item['path'] or not p.parts:
            raise ValueError('PRELISTEN artifact path must be relative and contained')
        p = root / p
        if not p.resolve().is_relative_to(root) or any(x.is_symlink() for x in [p, *p.parents] if x.is_relative_to(root)):
            raise ValueError('PRELISTEN artifact escapes root or is a symlink')
        if not p.is_file() or not p.stat().st_size or item.get('sha256') != digest(p):
            raise ValueError('PRELISTEN artifact missing or identity changed: '+key)
    findings = d.get('findings')
    if not isinstance(findings, list):
        raise ValueError('PRELISTEN structured findings required')
    for f in findings:
        if not isinstance(f, dict) or f.get('severity') not in ['BLOCKING', 'REQUIRED', 'OPTIONAL']:
            raise ValueError('PRELISTEN invalid finding severity')
        if f['severity'] != 'OPTIONAL' and f.get('resolved') is not True:
            raise ValueError('PRELISTEN unresolved material correction')
    if d.get('review_round') not in ['primary', 'focused_verification', 'material_defect_followup']:
        raise ValueError('PRELISTEN invalid review round')
    if d['review_round'] == 'material_defect_followup' and (not isinstance(d.get('material_defect_reference'), str) or not d['material_defect_reference'].strip()):
        raise ValueError('Additional review requires a concrete material defect')
    return {'method': d['method'], 'script_sha256_before_stamp': d['script_sha256'],
            'receipt_sha256': digest(receipt_path), 'audio_sha256': d['audio']['sha256'],
            'review_report_sha256': d['review_report']['sha256'],
            'synthesis_settings_sha256': d['synthesis_settings']['sha256'], 'scope': d['scope'],
            'human_listening': False, 'owner_acceptance_declared': True,
            'checkpoint_B_approved': False, 'checkpoint_B_requirement': 'REQUIRED_SEPARATELY_BEFORE_SYNTHESIS', 'production_authorized': False,
            'limitation': 'Supplied declarations and bytes checked; actual listening/reviewer identity not authenticated.'}


def main(argv=None):
    import argparse
    p=argparse.ArgumentParser(description='Offline project-local consent migration/decision; never sends data.')
    sub=p.add_subparsers(dest='command',required=True)
    x=sub.add_parser('migrate-consent');x.add_argument('--legacy-preferences',required=True);x.add_argument('--project-root',required=True);x.add_argument('--expected-project-sha256',required=True)
    x=sub.add_parser('consent');x.add_argument('--project-root',required=True);x.add_argument('--project-id',required=True);x.add_argument('--provider',required=True);x.add_argument('--data-category',action='append',required=True);x.add_argument('--condition',required=True)
    x=sub.add_parser('record-consent');x.add_argument('--project-root',required=True);x.add_argument('--provider',required=True);x.add_argument('--data-category',action='append',required=True);x.add_argument('--condition',required=True);x.add_argument('--decision',choices=('GRANTED','REVOKED'),required=True);x.add_argument('--intent-ref',required=True)
    a=p.parse_args(argv)
    try:
        if a.command=='migrate-consent':d=migrate_consent(a.legacy_preferences,a.project_root,a.expected_project_sha256)
        elif a.command=='record-consent':d=record_consent(a.project_root,a.provider,a.data_category,a.condition,a.decision,a.intent_ref)
        else:d=consent_decision({},a.project_id,a.provider,a.data_category,a.condition,a.project_root)
        print(json.dumps(d,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,TypeError,AttributeError):print(json.dumps({'status':'BLOCKED','reason':'Invalid/missing project-local consent inputs; no grant overwritten'}));return 1

if __name__=='__main__':raise SystemExit(main())
