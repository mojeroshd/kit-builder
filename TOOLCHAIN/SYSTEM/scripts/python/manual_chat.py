"""Explicit cooperative operator mode, NOT cryptographic human authentication.
A caller can fabricate a chat reference. This mode prevents accidental stale/scope
reuse, not a malicious agent. Default signed mode remains in artifact_security.
No tool here reads chat, publishes, renders, retries or releases a render lock.
"""
import argparse,hashlib,json,os,subprocess,sys,uuid
from pathlib import Path
from artifact_security import canonical
MODE='manual-chat-v1';LABEL='MANUAL_CHAT_RECORDED_UNAUTHENTICATED'
H=lambda raw:hashlib.sha256(raw).hexdigest()

def safe_file(path):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError('Nonsymlink existing file required: '+str(p))
    return p

def write_new(path,data):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(canonical(data)+b'\n')

def mode():
    name=os.environ.get('LEDGER_AUTH_MODE','signed')
    if name not in ('signed',MODE):raise ValueError('Unknown authorization mode; no fallback')
    return name

def confirmation(value,purpose,request_sha256):
    keys={'decision','purpose','request_sha256','chat_url','message_reference','verbatim_user_message'}
    if not isinstance(value,dict)or set(value)!=keys:raise ValueError('Exact human-message reference required; role/user labels or --yes are not confirmation')
    if value['decision']!='APPROVE' or value['purpose']!=purpose or value['request_sha256']!=request_sha256:raise ValueError('Chat confirmation does not bind this request/purpose')
    if any(not isinstance(value[k],str)or not value[k].strip() for k in ('chat_url','message_reference','verbatim_user_message')):raise ValueError('Actual human message reference and verbatim text required')
    if not value['chat_url'].startswith(('https://','session://')):raise ValueError('Chat source URL required')
    return value

def chain(path):
    raw=safe_file(path).read_bytes();rows=[json.loads(line)for line in raw.splitlines()];previous='0'*64;total=0;heads=[]
    if not rows:raise ValueError('Empty external state; do not invent a zero baseline')
    for index,d in enumerate(rows,1):
        delta=d.get('api_calls_delta');current=d.get('cumulative_api_calls')
        if d.get('seq')!=index or d.get('previous_sha256')!=previous:raise ValueError('State chain reordered/truncated')
        if type(delta)is not int or delta<0 or type(current)is not int or current!=total+delta:raise ValueError('Numeric cumulative counter mismatch')
        if d.get('kind')not in ('migration','episode','query','budget','decision','registry-reconciliation'):raise ValueError('Unknown state event')
        previous=H(canonical(d));heads.append(previous);total=current
    return {'schema':'ledger.owner-state-head.v1','head_sha256':previous,'events':len(rows),'cumulative_api_calls':total},rows,heads

def validate_session(d):
    if isinstance(d,dict) and d.get('schema')=='ledger.manual-observation-session.v1':
        from scoped_requests import validate_session as scoped_validate
        return scoped_validate(d)
    keys={'schema','mode','session_id','run_key','project_root','goal','budget','state_file','state_head_file','baseline','modules','human_confirmation'}
    if not isinstance(d,dict)or set(d)!=keys or d['schema']!='ledger.manual-session.v1' or d['mode']!=MODE:raise ValueError('Explicit manual session required')
    uuid.UUID(d['session_id'])
    if not isinstance(d['goal'],str)or not d['goal'].strip():raise ValueError('Explicit goal required')
    budget=d['budget']
    if not isinstance(budget,dict)or set(budget)!={'max_api_calls','max_cost_minor','currency'}:raise ValueError('Explicit numeric cost/call caps required')
    if any(type(budget[k])is not int or budget[k]<0 for k in ('max_api_calls','max_cost_minor')):raise ValueError('Nonnegative integer caps required; no unlimited/default budget')
    if not isinstance(budget['currency'],str)or len(budget['currency'])!=3 or not budget['currency'].isupper() or not budget['currency'].isascii() or not budget['currency'].isalpha():raise ValueError('Three-letter uppercase currency required')
    root=Path(d['project_root']).resolve();project=json.loads(safe_file(root/'PROJECT.json').read_text())
    if project['run_key']!=d['run_key']:raise ValueError('Manual session project/run mismatch')
    for name in ('state_file','state_head_file'):
        p=Path(d[name])
        if not p.is_absolute()or p.is_symlink()or p.resolve().is_relative_to(root):raise ValueError('External state/head paths required')
    base=d['baseline']
    if set(base)!={'schema','head_sha256','events','cumulative_api_calls'}or base['schema']!='ledger.owner-state-head.v1' or type(base['events'])is not int or base['events']<=0 or type(base['cumulative_api_calls'])is not int or base['cumulative_api_calls']<0:raise ValueError('Explicit reconciled state baseline required')
    if set(d['modules'])!={'production','workflow','audioflow','research'} or any(not isinstance(h,str)or len(h)!=64 or any(c not in '0123456789abcdef'for c in h)for h in d['modules'].values()):raise ValueError('Complete toolchain module identities required')
    request={k:v for k,v in d.items()if k!='human_confirmation'}
    confirmation(d['human_confirmation'],'manual-session-start',H(canonical(request)))
    return d

