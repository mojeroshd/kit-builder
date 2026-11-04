"""Local draft bookkeeping, not authorization. No network, account session or production.
Reuses the real research validator. Chat instructions govern actual writing; this module
neither authenticates them nor adds a second consent system to harmless local records.
"""
from pathlib import Path
import sys
_tools=Path(__file__).resolve().parent/'TOOLS'
sys.path.insert(0,str(_tools if _tools.is_dir() else Path(__file__).resolve().parent))
try:
    import research_bridge as B
    from evidence_tools import validate_artifact_name
finally:sys.path.pop(0)
from checkpoint_safety import screen_bytes
SCHEMA='ledger.offline-authoring.v2'
LOCAL_SCHEMA='ledger.offline-authoring.v3'
LOCAL_ROLES=('script','visual_treatment')
CONFIG='OFFLINE_AUTHORING.json'
DENIED=('network','api','tts','render','publication','formal_handoff','production')
MAX_BYTES=12*1024*1024

def helpers():
    from project_workflow import safe,atomic,js
    return safe,atomic,js

def read_input(root,name):
    validate_artifact_name(name);safe,_,_=helpers();p=safe(root,name)
    if not p.is_file() or p.stat().st_size>MAX_BYTES:raise ValueError('Bounded regular file required')
    raw=p.read_bytes();screen_bytes(name,raw);return raw

def snapshot(root,brief,outline):
    raw=read_input(root,brief);record=B.section(raw.decode('utf-8'),'RESEARCH TO STORY')
    if record.get('run_key') is not None:raise ValueError('Provisional inputs require explicit null Run Key')
    names={record['claim_ledger']}|{s['evidence_file'] for s in record['sources'] if s.get('accessed') in ('full','excerpt')}
    if brief in names or outline in names or brief==outline:raise ValueError('Distinct brief/outline/evidence required')
    files={};total=len(raw)
    for name in sorted(names|{outline}):
        b=read_input(root,name);total+=len(b)
        if total>B.MAX_PACK:raise ValueError('Total offline inputs exceed bounded research size')
        files[name]=b
    B.validate_story(record,files[record['claim_ledger']],files,draft=True)
    if not files[outline].decode('utf-8').strip():raise ValueError('Nonempty outline required; acceptance is not inferred')
    files[brief]=raw
    return {n:B.digest(b) for n,b in sorted(files.items())}

def input_digest(inputs):return B.digest(helpers()[2](inputs))

def load(root):
    safe,_,_=helpers()
    # A production project is never demoted or used as fallback when its gate fails.
    if safe(root,'PROJECT.json',False).exists():raise ValueError('Production project requires its existing official route')
    d=B.strict_json(read_input(root,CONFIG).decode('utf-8'))
    keys={'schema','mode','run_key','brief','outline','inputs','drafts','permissions','accounting'}
    if not isinstance(d,dict):raise ValueError('Invalid local draft manifest')
    if d.get('schema')==LOCAL_SCHEMA:keys|={'local_artifacts','previous_index'}
    if set(d)!=keys or d['schema'] not in (SCHEMA,LOCAL_SCHEMA) or d['mode']!='OFFLINE_PROVISIONAL_ONLY' or d['run_key'] is not None:raise ValueError('Invalid local draft manifest; legacy records require explicit preparation from retained inputs, not authority migration')
    if not isinstance(d['permissions'],dict) or set(d['permissions'])!=set(DENIED) or any(x is not False for x in d['permissions'].values()) or d['accounting']!='UNKNOWN_NOT_RESET_EXTERNAL_AUTHORITY_REQUIRED':raise ValueError('Local metadata cannot grant authority or reset accounting')
    if not isinstance(d['drafts'],dict) or not isinstance(d['inputs'],dict):raise ValueError('Invalid input/draft inventory')
    for n,h in d['inputs'].items():
        validate_artifact_name(n)
        if not isinstance(h,str) or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Invalid recorded input hash')
    if d['schema']==LOCAL_SCHEMA:
        roles=d['local_artifacts']
        if not isinstance(roles,dict) or set(roles)!=set(LOCAL_ROLES) or any(not isinstance(n,str) or n not in d['drafts'] for n in roles.values()) or len(set(roles.values()))!=2:
            raise ValueError('Two distinct registered local artifact roles required')
        previous=d['previous_index']
        if previous is not None:
            if not isinstance(previous,dict) or set(previous)!={'file','sha256'} or previous.get('file')!='.ledger/local-authoring/previous-'+str(previous.get('sha256'))+'.json':
                raise ValueError('Invalid previous local index reference')
            if B.digest(read_input(root,previous['file']))!=previous['sha256']:
                raise ValueError('Previous local index changed; never reconstruct or reset it')
    return d

