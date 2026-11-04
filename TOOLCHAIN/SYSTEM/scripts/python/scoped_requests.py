"""Opt-in observation accounting. UNKNOWN past is never a numeric lifetime total.
Cooperative manual mode, not hostile-agent isolation or cross-machine discovery.
No provider transport, retry, key handling or approval fabrication in this module.
"""
import contextlib,fcntl,hashlib,json,os,re
from datetime import datetime
from pathlib import Path
from artifact_security import canonical
SCHEMA='ledger.manual-observation-session.v1'
HEAD='ledger.observation-head.v1'
SPEC='ledger.observation-scope.v1'
LOCAL='ledger.research-registration-scope.v1'
H=lambda x:hashlib.sha256(x).hexdigest()
def digest(x):return H(canonical(x))
def fail(msg):raise ValueError(msg)
def shahex(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def regular(p):
 p=Path(p)
 if any(x.is_symlink() for x in (p,*p.parents)):fail('Symlink accounting path prohibited')
 return p

def atomic(path,obj):
 path=regular(path);tmp=path.with_name(path.name+'.pending')
 # Never overwrite a leftover crash file; explicit reconciliation required.
 fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'wb') as f:f.write(canonical(obj)+b'\n');f.flush();os.fsync(f.fileno())
 os.replace(tmp,path);syncdir(path.parent)
def syncdir(path):
 fd=os.open(path,os.O_RDONLY)
 try:os.fsync(fd)
 finally:os.close(fd)
@contextlib.contextmanager
def locked(folder):
 folder=regular(folder)
 if not folder.is_dir():fail('Observation store missing; no automatic bootstrap')
 lock=regular(folder/'.lock');fd=os.open(lock,os.O_CREAT|os.O_RDWR,0o600)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX);yield
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
def local_spec(spec):
 return isinstance(spec,dict) and spec.get('schema')==LOCAL

def validate_local_spec(spec):
 keys={'schema','action','project_root','run_key','input_files','history','max_new_requests','observation_started_at','legacy_references','observation_limitations'}
 if set(spec)!=keys or spec['action']!='register-research-only':fail('Exact research-registration-only scope required')
 if spec['history']!='UNKNOWN' or type(spec['max_new_requests']) is not int or spec['max_new_requests']!=0:fail('Local registration requires UNKNOWN and exactly zero external requests')
 for k in ('project_root','run_key','observation_limitations'):
  if not isinstance(spec[k],str) or not spec[k].strip():fail('Missing local registration binding: '+k)
 root=regular(spec['project_root'])
 if not root.is_absolute() or root.resolve()!=root:fail('Exact absolute project root required')
 stamp=datetime.fromisoformat(spec['observation_started_at'].replace('Z','+00:00'))
 if stamp.tzinfo is None:fail('Registration timestamp needs timezone')
 if not isinstance(spec['input_files'],dict) or not spec['input_files']:fail('Actual research input hashes required')
 for name,h in spec['input_files'].items():
  rel=Path(name)
  if not isinstance(name,str) or not name or rel.is_absolute() or '..' in rel.parts or '\\' in name or not shahex(h):fail('Invalid registration input')
  p=regular(root/rel)
  if not p.resolve().is_relative_to(root) or not p.is_file() or H(p.read_bytes())!=h:fail('Registration source missing or changed')
 if not isinstance(spec['legacy_references'],list):fail('Explicit retained evidence list required')
 for ref in spec['legacy_references']:
  if not isinstance(ref,dict) or set(ref)!={'path','status','sha256'} or ref['status'] not in ('PRESERVE','UNAVAILABLE') or not isinstance(ref['path'],str) or not ref['path']:fail('Invalid retained reference')
  if ref['status']=='PRESERVE' and not shahex(ref['sha256']):fail('Retained bytes need exact hash')
  if ref['status']=='UNAVAILABLE' and ref['sha256'] is not None:fail('Unknown legacy hash must stay null')
 return spec