def load_session():
    if mode()!=MODE:raise ValueError('Manual mode was not explicitly selected')
    path=os.environ.get('LEDGER_MANUAL_SESSION');digest=os.environ.get('LEDGER_MANUAL_SESSION_SHA256')
    if not path or not digest:raise ValueError('Manual session path and exact file hash required')
    raw=safe_file(path).read_bytes()
    if H(raw)!=digest:raise ValueError('Manual session changed; explicit renewed selection required')
    return validate_session(json.loads(raw)),digest

def budget_state(d):
    if d.get('schema')=='ledger.manual-observation-session.v1':
        from scoped_requests import session_state
        return session_state(d)
    head,rows,heads=chain(d['state_file']);base=d['baseline'];index=base['events']-1
    if index>=len(rows)or heads[index]!=base['head_sha256']or rows[index]['cumulative_api_calls']!=base['cumulative_api_calls']:raise ValueError('External state no longer extends the approved baseline')
    # A valid session baseline is not the latest saved consumption. Require the
    # current ledger to extend the saved head too, including every recorded cost.
    saved_path=Path(d['state_head_file'])
    if saved_path.exists() or saved_path.is_symlink():
        saved=json.loads(safe_file(saved_path).read_bytes())
        keys={'mode','session_sha256','payload','basis','human_confirmation','authentication'}
        if (not isinstance(saved,dict) or set(saved)!=keys or saved['mode']!=MODE
                or saved['basis']!='session-start' or saved['human_confirmation'] is not None
                or saved['authentication']!=LABEL or not isinstance(saved['session_sha256'],str)
                or len(saved['session_sha256'])!=64 or any(c not in '0123456789abcdef' for c in saved['session_sha256'])):
            raise ValueError('Malformed saved consumption checkpoint; reconcile, never overwrite')
        # A previous session checkpoint is historical state, not a transfer of its
        # media/render approvals. Its complete head must occur in this ledger.
        previous=saved['payload']
        if (not isinstance(previous,dict) or set(previous)!={'schema','head_sha256','events','cumulative_api_calls'}
                or previous['schema']!='ledger.owner-state-head.v1' or type(previous['events']) is not int
                or previous['events']<=0 or type(previous['cumulative_api_calls']) is not int
                or previous['cumulative_api_calls']<0):
            raise ValueError('Malformed saved consumption head; reconcile, never overwrite')
        at=previous['events']-1
        if (at>=len(rows) or heads[at]!=previous['head_sha256']
                or rows[at]['cumulative_api_calls']!=previous['cumulative_api_calls']):
            raise ValueError('Ledger does not extend latest saved consumption checkpoint; restore current ledger, never reset usage')
    if head['cumulative_api_calls']-base['cumulative_api_calls']>d['budget']['max_api_calls']:raise ValueError('Manual session API call cap exceeded')
    spent=0
    for row in rows[base['events']:]:
        cost=row.get('data',{}).get('cost_minor')if isinstance(row.get('data'),dict)else None
        if cost is None and row['api_calls_delta']>0:raise ValueError('New API usage has unknown cost; stop for reconciliation, never treat as zero')
        if cost is not None:
            if row['data'].get('currency')!=d['budget']['currency']:raise ValueError('Cost currency differs from approved session currency')
            if type(cost)is not int or cost<0:raise ValueError('Recorded cost must be a nonnegative integer minor-unit amount')
            spent+=cost
    if spent>d['budget']['max_cost_minor']:raise ValueError('Manual session cost cap exceeded')
    return head

def proof(expected,digest,human=None,basis='specific-message'):
    return {'mode':MODE,'session_sha256':digest,'payload':expected,'basis':basis,'human_confirmation':human,'authentication':LABEL}

