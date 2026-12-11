"""One narrowly scoped, hash-bound local-operation decision per episode.
Cooperative current-chat record, NOT authentication, media acceptance or a platform grant.
No expiry upgrade of candidate/paid/publication/recovery authorizations; legacy paths stay.
"""
from pathlib import Path
import argparse,hashlib,json,re,uuid,time
SCHEMA='ledger.routine-consent.v1'
RECORD='.ledger/ROUTINE_CONSENT.json'
ADOPTION='.ledger/ROUTINE_ADOPTION.json'
ATTEMPT='.ledger/ROUTINE_OPENING_ATTEMPT.json'
REVOKED='.ledger/ROUTINE_CONSENT_REVOKED.json'
ACTIONS=('audio-intake','timing-import','receipt-import','source-compilation','local-checks','opening-sample','local-packaging')
EXCLUDED=('candidate-full','final-full','paid','provider-request','data-transmission','install','upload','publication','recovery','retry','media-acceptance','checkpoint')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def read(p):
 from current_consent import read
 return read(p)
def safe(root,rel):
 root=Path(root).resolve();p=root/rel
 if not isinstance(rel,str) or Path(rel).is_absolute() or '..' in Path(rel).parts or '\\' in rel or not p.resolve().is_relative_to(root) or any(x.is_symlink() for x in [p,*p.parents] if x.is_relative_to(root)):raise ValueError('Safe project-local routine path required')
 return p
def context(project):
 from current_consent import project as fresh
 p,c=fresh(project,True)
 return p,c

def kit_files():
 here=Path(__file__).resolve().parent
 from workflow_state import kit_config
 import build_identity
 root=build_identity.root_from()
 refs={'motion_tokens':kit_config('motion_tokens.json'),'brand':kit_config('BRAND_DIRECTION.json'),'audio_policy':kit_config('AUDIO_POLICY.json'),'routine_implementation':Path(__file__)}
 brief=root/'../docs/archive/TOOLCHAIN-RULES/style-brief.md' if root else here/'STYLE_BRIEF.md'
 refs['style_brief']=brief
 hashes={n:sha(p) for n,p in refs.items()}
 if root:hashes['canonical_source_sha256']=build_identity.status(root)['canonical_source_sha256']
 return hashes

def bindings(root,c):
 from audioflow.owner_audio import _verify_text_lock,_script_path
 script=_script_path(root,None)
 from audioflow.core import Blocked
 try:_verify_text_lock(script)
 except Blocked as e:raise ValueError('Valid Text Lock required: '+str(e)) from None
 script_rel=script.relative_to(root).as_posix();lock_rel=script.with_suffix('.text-lock.json').relative_to(root).as_posix()
 export=read(safe(root,'AUDIO_HANDOFF/NARRATION_EXPORT.json'))
 if export['script_sha256']!=sha(script) or export['narration_sha256']!=sha(safe(root,'AUDIO_HANDOFF/NARRATION_SCRIPT.txt')):raise ValueError('Narration export is stale; no routine permission')
 refs=[script_rel,lock_rel,'AUDIO_HANDOFF/NARRATION_SCRIPT.txt','AUDIO_HANDOFF/NARRATION_EXPORT.json','AUDIO_HANDOFF/NARRATION_SHOTS.json']
 refs+=['OWNER_AUDIO/'+n for n in ['narration_master.wav','timing.json','words.json','timing_report.json']]
 if safe(root,'OWNER_AUDIO/groq_raw.json').is_file():refs+=['OWNER_AUDIO/groq_raw.json']
 import workflow_state as W
 policies=kit_files();policies['effective_audio_policy']=digest(W.policy());policies['effective_audio_aliases']=digest(W.aliases(root))
 return {'files':{n:sha(safe(root,n)) for n in refs},'policies':policies,'run_key':c['run_key'],'project_id':c['authorization_origin']['project_id'],'host':c['host']}

def write_new(p,d):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())

def record(project,message,intent_ref):
 root,c=context(project)
 if not isinstance(message,str) or not message.strip() or len(message)>8000 or not isinstance(intent_ref,str) or not intent_ref.startswith('current-chat:') or not 14<len(intent_ref)<1001:raise ValueError('Actual current owner message and traceable current-chat reference required')
 if safe(root,RECORD).exists():raise ValueError('Routine consent already recorded; preserve it, do not silently renew or broaden it')
 d={'schema':SCHEMA,'authentication':'CURRENT_CHAT_RECORDED_UNAUTHENTICATED','record_id':uuid.uuid4().hex,'recorded_at':int(time.time()),'owner_message':message,'intent_reference':intent_ref,'bindings':bindings(root,c),'actions':list(ACTIONS),'excluded':list(EXCLUDED),'opening':{'first_frame':0,'max_seconds':60,'max_attempts':1},'limits':'Local standing episode scope only; no acceptance, independent finding, provider, spend, install, candidate, publication or recovery grant. Checkpoints need NO consent.'}
 d['seal']=digest(d);write_new(safe(root,RECORD),d);return {'status':'RECORDED','line':'Routine consent recorded once; exact episode inputs bound. Candidate/paid/irreversible actions remain separate.'}