def validate_spec(spec):
 if local_spec(spec):return validate_local_spec(spec)
 keys={'schema','provider','provider_project_id','content_project_id','run_key','plan_sha256','acquisition_sha256','observation_started_at','history','max_new_requests','free_only','legacy_references','observation_limitations'}
 if not isinstance(spec,dict) or set(spec)!=keys or spec['schema']!=SPEC:fail('Explicit observation scope required')
 if spec['provider']!='Google Gemini' or spec['history']!='UNKNOWN' or spec['free_only'] is not True:fail('UNKNOWN history and USD0 free-only scope required')
 if type(spec['max_new_requests']) is not int or not 0<spec['max_new_requests']<=2:fail('Observation route allows one or two normal TTS requests only')
 if not shahex(spec['plan_sha256']) or not shahex(spec['acquisition_sha256']):fail('Exact plan and logical narration identity required')
 for k in ('provider_project_id','content_project_id','run_key','observation_started_at','observation_limitations'):
  if not isinstance(spec[k],str) or not spec[k].strip():fail('Missing observation binding: '+k)
 try:
  stamp=datetime.fromisoformat(spec['observation_started_at'].replace('Z','+00:00'))
  if stamp.tzinfo is None:fail('Observation timestamp must include timezone')
 except (TypeError,ValueError):fail('Valid documented observation timestamp required')
 if not isinstance(spec['legacy_references'],list):fail('Explicit existing/missing legacy references required')
 for ref in spec['legacy_references']:
  if not isinstance(ref,dict) or set(ref)!={'path','status','sha256'} or ref['status'] not in ('PRESERVE','UNAVAILABLE'):fail('Invalid legacy reference')
  if not isinstance(ref['path'],str) or not ref['path']:fail('Legacy reference needs path/description')
  if ref['status']=='PRESERVE' and not shahex(ref['sha256']):fail('Known legacy bytes need exact hash')
  if ref['status']=='UNAVAILABLE' and ref['sha256'] is not None:fail('Missing legacy hash must remain null')
 return spec

def preserve_refs(spec):
 for ref in spec['legacy_references']:
  if ref['status']=='PRESERVE':
   p=regular(ref['path'])
   if not p.is_file() or H(p.read_bytes())!=ref['sha256']:fail('Preserved legacy reference changed/missing; stop, do not replace')

def scope_key(spec):
 if local_spec(spec):return digest({k:spec[k] for k in ('schema','action','project_root','run_key')})
 return digest({k:spec[k] for k in ('provider','provider_project_id','content_project_id','acquisition_sha256')})

def start_event(spec):return {'seq':1,'previous_sha256':'0'*64,'kind':'observation-start','scope':validate_spec(spec)}
def head_of(events):
 return {'schema':HEAD,'scope_sha256':digest(events[0]['scope']),'head_sha256':digest(events[-1]),'events':len(events),'reserved_new_requests':sum(e['kind']=='reserve' for e in events),'historical_usage':'UNKNOWN'}

def _read(folder,spec):
 folder=regular(folder);validate_spec(spec);preserve_refs(spec)
 for n in ('events.jsonl','head.json'):
  if not regular(folder/n).is_file():fail('Observation log/head missing; never reconstruct or reset')
 events=[json.loads(line) for line in (folder/'events.jsonl').read_bytes().splitlines()]
 if not events or events[0]!=start_event(spec):fail('Observation origin/scope changed')
 prev='0'*64;res={};done=set()
 for i,e in enumerate(events,1):
  if e.get('seq')!=i or e.get('previous_sha256')!=prev:fail('Observation log reordered/truncated')
  if i>1:
   kind=e.get('kind');rid=e.get('request_id')
   if kind=='reserve':
    if not shahex(rid) or rid in res or not isinstance(e.get('journal'),str) or not shahex(e.get('context_sha256')):fail('Invalid or repeated request reservation')
    res[rid]=e
   elif kind=='complete':
    if rid not in res or rid in done or not shahex(e.get('journal_sha256')):fail('Invalid completion reference')
    done.add(rid)
   else:fail('Unknown observation event')
  prev=digest(e)
 saved=json.loads((folder/'head.json').read_bytes());at=saved.get('events',0)
 if type(at)is not int or not 1<=at<=len(events) or saved!=head_of(events[:at]):fail('Observation does not extend retained head; never reset')
 if len(res)>spec['max_new_requests']:fail('Observation request cap exceeded')
 return events,res,done

def _append(folder,events,kind,**data):
 e={'seq':len(events)+1,'previous_sha256':digest(events[-1]),'kind':kind,**data}
 p=regular(folder/'events.jsonl')
 with p.open('ab') as f:f.write(canonical(e)+b'\n');f.flush();os.fsync(f.fileno())
 events.append(e);atomic(folder/'head.json',head_of(events))
 return e