def verify(record,expected,project_root):
    d,digest=load_session();budget_state(d)
    keys={'mode','session_sha256','payload','basis','human_confirmation','authentication'}
    if not isinstance(record,dict)or set(record)!=keys or record['mode']!=MODE or record['authentication']!=LABEL or record['session_sha256']!=digest or canonical(record['payload'])!=canonical(expected):raise ValueError('Manual authorization scope/artifact/session mismatch')
    root=Path(project_root).resolve();project=Path(d['project_root']).resolve();schema=expected.get('schema')
    if schema=='ledger.observation-head.v1':
        if d.get('schema')!='ledger.manual-observation-session.v1' or root!=Path(d['state_file']).resolve().parent or expected!=budget_state(d):raise ValueError('Observation state/head mismatch')
    elif schema=='ledger.owner-state-head.v1':
        if root!=Path(d['state_file']).resolve().parent or expected!=budget_state(d):raise ValueError('Manual state/head mismatch')
    elif not root.is_relative_to(project):raise ValueError('Manual authorization belongs to another project')
    if expected.get('run_key',d['run_key'])!=d['run_key']:raise ValueError('Manual run key mismatch')
    from scoped_requests import local_spec
    if local_spec(d.get('observation')) and schema!='ledger.observation-head.v1':raise ValueError('Local research registration grants no production-module, media, retry, render or publication authority')
    if record['basis']=='session-start':
        if record['human_confirmation'] is not None:raise ValueError('Delegation must reference session, not a substituted confirmation')
        if schema=='ledger.module-acceptance.v1':
            if expected!={'schema':schema,'scope':'production-module-acceptance','module':expected.get('module'),'module_sha256':d['modules'].get(expected.get('module'))}:raise ValueError('Module not included in exact approved startup set')
        elif schema not in ('ledger.owner-state-head.v1','ledger.observation-head.v1'):raise ValueError('Session start does not authorize render/recovery/media/publication/waivers')
    elif record['basis']=='specific-message':
        if schema=='ledger.owner-authorization.v1':purpose=expected.get('scope')
        elif schema=='ledger.render-recovery.v1':purpose='render-recovery'
        elif schema=='ledger.owner-waiver.v1':purpose=expected.get('scope')
        else:raise ValueError('Unsupported per-artifact manual approval')
        if purpose not in ('preview-acceptance','final-acceptance','final-render-consent','publication-consent','render-recovery','waive-transcripts'):raise ValueError('Unknown manual scope')
        confirmation(record['human_confirmation'],purpose,H(canonical(expected)))
    else:raise ValueError('Unknown manual confirmation basis')
    return 'manual-chat:'+H(canonical(record))

def head_bytes():
    d,_=load_session();budget_state(d)
    return safe_file(d['state_head_file']).read_bytes()

def draft(project,state,head,manifest,goal,max_calls,max_cost,currency,out):
    root=Path(project).resolve();c=json.loads(safe_file(root/'PROJECT.json').read_text());current,_,_=chain(state)
    modules=json.loads(safe_file(manifest).read_text())['modules']
    for entry in modules.values():
        if H(canonical({'source_files':entry['source_files'],'runtime_files':entry['runtime_files']}))!=entry['sha256']:raise ValueError('Invalid module file-set commitment')
    d={'schema':'ledger.manual-session.v1','mode':MODE,'session_id':str(uuid.uuid4()),'run_key':c['run_key'],'project_root':str(root),'goal':goal,'budget':{'max_api_calls':max_calls,'max_cost_minor':max_cost,'currency':currency},'state_file':str(Path(state).resolve()),'state_head_file':str(Path(head).resolve()),'baseline':current,'modules':{n:e['sha256']for n,e in modules.items()},'human_confirmation':None}
    # Validate all nonconfirmation fields using a synthetic placeholder in memory only.
    request={k:v for k,v in d.items()if k!='human_confirmation'}
    placeholder={'decision':'APPROVE','purpose':'manual-session-start','request_sha256':H(canonical(request)),'chat_url':'session://DRAFT-NOT-APPROVAL','message_reference':'DRAFT','verbatim_user_message':'DRAFT NOT HUMAN APPROVAL'}
    validate_session({**d,'human_confirmation':placeholder});write_new(out,d)
    return {'draft':str(out),'request_sha256':H(canonical(request)),'status':'DRAFT_NOT_AUTHORIZED','required_confirmation_fields':sorted(placeholder),'authentication':LABEL}

def start(draft_path,confirmation_path,out):
    d=json.loads(safe_file(draft_path).read_text())
    if d.get('human_confirmation')is not None:raise ValueError('Use an unapproved draft, never overwrite an active session')
    d['human_confirmation']=json.loads(safe_file(confirmation_path).read_text());validate_session(d)
    if d.get('schema')=='ledger.manual-observation-session.v1':
        from scoped_requests import initialize
        initialize(Path(d['state_file']).parent,d['observation'])
    budget_state(d);write_new(out,d)
    return {'session':str(out),'sha256':H(safe_file(out).read_bytes()),'authentication':LABEL,'note':'Recorded human-message provenance only; no cryptographic speaker or chat verification'}

