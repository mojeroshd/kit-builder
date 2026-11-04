"""Read-only separation of history integrity, authority prerequisites, and quality.
This module cannot grant, select, extend or verify execution permission. No native
consumer is replaced. It never imports manual_chat/owner_state, opens keys, starts
processes, mutates state, or probes provider services. A metadata result is NOT a
platform authorization decision. The optional startup requirement is conservative.
"""
from pathlib import Path
import hashlib,json,os,re,stat

TRUST_ROOT=Path('/etc/time-and-ledger')
MAX=2_000_000
HEX=re.compile(r'[a-f0-9]{64}\Z')

def metadata(path):
    """Do not read trust-file contents or follow a caller-selected path."""
    p=Path(path)
    try:
        for item in (p,*p.parents):
            st=item.lstat()
            if stat.S_ISLNK(st.st_mode):return 'UNSAFE_PATH'
            if st.st_uid!=0 or st.st_mode & 0o022:return 'UNPROTECTED_PATH'
        if not stat.S_ISREG(p.lstat().st_mode):return 'NOT_REGULAR'
        return 'PROTECTED_METADATA_PRESENT_NOT_VERIFIED'
    except FileNotFoundError:return 'ABSENT'
    except OSError:return 'UNREADABLE_METADATA'

def inspect_context(project_root=None):
    if project_root is not None:
        from current_consent import project as current_project,LABEL
        root=Path(project_root)
        active=current_project(root) if (root/'PROJECT.json').is_file() else None
        fresh=not any((root/n).exists() for n in ('PROJECT.json','OFFLINE_AUTHORING.json'))
        if active or fresh:
            return {'schema':'ledger.execution-prerequisites.v1','status':'CURRENT_CHAT_CONSENT_REQUIRED_NO_SIGNATURE','reason':'New-project workflow has no mandatory digital signature/trust-root/history baseline. Actual current action consent and all research, cost, isolation and quality gates still apply.','selected_mode':LABEL,'metadata_prerequisites_available':True,'execution_authorized':False,'render_unblocked':False,'publication_authorized':False,'platform_acceptance':'NOT_AUTHENTICATED_OR_ASSUMED','auth_mode_changed':False,'approval_created':False,'external_calls':0,'processes_started':0}

    mode=os.environ.get('LEDGER_AUTH_MODE','signed')
    public={'owner_public_key':metadata(TRUST_ROOT/'owner-public.pem'),
            'owner_current_head':metadata(TRUST_ROOT/'OWNER_STATE_HEAD.json'),
            'openssl':metadata(Path('/usr/bin/openssl'))}
    bindings={k:bool(os.environ.get(k)) for k in ('LEDGER_OWNER_STATE','LEDGER_OWNER_STATE_HEAD')}
    nonroot=os.name=='posix' and hasattr(os,'geteuid') and os.geteuid()!=0
    if mode=='manual-chat-v1':
        state='MANUAL_CONTEXT_NOT_ESTABLISHED'
        reason='Explicit manual selection is not validated by this preflight. Do not select a historical narration session, infer platform acceptance, or repeat a previously rejected attempt.'
    elif mode!='signed':
        state='UNKNOWN_AUTH_MODE'
        reason='Unknown selected mode; no fallback or mode mutation.'
    elif not nonroot or any(x!='PROTECTED_METADATA_PRESENT_NOT_VERIFIED' for x in public.values()):
        state='SIGNED_INFRASTRUCTURE_UNAVAILABLE'
        reason='Kit-required signed-route metadata is absent/unsafe or agent identity is unsupported. This is not proof of a Notion-wide render prohibition. Do not ask for API keys, repeat installation, or generate a trust root.'
    elif not all(bindings.values()):
        state='SIGNED_STATE_BINDING_MISSING'
        reason='Signed-route file metadata exists, but current ledger/head bindings are missing. Existing observation history must not be silently converted to signed lifetime accounting.'
    else:
        state='SIGNED_PREREQUISITES_PRESENT_NOT_VERIFIED'
        reason='Metadata prerequisites only. Existing native verifiers must still authenticate current state, exact action/artifact/nonce, and all quality gates. No authorization follows.'
    return {'schema':'ledger.execution-prerequisites.v1','status':state,'reason':reason,
            'selected_mode':mode if mode in ('signed','manual-chat-v1') else 'UNRECOGNIZED_NOT_ECHOED',
            'trust_metadata':public,'nonroot_agent':nonroot,'state_bindings_present':bindings,
            'metadata_prerequisites_available':state=='SIGNED_PREREQUISITES_PRESENT_NOT_VERIFIED',
            'history_integrity':'NOT_CHECKED_USE_EXPLICIT_HISTORY_COMMAND',
            'action_authorization':'NOT_VERIFIED','content_and_media_quality':'NOT_CHECKED',
            'execution_authorized':False,'render_unblocked':False,'publication_authorized':False,
            'platform_acceptance':'NOT_ESTABLISHED_BY_THIS_MODULE','auth_mode_changed':False,
            'external_calls':0,'processes_started':0,'approval_created':False}

