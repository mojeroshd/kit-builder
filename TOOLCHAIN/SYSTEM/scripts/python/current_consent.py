"""Fresh-project current-chat consent: cooperative records, NOT signatures or platform tokens.
No mode switch, old session, external trust root, history reset, provider call or rendering.
Local files cannot authenticate a human against an agent with write access. The operator
must have actual current scoped user intent and obey any platform approvals/denials.
"""
from pathlib import Path
import argparse,hashlib,json,re,time,uuid
CONTRACT='ledger.current-chat-consent.v1'
LABEL='CURRENT_CHAT_RECORDED_UNAUTHENTICATED'
H=lambda b:hashlib.sha256(b).hexdigest()
HEX=re.compile(r'[a-f0-9]{64}\Z')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def read(p):
 p=Path(p)
 if p.is_symlink() or not p.is_file() or p.stat().st_size>2_000_000:raise ValueError('Safe bounded consent/project record required')
 def pairs(xs):
  out={}
  for k,v in xs:
   if k in out:raise ValueError('Duplicate field')
   out[k]=v
  return out
 return json.loads(p.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite field')))
def project(root,required=False):
 from locked_setup import plain
 root=plain(root)
 for p in [root,*root.parents]:
  f=p/'PROJECT.json'
  if not f.exists():continue
  c=read(f)
  if not isinstance(c,dict):raise ValueError('Project object required')
  from review_domain import check_project
  check_project(p,c)
  if c.get('authorization_contract')!=CONTRACT:
   if required:raise ValueError('Legacy project is not a fresh unsigned-contract project; no automatic migration')
   return None
  if c.get('schema')!='ledger.project-workflow.v1':raise ValueError('New project schema required')
  a=c.get('authorization_origin')
  if not isinstance(a,dict) or set(a)!={'project_id','created_at','creator'} or a['creator']!='project-init-v22' or type(a['created_at'])is not int or a['created_at']<=0:raise ValueError('Invalid fresh-project contract origin')
  uuid.UUID(a['project_id'])
  if not isinstance(c.get('run_key'),str) or not c['run_key'].strip():raise ValueError('Project Run Key required')
  return p,c
 if required:raise ValueError('Fresh PROJECT.json required; source kit policy is not action consent')
 return None

def allowed(expected,c):
 if not isinstance(expected,dict):raise ValueError('Exact action payload required')
 if expected.get('schema')=='ledger.owner-authorization.v1':
  if set(expected)!={'schema','run_key','scope','artifact_sha256','record_sha256','source_inventory_sha256'} or expected['run_key']!=c['run_key'] or expected['scope'] not in {'preview-acceptance','final-acceptance','final-render-consent','candidate-render-consent','publication-consent','editorial-test-route'}:raise ValueError('Current project/action scope mismatch')
  if any(not isinstance(expected[k],str) or not HEX.fullmatch(expected[k]) for k in ['artifact_sha256','record_sha256','source_inventory_sha256']):raise ValueError('Exact artifact/record/source hashes required')
 elif expected.get('schema')=='ledger.render-recovery.v1':
  if expected.get('operation')!='UNLOCK_ONLY_NO_RETRY_NO_MEDIA_ACCEPTANCE':raise ValueError('Recovery is not render/retry/media acceptance')
 else:raise ValueError('No unsigned lifetime checkpoint, transcript waiver, module owner approval or arbitrary action')

def editorial_exception(document,run_key):
 """Specific editorial exception in an existing review document; no signature/waiver."""
 if not isinstance(document,dict) or document.get('run_key')!=run_key or document.get('scope')!='editorial-test-route' or document.get('decision')!='ALLOW_EDITORIAL_TEST':raise ValueError('Explicit named-episode editorial exception required')
 for key in ('topic_check_topic','exception','owner_message_reference'):
  if not isinstance(document.get(key),str) or not document[key].strip():raise ValueError('Editorial exception needs '+key)
 reference=document['owner_message_reference']
 if not reference.startswith('current-chat:') or not 14<len(reference)<1001:raise ValueError('Traceable current owner message reference required')
 return document

def make(expected,root,intent_reference):
 p,c=project(root,True);allowed(expected,c)
 if not isinstance(intent_reference,str) or not intent_reference.startswith('current-chat:') or not 14<len(intent_reference)<1001:raise ValueError('Actual current-chat user-intent reference required; this is not authentication')
 now=int(time.time())
 return {'schema':CONTRACT,'authentication':LABEL,'project_root':'.' if expected.get('scope')=='editorial-test-route' else str(p.resolve()),'project_id':c['authorization_origin']['project_id'],'payload':expected,'intent_reference':intent_reference,'recorded_at':now,'expires_at':now+86400}

def verify(proof,expected,root,mode,relocatable_editorial=False):
 if mode not in {'dispatch','evidence'}:raise ValueError('Explicit current-consent verification mode required')
 p,c=project(root,True);allowed(expected,c)
 keys={'schema','authentication','project_root','project_id','payload','intent_reference','recorded_at','expires_at'}
 if not isinstance(proof,dict) or set(proof)!=keys or proof['schema']!=CONTRACT or proof['authentication']!=LABEL or proof['project_id']!=c['authorization_origin']['project_id'] or proof['payload']!=expected:raise ValueError('Current project/action/artifact consent record mismatch')
 origin=proof['project_root']
 portable=expected.get('scope')=='editorial-test-route' and origin=='.'
 if not portable and origin!=str(p.resolve()) and relocatable_editorial and mode=='evidence' and expected.get('scope')=='editorial-test-route':
  # Migration refers to the exact unmodified historic proof, not a new approval.
  mapping=read(p/'FRONT/PORTABLE_BINDINGS.json')
  portable=(mapping.get('schema')=='timeledger.portable-bindings.v1' and mapping.get('project_root')=='.' and mapping.get('project_id')==c['authorization_origin']['project_id'] and H(canonical(proof)) in mapping.get('editorial_proof_sha256',[]))
 if not portable and origin!=str(p.resolve()):raise ValueError('Current project/action/artifact consent record mismatch')
 if not isinstance(proof['intent_reference'],str) or not proof['intent_reference'].startswith('current-chat:') or not 14<len(proof['intent_reference'])<1001:raise ValueError('Current intent reference required')
 now=int(time.time());start=proof['recorded_at'];end=proof['expires_at']
 if type(start)is not int or type(end)is not int or start<c['authorization_origin']['created_at'] or start>now or end-start!=86400:raise ValueError('Invalid current consent record')
 if mode=='dispatch' and end<=now:raise ValueError('Expired current consent record')
 return 'current-chat:'+H(canonical(proof))

def accounting_reference(root):
 _,c=project(root,True)
 return {'schema':'ledger.new-project-accounting.v1','project_id':c['authorization_origin']['project_id'],'historical_usage':'UNKNOWN','lifetime_api_calls':None}

def registry(root,run_key,decision,brief_sha256,decision_sha256):
 p,c=project(root,True)
 if run_key!=c['run_key'] or decision.get('current_project_reference')!=accounting_reference(root) or decision.get('cumulative_api_calls')is not None or decision.get('cumulative_budget_reference')is not None or decision.get('observation_reference')is not None:raise ValueError('Research accounting must bind this fresh project without lifetime or old observation claims')
 return {'schema':'ledger.registry-row.current-project.v1','run_key':run_key,'decision':decision['decision'],'brief_sha256':brief_sha256,'decision_sha256':decision_sha256,'current_project_reference':accounting_reference(root),'historical_usage':'UNKNOWN','cumulative_api_calls':None,'provider_permission':'NOT_GRANTED','reconciliation':'KEEP_ACTUAL_PROVIDER_LEDGERS_SEPARATE','publication':'UNKNOWN'}

def main(argv=None):
 q=argparse.ArgumentParser(description=__doc__);s=q.add_subparsers(dest='command',required=True)
 x=s.add_parser('record');x.add_argument('--project',required=True);x.add_argument('--request',required=True);x.add_argument('--intent-ref',required=True);x.add_argument('--out',required=True)
 x=s.add_parser('accounting-reference');x.add_argument('--project',required=True)
 a=q.parse_args(argv)
 try:
  if a.command=='accounting-reference':result=accounting_reference(a.project)
  else:
   p,c=project(a.project,True)
   from project_workflow import safe
   request=read(safe(p,a.request));expected=request.get('payload',request)
   result=make(expected,p,a.intent_ref);out=safe(p,a.out,False)
   if out.exists():raise ValueError('Never overwrite a consent record')
   out.parent.mkdir(parents=True,exist_ok=True)
   with out.open('xb')as f:f.write(canonical(result)+b'\n')
  print(json.dumps(result,indent=2));return 0
 except (OSError,ValueError,KeyError,TypeError) as e:print(json.dumps({'status':'BLOCKED_CURRENT_CONSENT','reason':str(e),'authentication':LABEL}));return 2
if __name__=='__main__':raise SystemExit(main())
