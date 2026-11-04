"""One bundled owner packet; independent real results, no auto-PASS."""
from pathlib import Path
import argparse,copy,hashlib,json,zipfile
from current_consent import read
from scene_compiler import local,raw_json
from project_transaction import apply
H=lambda b:hashlib.sha256(b).hexdigest()
SCOPES={'script_source_review':'script-source-review','narration_content_review':'actual-narration-content-review','runtime_policy_check':'actual-master-duration-policy','risky_visual_review':'source-quantity-visual-plan','opening_sample_acceptance':'owner-opening-sample-acceptance'}
def subject(project):
 import project_workflow as W
 project=Path(project).resolve();c=read(project/'PROJECT.json');files=W.snapshot(project,c)['files'];brief=read(project/'CHANNEL_BRIEF.json');brief.pop('evidence',None)
 # Only evidence bookkeeping is separated; all editorial policy/source remains bound.
 files.pop('CHANNEL_BRIEF.json',None)
 return {'files':files,'brief_subject_sha256':H(raw_json(brief))}
def packet(project,out,opening=False):
 project=Path(project).resolve();c=read(project/'PROJECT.json');current=subject(project);host=local(project,c['host']);sections={}
 import project_workflow as W
 covered={c['host']+'/'+n:h for n,h in W.presentation_files(host).items()};covered[c['storyboard']]=H(local(project,c['storyboard']).read_bytes())
 for name,scope in SCOPES.items():
  if opening!=(name=='opening_sample_acceptance'):continue
  refs=[{'file':n,'sha256':h} for n,h in current['files'].items() if n!='CHANNEL_BRIEF.json']
  if name=='risky_visual_review':refs=[{'file':n,'sha256':h} for n,h in {**current['files'],**covered}.items()]
  sections[name]={'scope':scope,'result':'NOT_RUN','inputs':refs,'limitations_required':True,'reviewer_id_required':True,'producer_id_required':True,'rubric':rubric(name),'raw_input_hashes':{n:H(local(project,n).read_bytes()) for n in covered} if name=='risky_visual_review' else None}
 manifest={'schema':'ledger.owner-review-packet.v1','run_key':c['run_key'],'execution_domain':c.get('execution_domain','PRODUCTION'),'subject':current,'sections':sections,'result':'NOT_RUN','owner_attestation':'Actual owner answer only; no imported PASS transfer','reference_only':['R3 checkpoint-B-text-audit','claim ledger / sentence coverage','Text Lock','owner listening checkpoints','SCENE_SPECS']}
 out=Path(out).resolve()
 if out.is_relative_to(project) or out.exists():raise ValueError('Fresh external packet destination required')
 payload={'PACKET.json':raw_json(manifest),'ANSWER.template.json':raw_json({'packet_sha256':'SHA256_OF_PACKET_ZIP','reviewer_id':'','producer_id':'','sections':{n:{'result':'NOT_RUN','findings':'','limitations':''} for n in sections}})}
 refs=set(current['files'])|{'01_SCRIPT.text-lock.json','SCENE_SPECS.json','audio/LISTENING_CHECKPOINTS.json'}
 refs.update(x.relative_to(project).as_posix() for x in (project/'reviews').glob('CHECKPOINT_B_OWNER_HUMAN_R*.json'))
 refs.update(x.relative_to(project).as_posix() for x in (project/'research/revisions/R3').glob('*.json'))
 refs.update(x.relative_to(project).as_posix() for x in project.glob('*Claim*Ledger*R3*'))
 for n in sorted(refs):
  p=local(project,n)
  if p.is_file():payload['PROJECT/'+n]=p.read_bytes()
 if opening:
  media=host/'out/guarded-diagnostic.mp4'
  if not media.exists():raise ValueError('Actual opening sample required')
  payload['PROJECT/'+c['host']+'/out/guarded-diagnostic.mp4']=media.read_bytes()
  for p in (host/'out/render-receipts').glob('*.json'):payload['PROJECT/'+p.relative_to(project).as_posix()]=p.read_bytes()
 manifest['members']={n:H(b) for n,b in payload.items() if n!='PACKET.json'};payload['PACKET.json']=raw_json(manifest)
 with out.open('xb') as handle:
  with zipfile.ZipFile(handle,'w',zipfile.ZIP_DEFLATED) as z:
   for n,b in sorted(payload.items()):z.writestr(n,b)
 return {'status':'PACKET_NOT_REVIEWED','file':str(out),'sha256':H(out.read_bytes()),'sections':list(sections)}
def rubric(name):
 return {'script_source_review':'Check current script against original research/claim ledger; R3 is a read-only reference, not transferred PASS.','narration_content_review':'Actually listen to the exact unchanged master; check content/pronunciation/numbers/omissions against locked script. Prior listening checkpoints are references.','runtime_policy_check':'Inspect decoded sample facts, original duration plan and actual owner-listening evidence; disclose estimated/UNVERIFIED limits.','risky_visual_review':'Inspect every current source window, quantities, claim bindings, source-prediction story/silent/commercial rubrics; no claim of media playback.','opening_sample_acceptance':'Actually watch/listen and watch muted, exact committed sample/window coverage; benchmark and seven commercial dimensions.'}[name]