def prepare(root,brief,outline):
    root=Path(root).resolve();safe,atomic,js=helpers();dest=safe(root,CONFIG,False)
    if dest.exists():
        d=load(root)
        if (brief,outline)!=(d['brief'],d['outline']):raise ValueError('Different research authority; use a distinct project/version')
        return check(root)  # Idempotent, no new approval, no whole-directory copy.
    if safe(root,'PROJECT.json',False).exists():raise ValueError('Do not demote a production project')
    d={'schema':SCHEMA,'mode':'OFFLINE_PROVISIONAL_ONLY','run_key':None,'brief':brief,'outline':outline,'inputs':snapshot(root,brief,outline),'drafts':{},'permissions':{k:False for k in DENIED},'accounting':'UNKNOWN_NOT_RESET_EXTERNAL_AUTHORITY_REQUIRED'}
    atomic(dest,js(d));return check(root)

def draft_bytes(root,name,reserved):
    if not isinstance(name,str) or not name.startswith('OFFLINE_DRAFTS/') or Path(name).suffix.lower()!='.md' or name in reserved:raise ValueError('Distinct OFFLINE_DRAFTS/*.md file required')
    raw=read_input(root,name)
    if not raw.startswith(b'# PROVISIONAL OFFLINE DRAFT\n') or not raw.decode('utf-8').split('\n',1)[-1].strip():raise ValueError('Provisional heading and nonempty text required')
    return raw

def checked(root,d):
    root=Path(root).resolve();current=snapshot(root,d['brief'],d['outline']);fingerprint=input_digest(current);drafts=[]
    for name,row in d['drafts'].items():
        if not isinstance(row,dict) or set(row)!={'sha256','inputs_sha256'}:raise ValueError('Invalid draft identity')
        raw=draft_bytes(root,name,set(current)|{CONFIG})
        if B.digest(raw)!=row['sha256']:raise ValueError('Recorded draft bytes changed; preserve that version and record a new draft filename')
        drafts.append({'file':name,'state':'CURRENT_INPUTS' if row['inputs_sha256']==fingerprint else 'STALE_INPUTS_REVIEW_REQUIRED'})
    result={'status':'PROVISIONAL_DRAFTS_TRACKED' if drafts else 'OFFLINE_INPUTS_CHECKED','run_key':None,'input_changes':sorted(n for n in set(current)|set(d['inputs']) if current.get(n)!=d['inputs'].get(n)),'inputs_sha256':fingerprint,'drafts':drafts,'research_check':'STRUCTURALLY_CONSISTENT_NOT_FACTUAL_CERTIFICATION','authorization':'NOT_ASSESSED_BY_LOCAL_BOOKKEEPING','production_authorized':False,'permissions':{k:False for k in DENIED},'accounting':d['accounting'],'independent_review':'NOT_RUN'}

    from research_stage import status as research_status
    rs=research_status(root,d['brief']);result.update({'research_stage':rs,'research_ready':rs['ready_for_research_review'],'research_complete':False,'production_stage_ready':False})
    if d['schema']==LOCAL_SCHEMA:
        states={row['file']:row['state'] for row in drafts}
        result['local_artifacts']={role:{'file':name,**d['drafts'][name],'state':states[name]} for role,name in d['local_artifacts'].items()}
        result['local_project_ready']=all(row['state']=='CURRENT_INPUTS' for row in result['local_artifacts'].values())
        result['status']='LOCAL_PROJECT_READY' if result['local_project_ready'] else 'LOCAL_SOURCE_REVIEW_REQUIRED'
    return result


def check(root):
    root=Path(root).resolve()
    return checked(root,load(root))