def initialize(folder,spec):
 """Called only AFTER actual session confirmation. Existing stores never reset."""
 folder=regular(folder);validate_spec(spec);preserve_refs(spec)
 folder.parent.mkdir(parents=True,exist_ok=True)
 # Parent-level lock also serializes first creation across processes.
 with locked(folder.parent):
  if folder.exists():
   with locked(folder):_read(folder,spec)
   return
  folder.mkdir(mode=0o700);syncdir(folder.parent)
  event=start_event(spec)
  with (folder/'events.jsonl').open('xb') as f:f.write(canonical(event)+b'\n');f.flush();os.fsync(f.fileno())
  atomic(folder/'head.json',head_of([event]));syncdir(folder)

def inspect(folder,spec):
 folder=Path(folder)
 with locked(folder):events,_,_=_read(folder,spec);return head_of(events)

def validate_session(d):
 import manual_chat as M,uuid
 keys={'schema','mode','session_id','run_key','project_root','goal','budget','state_file','state_head_file','observation','modules','human_confirmation'}
 if not isinstance(d,dict) or set(d)!=keys or d['schema']!=SCHEMA or d['mode']!=M.MODE:fail('Explicit observation session required')
 uuid.UUID(d['session_id']);spec=validate_spec(d['observation'])
 root=regular(d['project_root']).resolve();p=regular(root/'PROJECT.json')
 if local_spec(spec) and str(root)!=spec['project_root']:fail('Registration session/project mismatch')
 if json.loads(p.read_text())['run_key']!=d['run_key'] or spec['run_key']!=d['run_key']:fail('Observation project/run mismatch')
 if not isinstance(d['budget'],dict) or any(type(d['budget'].get(k)) is not int for k in ('max_api_calls','max_cost_minor')) or d['budget']!={'max_api_calls':spec['max_new_requests'],'max_cost_minor':0,'currency':'USD'}:fail('Observation budget differs from exact bounded USD0 scope')
 log=regular(d['state_file']);head=regular(d['state_head_file'])
 if not log.is_absolute() or head!=log.parent/'head.json' or log.name!='events.jsonl' or log.resolve().is_relative_to(root):fail('Stable external observation log/head required')
 if log.parent.name!=scope_key(spec):fail('Store path must bind exact scope identity')
 if not isinstance(d['goal'],str) or not d['goal'].strip():fail('Explicit goal required')
 if set(d['modules'])!={'production','workflow','audioflow','research'} or not all(shahex(v) for v in d['modules'].values()):fail('Complete module commitments required')
 request={k:v for k,v in d.items() if k!='human_confirmation'}
 M.confirmation(d['human_confirmation'],'manual-session-start',digest(request));return d

def session_state(d):
 validate_session(d);return inspect(Path(d['state_file']).parent,d['observation'])

def draft(project,store,spec,manifest,goal,out):
 import manual_chat as M,uuid
 root=Path(project).resolve();spec=validate_spec(spec);modules=json.loads(Path(manifest).read_text())['modules']
 for e in modules.values():
  if digest({'source_files':e['source_files'],'runtime_files':e['runtime_files']})!=e['sha256']:fail('Invalid module commitment')
 folder=Path(store).resolve()/scope_key(spec)
 if folder.is_relative_to(root):fail('Keep observation accounting outside content project')
 d={'schema':SCHEMA,'mode':M.MODE,'session_id':str(uuid.uuid4()),'run_key':json.loads((root/'PROJECT.json').read_text())['run_key'],'project_root':str(root),'goal':goal,'budget':{'max_api_calls':spec['max_new_requests'],'max_cost_minor':0,'currency':'USD'},'state_file':str(folder/'events.jsonl'),'state_head_file':str(folder/'head.json'),'observation':spec,'modules':{n:e['sha256'] for n,e in modules.items()},'human_confirmation':None}
 req={k:v for k,v in d.items() if k!='human_confirmation'};h=digest(req)
 # Draft validation only, never persisted as a confirmation.
 placeholder={'decision':'APPROVE','purpose':'manual-session-start','request_sha256':h,'chat_url':'session://DRAFT-NOT-AUTHORIZATION','message_reference':'DRAFT','verbatim_user_message':'DRAFT NOT APPROVAL'}
 validate_session({**d,'human_confirmation':placeholder});M.write_new(out,d)
 return {'draft':str(out),'request_sha256':h,'status':'DRAFT_NOT_AUTHORIZED','accounting':'NEW_REQUESTS_ONLY_HISTORY_UNKNOWN'}