def strict_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('Duplicate JSON key')
            out[k]=v
        return out
    def bad(_):raise ValueError('Nonfinite JSON number')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def H(x):return hashlib.sha256(x).hexdigest()
def hexsha(x):return isinstance(x,str) and HEX.fullmatch(x) is not None

def control(root,rel,suffix):
    if not isinstance(rel,str) or not rel or '\\' in rel:raise ValueError('Project-relative control path required')
    r=Path(rel)
    if r.is_absolute() or '..' in r.parts or r.suffix!=suffix:raise ValueError('Invalid control path/type')
    if any(t in part.lower() for part in r.parts for t in ('.env','credential','secret','password','token','private')):raise ValueError('Private/non-control path refused')
    root=Path(root).resolve();p=root/r
    if not p.resolve().is_relative_to(root):raise ValueError('Control path escapes project')
    for a in (p,*p.parents):
        if not a.is_relative_to(root):break
        if a.is_symlink():raise ValueError('Linked control input refused')
    if not p.is_file() or p.stat().st_size>MAX:raise ValueError('Missing/oversized control input')
    return p.read_bytes()

def inspect_history(root,events,head):
    """Verify supplied observation bytes only, independent of their old live paths.
    No session activation, preserved-reference resolution, signed-head assertion,
    request completion repair, replay permission or cumulative-history recovery.
    """
    raw=control(root,events,'.jsonl');savedraw=control(root,head,'.json')
    lines=raw.splitlines()
    if not lines or len(lines)>2000 or any(not x.strip() for x in lines):raise ValueError('Empty/oversized/blank-row ledger')
    rows=[strict_json(x) for x in lines];saved=strict_json(savedraw)
    if not all(isinstance(x,dict) for x in rows) or not isinstance(saved,dict):raise ValueError('Control objects required')
    scope=rows[0].get('scope')
    if rows[0].get('kind')!='observation-start' or not isinstance(scope,dict):raise ValueError('Observation origin required; signed ledgers are not this command')
    if scope.get('schema') not in ('ledger.observation-scope.v1','ledger.research-registration-scope.v1') or scope.get('history')!='UNKNOWN':raise ValueError('Known observation schema and UNKNOWN required')
    cap=scope.get('max_new_requests')
    if type(cap)is not int or not 0<=cap<=2:raise ValueError('Invalid observation request cap')
    previous='0'*64;reserved=set();completed=set();hashes=[]
    for index,row in enumerate(rows,1):
        if type(row.get('seq'))is not int or row['seq']!=index or row.get('previous_sha256')!=previous:raise ValueError('Chain reordered/truncated')
        if index>1:
            kind=row.get('kind');rid=row.get('request_id')
            if kind=='reserve':
                if not hexsha(rid) or rid in reserved or not hexsha(row.get('context_sha256')) or not isinstance(row.get('journal'),str):raise ValueError('Invalid/duplicate reservation')
                reserved.add(rid)
            elif kind=='complete':
                if rid not in reserved or rid in completed or not hexsha(row.get('journal_sha256')):raise ValueError('Invalid/duplicate completion')
                completed.add(rid)
            else:raise ValueError('Unknown observation event')
        previous=H(canonical(row));hashes.append(previous)
    if len(reserved)>cap:raise ValueError('Recorded scope cap exceeded')
    expected={'schema':'ledger.observation-head.v1','scope_sha256':H(canonical(scope)),
              'head_sha256':previous,'events':len(rows),'reserved_new_requests':len(reserved),'historical_usage':'UNKNOWN'}
    if type(saved.get('events'))is not int or type(saved.get('reserved_new_requests'))is not int:raise ValueError('Head counts must be integers, not booleans')
    if saved!=expected:raise ValueError('Current supplied head mismatch; preserve, never repair/reset')
    return {'schema':'ledger.history-integrity-report.v1','status':'HISTORY_INTEGRITY_ONLY',
            'events':len(rows),'reserved_new_requests':len(reserved),'completed_new_requests':len(completed),
            'unresolved_reservations':len(reserved-completed),'historical_usage':'UNKNOWN',
            'lifetime_api_calls':None,'events_file_sha256':H(raw),'head_file_sha256':H(savedraw),
            'committed_event_sha256':hashes,'scope_schema':scope['schema'],
            'limitations':'Byte chain only; no source truth, live journal/reference verification, signed provenance, quota, platform acceptance or action authorization.',
            'action_authorization':'NOT_CHECKED','quality':'NOT_CHECKED','session_activated':False,
            'render_unblocked':False,'approval_created':False,'external_calls':0,'processes_started':0}