def verify(project,action,*,require_adoption=False):
 if action not in ACTIONS:raise ValueError('Not covered by routine consent: '+str(action))
 root,c=context(project);p=active_record(root)
 if safe(root,REVOKED).exists():raise ValueError('Routine consent revoked; retained for evidence only')
 d=read(p);seal=d.get('seal');unsigned={k:v for k,v in d.items() if k!='seal'}
 if set(d)!={'schema','authentication','record_id','recorded_at','owner_message','intent_reference','bindings','actions','excluded','opening','limits','seal'} or d.get('authentication')!='CURRENT_CHAT_RECORDED_UNAUTHENTICATED' or d.get('schema')!=SCHEMA or digest(unsigned)!=seal or d.get('actions')!=list(ACTIONS) or d.get('excluded')!=list(EXCLUDED) or d.get('opening')!={'first_frame':0,'max_seconds':60,'max_attempts':1}:raise ValueError('Routine consent record changed or scope broadened')
 if d.get('bindings')!=bindings(root,c):raise ValueError('Routine consent invalidated: script/audio/timing/package or policy changed')
 if require_adoption:
  a=read(adoption_file(root))
  if a.get('consent_sha256')!=sha(p):raise ValueError('Routine adoption belongs to another decision')
  for n,h in a['files'].items():
   if sha(safe(root,n))!=h:raise ValueError('Routine adoption invalidated: '+n)
 return d

def optional(project,action):
 # Intake/import never gains a new consent prompt; validate an existing decision if adopted.
 root=Path(project).resolve()
 if safe(root,RECORD).is_file():return verify(root,action)
 return None

def adopt(project):
 root,c=context(project);d=verify(root,'timing-import');host=c['host']
 t=read(safe(root,host+'/src/data/timing.json'));raw=read(safe(root,'OWNER_AUDIO/timing.json'))
 if not str(t.get('timing_basis','')).startswith('owner-audio/') or t.get('owner_package_timing_sha256')!=sha(safe(root,'OWNER_AUDIO/timing.json')) or t.get('estimated') is not True or t.get('alignment_status')!='UNVERIFIED':raise ValueError('One owner timing source, honest labels and exact origin SHA required')
 receipt=read(safe(root,'audio/AUDIO_INTAKE_RECEIPT.json'))
 if receipt['master']['sha256']!=d['bindings']['files']['OWNER_AUDIO/narration_master.wav'] or raw['audio_sha256']!=receipt['master']['sha256']:raise ValueError('Adoption master hash mismatch')
 refs=[host+'/src/data/timing.json',host+'/public/audio/narration.wav','audio/AUDIO_INTAKE_RECEIPT.json']
 a={'schema':SCHEMA,'consent_sha256':sha(active_record(root)),'files':{n:sha(safe(root,n)) for n in refs},'timing_label':'estimated / UNVERIFIED; owner listening is separate','scope':'Derived artifact binding only, no approval inferred'}
 p=adoption_file(root)
 if p.exists():
  if read(p)!=a:raise ValueError('Adopted runtime changed; prior decision is not renewable implicitly')
 else:write_new(p,a)
 return {'status':'ADOPTED','line':'Routine input adoption bound to the single runtime timing and unchanged master.'}

def opening(project,frames,fps,*,execution_id=None,input_sha256=None):
 root,c=context(project);d=verify(root,'opening-sample',require_adoption=True)
 if not isinstance(frames,str) or not re.fullmatch(r'0-\d+',frames) or isinstance(fps,bool) or not isinstance(fps,(int,float)) or not fps>0 or int(frames.split('-')[1])+1>fps*d['opening']['max_seconds']:raise ValueError('Routine scope is one frame-zero opening sample of at most 60 seconds')
 p=safe(root,ATTEMPT)
 if p.exists():raise ValueError('Routine opening attempt already reserved; no automatic rerender/retry')
 if execution_id is not None:
  if not re.fullmatch('[a-f0-9]{32}',execution_id) or not isinstance(input_sha256,str) or not re.fullmatch('[a-f0-9]{64}',input_sha256):raise ValueError('Exact guarded launch and input identity required')
  write_new(p,{'schema':SCHEMA,'consent_sha256':sha(active_record(root)),'frames':frames,'fps':fps,'execution_id':execution_id,'inputs_sha256':input_sha256,'status':'RESERVED_NO_ACCEPTANCE','retry':'Not granted; inspect original execution and retained evidence'})
 return {'status':'ROUTINE_OPENING_AUTHORIZED','acceptance':False,'reserved':execution_id is not None}

