"""Existing owner-audio route to the frozen accepted-timing evidence contract.
No provider call, web-app change, ASR, synthesis, trimming or timing correction.
"""
from front_common import *

def validate_span_shots(spans, shots, timing_shots):
 """Enforce the sentence-span/shot contract once actual timing is available."""
 from decimal import Decimal, InvalidOperation
 require(isinstance(spans,list) and spans and isinstance(shots,list) and isinstance(timing_shots,list)
         and len(spans)==len(shots)==len(timing_shots),'Span/shot count mismatch')
 seen=set()
 for span,shot,timed in zip(spans,shots,timing_shots):
  require(all(isinstance(x,dict) for x in (span,shot,timed)),'Invalid span/shot record')
  sid=span.get('shot_id'); text=span.get('narration')
  require(isinstance(sid,str) and sid and sid not in seen,'Missing or duplicate span ID')
  seen.add(sid)
  require(isinstance(text,str) and text and sid==shot.get('shot_id')==timed.get('shot_id')
          and text==shot.get('text')==timed.get('narration'),'Spans and shots differ in identity, order, or narration: '+sid)
  a,b=timed.get('start_seconds'),timed.get('end_seconds')
  require(type(a) in (int,float) and type(b) in (int,float),'Invalid span timing: '+sid)
  try:
   start,end=Decimal(str(a)),Decimal(str(b))
   require(start.is_finite() and end.is_finite() and end>start,'Invalid span timing: '+sid)
   require(end-start<=Decimal('30'),'Span exceeds 30 seconds: '+sid)
  except InvalidOperation: raise ValueError('Invalid span timing: '+sid) from None

def intake(root,package):
 from audioflow import owner_audio as O
 # Frozen handoff v1 preserves the original owner timing, never reconstructs it.
 for n in ('narration_master.wav','timing.json','words.json'):
  safe(root,package+'/'+n)
 c=project(root)
 from front_text import short_spans
 script=safe(root,c['front_draft']['directory']+'/script.md')
 spans=load(safe(root,'AUDIO_HANDOFF/spans.json')).get('spans')
 require(spans==short_spans(root,script)['spans'],'Spans differ from reviewed sentence-level script')
 shots=load(safe(root,'AUDIO_HANDOFF/NARRATION_SHOTS.json')).get('shots')
 timing=load(safe(root,package+'/timing.json'))
 validate_span_shots(spans,shots,timing.get('shots'))
 source=safe(root,package+'/words.json');raw=source.read_bytes();dest=safe(root,c['host']+'/src/data/words.json',False)
 if dest.exists():require(dest.read_bytes()==raw,'Existing host words conflict; do not replace accepted timing evidence')
 result=O.intake(root,package=package)
 if result['status']=='PASS':
  require(sha(source.read_bytes())==sha(raw),'Owner words changed during intake');atomic(dest,raw);require(sha(dest.read_bytes())==sha(raw),'Owner words copy verification failed')
 return result

def confirm(root,message=None,results=None,all_pass=False,timing_report=None):
 from audioflow import owner_audio as O
 import workflow_state as W
 root=Path(root)
 if timing_report or (not results and not all_pass and (root/'audio/owner/timing_report.json').is_file()):
  return O.confirm(root,message=message,timing_report=timing_report)
 # Preserve the existing real manual listening route, but also produce the exact
 # source report hashed by frozen schema v1. Never mark an unprovided answer PASS.
 require(isinstance(message,str) and message.strip(),'Actual verbatim owner listening answer required')
 cps=load(safe(root,'audio/LISTENING_CHECKPOINTS.json'))['checkpoints'];ids=[q['id'] for q in cps]
 require(len(ids)==len(set(ids)),'Duplicate listening checkpoint identity')
 answers={i:{'result':'PASS'} for i in ids} if all_pass else load(results) if results else None
 require(isinstance(answers,dict) and set(answers)==set(ids),'Every actual listening checkpoint must have an owner answer')
 normalized={k:({'result':v} if isinstance(v,str) else v) for k,v in answers.items()}
 require(all(isinstance(v,dict) and v.get('result') in ('PASS','FAIL') for v in normalized.values()),'Each actual answer is PASS or FAIL')
 raw_timing=safe(root,'audio/owner/timing.json');master=safe(root,'audio/owner/narration_master.wav')
 report={'schema':'timeledger.owner-listening-source.v1','timing_json_sha256':sha(raw_timing.read_bytes()),'master_audio_sha256':sha(master.read_bytes()),'verbatim_owner_message':message,'origin':'actual manual checkpoint answer, converted to existing timing report contract; not automatic or authenticated review','checkpoints':[{**q,'owner_result':normalized[q['id']]['result'],'review_status':'ok' if normalized[q['id']]['result']=='PASS' else 'off','offset_seconds':normalized[q['id']].get('offset_seconds',0)} for q in cps]}
 raw=encode(report);folder='FRONT/listening-'+sha(raw);publish_dir(root/folder,{'timing_report.json':raw})
 return O.confirm(root,message=message,timing_report=root/folder/'timing_report.json')


def asr_plan(root, package, config):
 from audioflow import groq_acquisition as GA, owner_audio as O
 root=Path(root);c=project(root)
 O._state_ok(root,{'WAITING_OWNER_AUDIO'})
 cfg=load(safe(root,config));master=safe(root,package+'/narration_master.wav')
 safe(root,'AUDIO_HANDOFF/NARRATION_EXPORT.json')
 import workflow_state as W
 fps=O._fps(root,c.get('host','04_REMOTION_EPISODE')); tolerance=W.policy()['alignment'].get('frame_tolerance',1)
 return GA.plan(master,cfg,c.get('language','en'),fps=fps,frame_tolerance=tolerance)

def asr_run(root,package,config,confirm):
 from audioflow import groq_acquisition as GA
 from audioflow.core import atomic_bytes
 root=Path(root);c=project(root);expected=asr_plan(root,package,config)
 require(confirm==expected['consent_sha256'],'Exact current ASR plan consent hash required')
 target=safe(root,package+'/words.json',False)
 require(not target.exists(),'Existing owner words must not be overwritten')
 master=safe(root,package+'/narration_master.wav');cfg=load(safe(root,config))
 work=safe(root,'FRONT/asr-work',False)
 result=GA.acquire(master,cfg,c.get('language','en'),work,confirm,fps=expected['fps'],frame_tolerance=expected['frame_tolerance'])
 require(result['audio_sha256']==sha(master.read_bytes()),'Master changed during acquisition')
 atomic_bytes(target,encode(result),replace=False)
 return {'status':'WORDS_ACQUIRED_UNVERIFIED','words_file':str(target.relative_to(root)),
         'master_sha256':result['audio_sha256'],'word_count':len(result['words']),
         'requests_maximum':expected['external_requests'][0]['maximum_requests'],'alignment_status':'UNVERIFIED'}
