"""Adaptive editorial duration, not fixed length or authority. Local, read-only checks.
Reference 540-600s; exact parser counts, a pre-audio budget and current B audit bind
one plan. Evidence quality/prose cannot be authenticated by these structural checks.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,sys
SCHEMA='ledger.adaptive-duration.v1'
POLICY='adaptive-understanding.v1'
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError('Adaptive duration: '+msg)
def number(v,zero=False):return type(v) in (int,float) and math.isfinite(v) and (v>=0 if zero else v>0)
def text(v):return isinstance(v,str) and bool(v.strip())
def load(p):
 p=Path(p);need(not p.is_symlink() and p.is_file() and p.stat().st_size<=2_000_000,'missing, linked or oversized evidence: '+p.name)
 need(not any(a.is_symlink() for a in p.parents),'linked evidence parent refused')
 return json.loads(p.read_text(encoding='utf-8'))
def policy():
 base=Path(__file__).resolve().parent;p=base/'LIMITS.json'
 if not p.is_file():p=base.parents[2]/'SYSTEM/config/shared/LIMITS.json'
 d=load(p)['adaptive_duration'];need(d.get('policy')==POLICY,'invalid central duration policy')
 for key in ('reference_seconds','speaking_rate_advisory_wpm'):
  pair=d.get(key);need(isinstance(pair,list) and len(pair)==2 and all(number(v) for v in pair) and pair[0]<=pair[1],'invalid central '+key)
 return d
def reference():return policy()['reference_seconds']
def parser():
 base=Path(__file__).resolve().parent;p=base/'production/parse.py'
 if not p.is_file():p=base/'parse.py'
 spec=importlib.util.spec_from_file_location('adaptive_duration_existing_parser',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def plan_path(script):return Path(script).with_suffix('.duration-plan.json')
def validate(script):
 script=Path(script);need(not script.is_symlink(),'linked script refused');script=script.resolve()
 from script_locks import content_sha
 d=load(plan_path(script));need(d.get('schema')==SCHEMA and d.get('policy')==POLICY,'unknown policy/schema')
 need(d.get('script_content_sha256')==content_sha(script),'plan is stale for this script')
 P=parser();s=P.read_script(script);need(not s.errors and bool(s.beats),'use the existing valid production script parser')
 need(d.get('spoken_sha256')==P.spoken_fingerprint(s),'spoken identity changed')
 for k in ('audience_promise','causal_answer','evidence_boundary','runtime_reason','scope_split_decision','limitations'):
  need(text(d.get(k)),'explain '+k)
 pace=d.get('pacing',{});lo=pace.get('wpm_min');hi=pace.get('wpm_max')
 need(number(lo) and number(hi) and lo<=hi,'finite positive ordered speaking-rate assumptions required')
 need(text(pace.get('basis')),'speaking-rate assumption needs a basis, not a guarantee')
 need(pace.get('time_stretch') is False and pace.get('padding') is False,'no speed manipulation or padding to hit a clock')
 if lo<policy()['speaking_rate_advisory_wpm'][0] or hi>policy()['speaking_rate_advisory_wpm'][1]:need(text(pace.get('deviation_reason')),'unusual speaking-rate assumptions require a specific comprehension rationale')
 rows=d.get('sections');need(isinstance(rows,list) and len(rows)==len(s.beats),'budget every actual beat once')
 actual={b['id']:sum(P.count_words(c['text']) for c in b['chunks']) for b in s.beats};ids=[];holds=0
 for r in rows:
  need(isinstance(r,dict),'invalid section');i=r.get('beat_id');need(type(i)is int and i in actual and i not in ids,'unknown or repeated beat')
  ids.append(i);need(type(r.get('spoken_words'))is int and r['spoken_words']==actual[i],'section words must match the actual script')
  for k in ('question','new_understanding','loss_if_removed'):need(text(r.get(k)),'every section needs '+k)
  pause=r.get('nonoverlap_hold_seconds');need(number(pause,True),'non-overlapping audio hold must be finite and nonnegative')
  if pause:need(text(r.get('hold_purpose')),'holds need a comprehension/visual purpose, not filler')
  holds+=pause
 need(ids==list(actual),'preserve narrative beat order')
 tail=d.get('ending_seconds');need(number(tail,True),'budget closing credits/end card explicitly; spoken ending already belongs in its beat')
 if tail:need(text(d.get('ending_purpose')),'non-narrated ending needs purpose and actual timeline implementation')
 for k in ('compression_loss','redundancy_removed','visual_vs_spoken'):
  need(text(d.get('editorial_checks',{}).get(k)),'record editorial check: '+k)
 words=sum(actual.values());need(words>0,'empty story')
 narration=[words/hi*60+holds,words/lo*60+holds];total=[v+tail for v in narration];mid=sum(total)/2
 ref=reference();position='shorter' if mid<ref[0] else 'longer' if mid>ref[1] else 'reference'
 need(d.get('position')==position,'position must match computed budget: '+position)
 return {'status':'ADAPTIVE_PLAN_STRUCTURALLY_READY','policy':POLICY,'plan_sha256':H(plan_path(script)),'script':str(script),'spoken_words':words,'narration_window_seconds':narration,'final_window_seconds':total,'ending_seconds':tail,'reference_seconds':reference(),'position':position,'runtime_reason':d['runtime_reason'],'semantic_quality':'REQUIRES_ACTUAL_EDITORIAL_REVIEW','production_authorized':False,'external_calls':0}
def bound(script):
 v=validate(script)
 from script_locks import text_lock
 state=text_lock(script,parser().spoken_fingerprint(parser().read_script(script)))
 need(state.get('duration_plan_sha256')==v['plan_sha256'],'new current B audit/Text Lock must bind this duration plan')
 return v
def project_status(root):
 root=Path(root).resolve()
 try:
  from workflow_checks import contained
  names=[]
  if (root/'PROJECT.json').is_file():
   d=load(root/'PROJECT.json');ref=d.get('authoritative',{}).get('script');names=[ref['file']] if isinstance(ref,dict) and isinstance(ref.get('file'),str) else []
  elif (root/'OFFLINE_AUTHORING.json').is_file():
   d=load(root/'OFFLINE_AUTHORING.json');name=d.get('local_artifacts',{}).get('script');names=[name] if isinstance(name,str) else []
  if not names and (root/'01_SCRIPT.md').is_file():names=['01_SCRIPT.md']
  if not names:return {'status':'WAITING_SCRIPT_FOR_DURATION_PLAN','production_authorized':False,'reference_seconds':reference()}
  p=contained(root,names[0]);v=validate(p);v['script']=names[0];return v
 except (ValueError,OSError,KeyError,TypeError)as e:return {'status':'WAITING_OR_INVALID_DURATION_PLAN','reason':str(e),'production_authorized':False,'reference_seconds':reference()}
def enabled(host):
 host=Path(host)
 if plan_path(host/'01_SCRIPT.md').exists():return True
 p=host/'runtime-selection.json'
 return p.is_file() and load(p).get('duration_policy')==POLICY
def freeze_plan(script,workspace,expected):
 v=bound(script);need(v['plan_sha256']==expected,'plan changed after audio consent')
 raw=plan_path(Path(script).resolve()).read_bytes();target=Path(workspace).resolve()/'pre-audio-duration-plan.json';target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():need(not target.is_symlink() and target.read_bytes()==raw,'preserve the original pre-audio plan; no silent widening')
 else:
  with target.open('xb')as f:f.write(raw)
 return {'file':target.name,'sha256':expected,'production_authorized':False}
def measured(script,seconds,audio_sha,review=None):
 v=bound(script);need(number(seconds),'actual decoded narration clock must be positive and finite');need(isinstance(audio_sha,str) and len(audio_sha)==64 and all(c in '0123456789abcdef' for c in audio_sha),'actual master SHA required')
 low,high=v['narration_window_seconds'];inside=low<=seconds<=high
 if not inside:
  path=Path(script).with_suffix('.duration-review.json') if review is None else Path(review)
  need(path.exists(),'missing actual-clock reassessment: master is outside the pre-audio budget; preserve master and plan, stop dependent work, independently assess '+path.name+'; NO automatic new synthesis')
  d=load(path)
  need(d.get('schema')=='ledger.adaptive-duration-review.v1' and d.get('result')=='ACCEPT','out-of-budget clock requires actual editorial reassessment; no automatic resynthesis')
  need(d.get('plan_sha256')==v['plan_sha256'] and d.get('audio_sha256')==audio_sha and d.get('actual_narration_seconds')==seconds,'duration reassessment is stale')
  need(text(d.get('reviewer_id')) and text(d.get('producer_id')) and d['reviewer_id']!=d['producer_id'],'independent reassessment required')
  for k in ('reason','comprehension','no_padding_or_rushing','limitations'):need(text(d.get(k)),'reassessment needs '+k)
  need(d.get('production_authorized') is False,'duration decision is not execution/publication consent')
 return {**v,'status':'MEASURED_DURATION_EDITORIALLY_ACCEPTABLE_NOT_PRODUCTION_APPROVAL','actual_narration_seconds':seconds,'planned_ending_seconds':v['ending_seconds'],'expected_final_seconds':seconds+v['ending_seconds'],'within_pre_audio_budget':inside,'new_synthesis_authorized':False,'publication_authorized':False}
def measured_host(host,seconds):
 host=Path(host).resolve();script=host/'01_SCRIPT.md';timing=load(host/'src/data/timing.json');a=timing['audio']
 from workflow_checks import contained
 p=contained(host,'public/'+a['file']);need(p.is_file() and not p.is_symlink(),'actual master absent')
 need(number(a.get('duration_seconds')) and abs(a['duration_seconds']-seconds)<0.001,'timing clock differs from decoded master')
 sha=H(p)
 if (host/'src/data/owner-master-binding.json').exists():
  from owner_master_binding import validate as master_binding
  binding=master_binding(host,timing);need(binding['sha256']==sha,'canonical master identity differs')
  from channel_contract import safe
  c=load(host.parent/'PROJECT.json');script=safe(host.parent,c['authoritative']['script']['file'])
  need(H(script)==c['authoritative']['script']['sha256'],'authoritative script changed')
  # bound() verifies the original pre-audio Text Lock duration-plan hash, never a widened plan.
  bound(script)
 else:
  need(a.get('sha256')==sha,'timing master identity differs')
  need(a.get('duration_plan_sha256')==validate(script)['plan_sha256'],'actual timing must retain the plan hash from pre-acquisition audio-lock, never a post-hoc widened budget')
 return measured(script,seconds,sha)
def final_clock(host,video_seconds):
 host=Path(host);timing=load(host/'src/data/timing.json');v=measured_host(host,timing['audio']['duration_seconds'])
 need(number(video_seconds) and abs(video_seconds-v['expected_final_seconds'])<=max(0.1,1/float(timing['fps'])),'encoded final duration must match actual narration plus deliberately budgeted ending; no silent truncation/padding')
 return {**v,'actual_final_seconds':video_seconds}
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
 x=s.add_parser('plan');x.add_argument('script')
 x=s.add_parser('template');x.add_argument('script')
 x=s.add_parser('status');x.add_argument('project')
 x=s.add_parser('assess-wav');x.add_argument('script');x.add_argument('--audio',required=True)
 a=p.parse_args(argv)
 try:
  if a.cmd=='template':
   from script_locks import content_sha
   P=parser();s=P.read_script(a.script);need(not s.errors and bool(s.beats),'valid actual script required')
   rows=[{'beat_id':b['id'],'spoken_words':sum(P.count_words(c['text']) for c in b['chunks']),'question':'','new_understanding':'','loss_if_removed':'','nonoverlap_hold_seconds':0,'hold_purpose':''}for b in s.beats]
   words=sum(r['spoken_words'] for r in rows);mid=(words/148*60+words/128*60)/2;ref=reference()
   template={'schema':SCHEMA,'policy':POLICY,'script_content_sha256':content_sha(a.script),'spoken_sha256':P.spoken_fingerprint(s),'audience_promise':'','causal_answer':'','evidence_boundary':'','runtime_reason':'','scope_split_decision':'','limitations':'','position':'shorter' if mid<ref[0] else 'longer' if mid>ref[1] else 'reference','pacing':{'wpm_min':128,'wpm_max':148,'basis':'','time_stretch':False,'padding':False},'sections':rows,'ending_seconds':0,'ending_purpose':'','editorial_checks':{'compression_loss':'','redundancy_removed':'','visual_vs_spoken':''}}
   print(json.dumps({'status':'DRAFT_TEMPLATE_NOT_EVIDENCE','suggested_file':str(plan_path(a.script)),'template':template,'production_authorized':False},ensure_ascii=False,indent=2));return 2
  if a.cmd=='plan':v=validate(a.script)
  elif a.cmd=='status':v=project_status(a.project)
  else:
   import wave
   audio=Path(a.audio);need(not audio.is_symlink(),'linked audio refused')
   with wave.open(str(audio),'rb')as w:seconds=w.getnframes()/w.getframerate()
   v=measured(a.script,seconds,H(audio))
  print(json.dumps(v,ensure_ascii=False,indent=2));return 0 if v['status']not in ('WAITING_SCRIPT_FOR_DURATION_PLAN','WAITING_OR_INVALID_DURATION_PLAN')else 2
 except (ValueError,OSError,KeyError,TypeError)as e:print(json.dumps({'status':'BLOCKED_ADAPTIVE_DURATION','reason':str(e),'production_authorized':False},ensure_ascii=False));return 2
if __name__=='__main__':sys.exit(main())