def current_session():
 import manual_chat as M
 if M.mode()!=M.MODE:return None
 # An explicitly selected manual session must be valid, never silent fallback.
 d,_=M.load_session()
 return d if d['schema']==SCHEMA else None

def context(project,plan):
 d=current_session()
 if d is None:return None
 spec=d['observation']
 if local_spec(spec):fail('Research-registration-only session cannot authorize Audioflow execution')
 if Path(project['root']).resolve()!=Path(d['project_root']).resolve() or project['config']['project_id']!=spec['content_project_id']:fail('Audio project differs from observation scope')
 from audioflow.workflow import synthesis_identity
 if synthesis_identity(project)!=spec['acquisition_sha256']:fail('Logical narration differs from observation origin')
 if plan['consent_sha256']!=spec['plan_sha256']:fail('Exact observation audio plan changed')
 if any(r['provider']!='gemini_interactions_tts' for r in plan['external_requests']):fail('Observation route permits bounded Gemini TTS only')
 if sum(r['maximum_requests'] for r in plan['external_requests'])>spec['max_new_requests']:fail('Plan exceeds observation cap')
 # No quota inference or provider/project eligibility claim is made here.
 return {'spec':spec,'folder':str(Path(d['state_file']).parent),'project_root':str(project['root']),'plan_sha256':plan['consent_sha256']}

def validate_context(ctx):
 d=current_session()
 if d is None:
  if ctx is not None:fail('Observation context without active exact session')
  return None
 if local_spec(d['observation']):fail('Zero-request registration scope prohibits every transport dispatch')
 expected={'spec':d['observation'],'folder':str(Path(d['state_file']).parent),'project_root':d['project_root'],'plan_sha256':d['observation']['plan_sha256']}
 if ctx!=expected:fail('Missing/changed observation execution context at transport boundary')
 return ctx

def check_clear(ctx):
 if ctx is not None and local_spec(ctx.get('spec')):fail('Registration scope cannot acquire audio')
 if ctx is None:return
 with locked(Path(ctx['folder'])):
  _,res,done=_read(Path(ctx['folder']),ctx['spec'])
  if set(res)-done:fail('RECONCILIATION_REQUIRED: known observation reservation unfinished; no implicit release/retry')

def dispatch(ctx,request_id,journal,prepare,send):
 """Reserve + fsync existing journal BEFORE callback. Failure retains capacity."""
 validate_context(ctx)
 if ctx is None:prepare();return send()
 folder=Path(ctx['folder']);spec=ctx['spec'];journal=regular(journal).resolve()
 if not journal.is_relative_to(Path(ctx['project_root']).resolve()):fail('Request journal outside bound project')
 with locked(folder):
  events,res,done=_read(folder,spec)
  if set(res)-done:fail('RECONCILIATION_REQUIRED: unfinished reservation blocks dispatch')
  if request_id in res:fail('Request already reserved; no replay or new budget')
  if len(res)>=spec['max_new_requests']:fail('Observation cap exhausted before dispatch')
  _append(folder,events,'reserve',request_id=request_id,journal=str(journal),context_sha256=digest(ctx))
  prepare()  # Existing journal write + file and directory fsync.
 # Reservation remains unfinished until real response/cache commit is complete.
 return send()

def complete(ctx,request_id,journal):
 if ctx is not None and local_spec(ctx.get('spec')):fail('Registration scope has no external completion')
 if ctx is None:return
 validate_context(ctx);folder=Path(ctx['folder']);journal=regular(journal)
 with locked(folder):
  events,res,done=_read(folder,ctx['spec'])
  if request_id not in res or request_id in done or str(journal.resolve())!=res[request_id]['journal']:fail('Completion not bound to reserved request')
  row=json.loads(journal.read_bytes())
  if row.get('status')!='CACHED':fail('Only durable successful original journal can complete reservation')
  with journal.open('rb') as f:os.fsync(f.fileno())
  syncdir(journal.parent)
  _append(folder,events,'complete',request_id=request_id,journal_sha256=H(journal.read_bytes()))

def reference_state(d,ref):
 """Validate an actual committed prefix for research decision references."""
 folder=Path(d['state_file']).parent
 with locked(folder):
  events,_,_=_read(folder,d['observation']);at=ref.get('events',0)
  if type(at)is not int or not 1<=at<=len(events) or ref!=head_of(events[:at]):fail('Observation reference is not a committed prefix')
  return ref