def init_local(root,brief,outline,script,visual_treatment):
    """Explicit local creation/upgrade in the existing index; never PROJECT/Run Key.

    Validate the whole retained inventory and both artifact roles before one commit.
    A v2 upgrade preserves exact previous index bytes; no history or grant migration.
    """
    root=Path(root).resolve();safe,atomic,js=helpers();dest=safe(root,CONFIG,False)
    if safe(root,'PROJECT.json',False).exists():raise ValueError('Official project present; no local fallback')
    before=read_input(root,CONFIG) if dest.exists() else None
    if before is None:
        history=safe(root,'.ledger/local-authoring',False)
        if history.exists() and any(history.iterdir()):raise ValueError('Prior local index history exists; restore the original index, never reset it')
        d={'schema':SCHEMA,'mode':'OFFLINE_PROVISIONAL_ONLY','run_key':None,'brief':brief,'outline':outline,'inputs':snapshot(root,brief,outline),'drafts':{},'permissions':{k:False for k in DENIED},'accounting':'UNKNOWN_NOT_RESET_EXTERNAL_AUTHORITY_REQUIRED'}
    else:
        d=load(root);checked(root,d)
        if (brief,outline)!=(d['brief'],d['outline']):raise ValueError('Different research identity; no implicit replacement')
    inputs=snapshot(root,brief,outline);fingerprint=input_digest(inputs)
    roles={'script':script,'visual_treatment':visual_treatment}
    if not all(isinstance(n,str) for n in roles.values()) or len(set(roles.values()))!=2:raise ValueError('Distinct script and visual treatment required')
    for name in roles.values():
        raw=draft_bytes(root,name,set(inputs)|{CONFIG});row={'sha256':B.digest(raw),'inputs_sha256':fingerprint}
        if name in d['drafts'] and d['drafts'][name]!=row:raise ValueError('Existing version changed or stale; preserve it and explicitly register a new version')
        d['drafts'][name]=row
    previous=d.get('previous_index')
    if before is not None and d['schema']==SCHEMA:
        digest=B.digest(before);previous={'file':'.ledger/local-authoring/previous-'+digest+'.json','sha256':digest}
    d.update({'schema':LOCAL_SCHEMA,'local_artifacts':roles,'previous_index':previous})
    checked(root,d)
    # No partial input/draft-index writes on a validation failure.
    if (dest.exists() and dest.read_bytes()!=before) or (before is not None and not dest.exists()):raise ValueError('Local index changed during preparation; no commit')
    if previous is not None and before is not None and B.strict_json(before.decode('utf-8'))['schema']==SCHEMA:
        backup=safe(root,previous['file'],False);backup.parent.mkdir(parents=True,exist_ok=True)
        if backup.exists():
            if backup.read_bytes()!=before:raise ValueError('Existing previous-index backup differs')
        else:
            with backup.open('xb') as f:f.write(before)
    raw=js(d)
    if before!=raw:atomic(dest,raw)
    return resume_local(root)


def resume_local(root):
    """Read-only restart from persisted local identities; no guessing latest files."""
    root=Path(root).resolve();d=load(root)
    if d['schema']!=LOCAL_SCHEMA:raise ValueError('Explicit init-local required to bind script/treatment; no role guessing or automatic upgrade')
    result=checked(root,d)
    result.update({'local_project_kind':'LOCAL_INDEX_NOT_OFFICIAL_PROJECT','brief':d['brief'],'outline':d['outline'],
                   'resume_command':'python -B run.py project resume-local PROJECT_DIRECTORY',
                   'next_action':(result['research_stage']['owner_message_fa'] or result['research_stage']['reason'] or 'Research evidence ready for actual independent research review; no approval created.') if not result['research_ready'] else 'Finish independent research/text checkpoints; local file readiness does not authorize audio/render.',
                   'first_production_boundary':'Formal research handoff/current authority and required independent reviews are not supplied by this local index.',
                   'final_render_approved':False,'publish_ready':False})
    return result


def record_draft(root,name):
    root=Path(root).resolve();check(root);d=load(root);safe,atomic,js=helpers();inputs=snapshot(root,d['brief'],d['outline']);raw=draft_bytes(root,name,set(inputs)|{CONFIG});row={'sha256':B.digest(raw),'inputs_sha256':input_digest(inputs)}
    if name in d['drafts'] and d['drafts'][name]!=row:raise ValueError('Preserve recorded draft/version; do not silently rebind old prose to new evidence')
    d['drafts'][name]=row;atomic(safe(root,CONFIG),js(d));return check(root)