def record(project,packet_path,result_path,intent_ref,mode='owner-attested'):
 project=Path(project).resolve();c=read(project/'PROJECT.json');raw=Path(packet_path).read_bytes();answer=read(result_path)
 if mode!='owner-attested' or not intent_ref.startswith('current-chat:') or len(intent_ref)<15:raise ValueError('Real owner attestation and current intent required')
 if answer.get('packet_sha256')!=H(raw):raise ValueError('Answer/packet identity mismatch')
 with zipfile.ZipFile(packet_path) as z:
  if len(z.namelist())!=len(set(z.namelist())) or z.testzip():raise ValueError('Corrupt/duplicate packet')
  p=json.loads(z.read('PACKET.json'))
  for n,h in p['members'].items():
   if H(z.read(n))!=h:raise ValueError('Packet member hash mismatch')
 if p['subject']!=subject(project):raise ValueError('Review packet stale; no writes')
 if p['execution_domain']!=c.get('execution_domain','PRODUCTION'):raise ValueError('Review domain mismatch')
 reviewer=answer.get('reviewer_id');producer=answer.get('producer_id')
 if not reviewer or not producer or reviewer==producer:raise ValueError('Actual distinct owner reviewer/producer required')
 changes={};brief=read(project/'CHANNEL_BRIEF.json');written=[]
 for name,answer_section in answer.get('sections',{}).items():
  if name not in p['sections'] or answer_section.get('result') not in ('PASS','FAIL'):raise ValueError('Explicit scoped actual PASS/FAIL required')
  if not isinstance(answer_section.get('findings'),str) or len(answer_section['findings'].strip())<20 or not answer_section.get('limitations'):raise ValueError('Concrete real findings and limitations required')
  template=p['sections'][name];d={k:v for k,v in template.items() if k in ('scope','inputs','raw_input_hashes') and v is not None};d.update(answer_section,reviewer_id=reviewer,producer_id=producer,publication_authorized=False,mode=mode,owner_intent_ref=intent_ref,execution_domain=p['execution_domain'],packet_sha256=H(raw),review_subject=p['subject'])
  from review_domain import check_receipt
  check_receipt(project,c,d)
  if name=='risky_visual_review' and d['result']=='PASS':
   import visual_direction as VD,silent_comprehension as SC,commercial_motion as CM
   keys=list(read(local(project,c['host']+'/src/data/motion-plan.json'))['windows']);VD.review(d,keys);SC.source_review(d,keys);CM.review(d,keys,'source-prediction')
  raw_result=raw_json(d);rel='reviews/v303/'+name+'-'+H(raw_result)+'.json';changes[rel]=raw_result;brief.setdefault('evidence',{})[name]={'file':rel,'sha256':H(raw_result)};written.append(name)
 if not written:raise ValueError('At least one genuine section answer required')
 changes['CHANNEL_BRIEF.json']=raw_json(brief);return {**apply(project,changes),'recorded':written,'acceptance':'Only real scoped findings; FAIL never authorizes'}
def engineering(project):
 project=Path(project).resolve();c=read(project/'PROJECT.json');host=local(project,c['host']);errors=[];facts={}
 from owner_master_binding import validate
 from scene_compiler import compile_spec
 try:facts['master']=validate(host,decode=True)
 except (ValueError,OSError,KeyError) as e:errors.append(str(e))
 try:
  m=read(host/'src/data/scene-compile.manifest.json');r=compile_spec(host,host/'src/data/scene-spec.bound.json',host/'src/data/words.json',write=False,runtime_contract=m.get('runtime_contract')=='owner-master@1');facts['compile']=r
  if r['status']!='PASS' or r['manifest_sha256']!=H((host/'src/data/scene-compile.manifest.json').read_bytes()):errors.append('Deterministic compiler proof failed')
 except (ValueError,OSError,KeyError) as e:errors.append(str(e))
 import importlib.util
 from scene_compiler import tool_root
 spec=__import__('importlib').util.spec_from_file_location('v303_guard',tool_root()/'production_guard.py');module=__import__('importlib').util.module_from_spec(spec);spec.loader.exec_module(module)
 try:facts['guard']=module.inspect(host,'diagnostic');errors.extend(facts['guard']['errors'])
 except Exception as e:errors.append(str(e))
 d={'scope':'final-route-feasibility','result':'FAIL' if errors else 'PASS','limitations':'Deterministic structural/runtime facts only; no human semantic or audiovisual judgment.','publication_authorized':False,'inputs':[{'file':n,'sha256':h} for n,h in subject(project)['files'].items()],'errors':errors,'facts':facts}
 raw=raw_json(d);rel='reviews/v303/engineering-'+H(raw)+'.json';brief=read(project/'CHANNEL_BRIEF.json');brief.setdefault('evidence',{})['engineering_preflight']={'file':rel,'sha256':H(raw)}
 return {**apply(project,{rel:raw,'CHANNEL_BRIEF.json':raw_json(brief)}),'result':d['result'],'errors':errors}
def main(argv=None):
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='op',required=True)
 a=s.add_parser('packet');a.add_argument('project');a.add_argument('--out',required=True);a.add_argument('--opening',action='store_true')
 a=s.add_parser('record');a.add_argument('project');a.add_argument('--packet',required=True);a.add_argument('--result',required=True);a.add_argument('--mode',choices=['owner-attested'],required=True);a.add_argument('--intent-ref',required=True)
 a=s.add_parser('engineering');a.add_argument('project');a=p.parse_args(argv)
 r=packet(a.project,a.out,a.opening) if a.op=='packet' else record(a.project,a.packet,a.result,a.intent_ref,a.mode) if a.op=='record' else engineering(a.project)
 print(json.dumps(r,indent=2));return 1 if r.get('result')=='FAIL' else 0