def revoke(project,message,intent_ref):
 root,c=context(project)
 if not message or not intent_ref.startswith('current-chat:'):raise ValueError('Actual revocation message and current-chat reference required')
 write_new(safe(root,REVOKED),{'schema':SCHEMA,'reason':message,'intent_reference':intent_ref,'record_sha256':sha(active_record(root))});return {'status':'REVOKED','line':'Routine authority revoked; original evidence retained. Checkpoints remain allowed.'}

def main(argv=None):
 import sys
 values=list(sys.argv[1:] if argv is None else argv)
 if values and values[0]=='rebind':
  ap=argparse.ArgumentParser();ap.add_argument('op');ap.add_argument('project');ap.add_argument('--from',dest='source',required=True);ap.add_argument('--message',required=True);ap.add_argument('--intent-ref',required=True);a=ap.parse_args(values);print(json.dumps(rebind(a.project,a.source,a.message,a.intent_ref)));return 0
 ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='cmd',required=True)
 for cmd in ['record','adopt','show','revoke']:
  q=sub.add_parser(cmd);q.add_argument('project')
  if cmd in ['record','revoke']:q.add_argument('--message',required=True);q.add_argument('--intent-ref',required=True)
 a=ap.parse_args(argv)
 try:
  if a.cmd=='record':r=record(a.project,a.message,a.intent_ref)
  elif a.cmd=='revoke':r=revoke(a.project,a.message,a.intent_ref)
  elif a.cmd=='adopt':r=adopt(a.project)
  else:r={'status':'VALID','line':'Routine decision valid for exact current inputs; no media acceptance inferred.'};verify(a.project,'local-checks')
  print(r['line']);return 0
 except (ValueError,OSError,KeyError,TypeError) as e:print('ROUTINE BLOCKED: '+str(e));return 2


def active_record(root):
 pointer=safe(root,'.ledger/ROUTINE_ACTIVE.json')
 if not pointer.exists():return safe(root,RECORD)
 p=read(pointer);target=safe(root,p['file'])
 if sha(target)!=p['sha256']:raise ValueError('Active routine decision changed')
 return target

def adoption_file(root):
 p=active_record(root)
 return safe(root,ADOPTION) if p==safe(root,RECORD) else safe(root,'.ledger/routine-adoptions/'+sha(p)+'.json')

def rebind(project,source,message,intent_ref):
 root,c=context(project)
 if safe(root,REVOKED).exists():raise ValueError('Revoked routine decision cannot be rebound')
 old_path=safe(root,source);old=read(old_path);unsigned={k:v for k,v in old.items() if k!='seal'}
 if old.get('schema')!=SCHEMA or digest(unsigned)!=old.get('seal') or old.get('actions')!=list(ACTIONS) or old.get('excluded')!=list(EXCLUDED):raise ValueError('Invalid original routine decision')
 current=bindings(root,c)
 for k in ('files','run_key','project_id','host'):
  if old['bindings'].get(k)!=current.get(k):raise ValueError('Routine content identity changed; no consent transfer')
 if not message or not intent_ref.startswith('current-chat:') or len(intent_ref)<15:raise ValueError('Actual current owner rebind decision required')
 if old['bindings']==current:return {'status':'NOOP','original_retained':True}
 d={**old,'record_id':digest({'old':sha(old_path),'bindings':current,'message':message,'intent_ref':intent_ref}), 'recorded_at':int(time.time()),'owner_message':message,'intent_reference':intent_ref,'bindings':current};d.pop('seal',None);d['seal']=digest(d)
 from project_transaction import apply
 from scene_compiler import raw_json
 rel='.ledger/routine-history/'+d['record_id']+'.json';pointer={'file':rel,'sha256':digest_bytes(raw_json(d)),'previous_file':source,'previous_sha256':sha(old_path),'scope':'Same actions only; prior attempts and revocations retained'}
 return apply(root,{rel:raw_json(d),'.ledger/ROUTINE_ACTIVE.json':raw_json(pointer)})

def digest_bytes(raw):return hashlib.sha256(raw).hexdigest()

if __name__=='__main__':raise SystemExit(main())