def checkpoint():
    selected,_=load_session()
    if selected.get('schema')=='ledger.manual-observation-session.v1':
        return {'observation_head':budget_state(selected),'history':'UNKNOWN','note':'Existing observation head preserved; not a legacy cumulative head or media authorization'}
    d,digest=load_session();record=proof(budget_state(d),digest,basis='session-start');p=Path(d['state_head_file'])
    # budget_state validated the complete saved prefix before any replacement.
    # Explicit checkpoint command only, no render/recovery/retry action.
    tmp=p.with_name(p.name+'.pending-'+uuid.uuid4().hex);write_new(tmp,record);os.replace(tmp,p);return {'head_file':str(p),'authentication':LABEL,'publication_authorized':False}

def approve(request,confirm,out):
    d,digest=load_session();req=json.loads(safe_file(request).read_text());expected=req['payload'];c=json.loads(safe_file(confirm).read_text());r=proof(expected,digest,c)
    root=Path(d['state_file']).parent if expected['schema']=='ledger.owner-state-head.v1'else Path(d['project_root'])
    verify(r,expected,root);write_new(out,r);return {'record':str(out),'authentication':LABEL,'scope':c['purpose']}

def record_modules():
    d,digest=load_session();budget_state(d);folder=Path(os.environ['LEDGER_MODULE_ACCEPTANCE']).resolve()
    if folder.is_relative_to(Path(d['project_root']).resolve()):raise ValueError('Keep module records external to project')
    for name,h in d['modules'].items():
        expected={'schema':'ledger.module-acceptance.v1','scope':'production-module-acceptance','module':name,'module_sha256':h}
        r=proof(expected,digest,basis='session-start');verify(r,expected,d['project_root']);p=folder/('accept-'+name+'-'+h+'.json')
        if p.exists():
            if json.loads(safe_file(p).read_text())!=r:raise ValueError('Existing module record changed')
        else:write_new(p,r)
    return {'recorded_modules':sorted(d['modules']),'authentication':LABEL,'basis':'Exact module set explicitly covered by session-start confirmation; not media/render/publication consent'}

def run(session,args):
    raw=safe_file(session).read_bytes();d=validate_session(json.loads(raw));budget_state(d)
    if not args:raise ValueError('Explicit one-shot command required')
    env={**os.environ,'LEDGER_AUTH_MODE':MODE,'LEDGER_MANUAL_SESSION':str(Path(session).resolve()),'LEDGER_MANUAL_SESSION_SHA256':H(raw),'LEDGER_OWNER_STATE':d['state_file'],'LEDGER_OWNER_STATE_HEAD':d['state_head_file']}
    env['LEDGER_MODULE_ACCEPTANCE']=str(Path(session).resolve().parent/'manual-modules'/H(raw))
    code=subprocess.call(args,env=env) # Exactly once; never retry/cancel/recover.
    if H(safe_file(session).read_bytes())!=H(raw):raise ValueError('Manual session changed during command')
    budget_state(d)
    return code

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    q=s.add_parser('draft');q.add_argument('--project',required=True);q.add_argument('--state',required=True);q.add_argument('--head',required=True);q.add_argument('--manifest',required=True);q.add_argument('--goal',required=True);q.add_argument('--max-api-calls',type=int,required=True);q.add_argument('--max-cost-minor',type=int,required=True);q.add_argument('--currency',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('draft-observation');q.add_argument('--project',required=True);q.add_argument('--store',required=True);q.add_argument('--spec',required=True);q.add_argument('--manifest',required=True);q.add_argument('--goal',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('start');q.add_argument('--draft',required=True);q.add_argument('--confirmation',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('approve');q.add_argument('--request',required=True);q.add_argument('--confirmation',required=True);q.add_argument('--out',required=True)
    s.add_parser('checkpoint');s.add_parser('record-startup-modules')
    q=s.add_parser('run');q.add_argument('--session',required=True);q.add_argument('args',nargs=argparse.REMAINDER)
    a=p.parse_args(argv)
    try:
        if a.command=='draft':r=draft(a.project,a.state,a.head,a.manifest,a.goal,a.max_api_calls,a.max_cost_minor,a.currency,a.out)
        elif a.command=='draft-observation':
            from scoped_requests import draft as observation_draft
            r=observation_draft(a.project,a.store,json.loads(safe_file(a.spec).read_text()),a.manifest,a.goal,a.out)
        elif a.command=='start':r=start(a.draft,a.confirmation,a.out)
        elif a.command=='approve':r=approve(a.request,a.confirmation,a.out)
        elif a.command=='checkpoint':r=checkpoint()
        elif a.command=='record-startup-modules':r=record_modules()
        else:return run(a.session,a.args[1:]if a.args[:1]==['--']else a.args)
        print(json.dumps(r,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError)as e:print('BLOCKED: '+str(e));return 2
if __name__=='__main__':raise SystemExit(main())
