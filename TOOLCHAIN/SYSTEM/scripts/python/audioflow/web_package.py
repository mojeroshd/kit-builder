"""Owner web-package adapter. Independent lexical checks; no trust in matched flags.
JSON-only inspection is structural/content evidence, NOT verification of a missing WAV.
"""
from pathlib import Path
import hashlib,json,math,re
from .core import Blocked
VERSION='owner-web-package@1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checkpoints(report):
    source=report.get('checkpoints')
    if not isinstance(source,list) or not source:raise Blocked('timing_report.json requires checkpoints')
    out=[];seen=set()
    for c in source:
        if not isinstance(c,dict):raise Blocked('invalid checkpoint')
        cid=c.get('id');sid=c.get('shot_id')
        if not isinstance(cid,str) or not cid or cid in seen or not isinstance(sid,str):raise Blocked('checkpoint ids/shot ids must be unique/nonempty')
        seen.add(cid)
        raw=c.get('owner_result')
        if raw is None:raw=c.get('review_status')  # Actual v1 web-app field mapping.
        offset=c.get('offset_seconds',0)
        if not isinstance(offset,(int,float)) or isinstance(offset,bool) or not math.isfinite(offset):raise Blocked('checkpoint offset must be finite')
        value=raw.strip().casefold() if isinstance(raw,str) else ''
        if value in ('ok','pass'):
            result='PASS' if offset==0 else 'FAIL'
        elif value.startswith('off') or value in ('fail','failed'):result='FAIL'
        elif value in ('','pending','unmarked','not_reviewed'):result='UNMARKED'
        else:raise Blocked('unknown owner checkpoint result: '+str(raw))
        out.append({**c,'id':cid,'shot_id':sid,'time':c.get('play_start_time',c.get('time',c.get('target_time',0))),
                    'owner_result':result,'original_owner_result':raw,'offset_seconds':offset})
    return out

def validate_report(report,timing_sha,audio_sha,shot_ids):
    if not isinstance(report,dict):raise Blocked('timing_report.json must be an object')
    if report.get('timing_json_sha256')!=timing_sha:raise Blocked('timing_report.json timing_json_sha256 mismatch')
    if report.get('master_audio_sha256')!=audio_sha:raise Blocked('timing_report.json master_audio_sha256 mismatch')
    cps=checkpoints(report)
    if any(c['shot_id'] not in shot_ids for c in cps):raise Blocked('checkpoint names an unknown shot')
    results={c['id']:{'result':c['owner_result'],'offset_seconds':c['offset_seconds'],'shot_id':c['shot_id']} for c in cps}
    blocked=sorted({c['shot_id'] for c in cps if c['owner_result']!='PASS'})
    return {'status':'CONFIRMED' if not blocked else 'SHOTS_BLOCKED','checkpoints':cps,'results':results,'blocked_shots':blocked,
            'unmarked_ids':[c['id'] for c in cps if c['owner_result']=='UNMARKED']}

def inspect_package(folder,shots=None,aliases=None):
    from .owner_audio import validate_timing
    from . import tolerant
    p=Path(folder);t=json.loads((p/'timing.json').read_text());w=json.loads((p/'words.json').read_text())['words'];r=json.loads((p/'timing_report.json').read_text())
    shots=shots or [{'shot_id':s['shot_id'],'narration':s['narration']} for s in t['shots']]
    checks=[];validate_timing(t,t['audio_sha256'],t['duration_seconds'],t['fps'],[s['shot_id'] for s in shots],False,checks)
    if any(not c[1] for c in checks):raise Blocked('web timing invalid: '+str([c for c in checks if not c[1]]))
    owner=validate_report(r,sha(p/'timing.json'),t['audio_sha256'],[s['shot_id'] for s in shots])
    lexical=tolerant.align(shots,w,t['duration_seconds'],t['fps'],aliases,owner_shots=t['shots'])
    if lexical['status']=='FAIL':raise Blocked('independent web-package content verification failed: '+str(lexical['errors']))
    return {'status':'PASS','adapter':VERSION,'shots':len(shots),'first_frame':t['shots'][0]['start_frame'],'total_frames':t['total_frames'],
            'coverage_percent':lexical['coverage_percent'],'total_script_words':lexical['total_script_words'],'matched_script_words':lexical['matched_script_words'],
            'extra_heard_words':lexical['extra_heard_words'],'receipt_import':owner,'lexical':lexical,
            'wav_verification':'NOT_RUN_NOT_SUPPLIED' if not (p/'narration_master.wav').exists() else 'INTAKE_REQUIRED',
            'provenance':'Owner-supplied synthetic test fixture; no audio hash is fabricated or actual WAV verification claimed.'}
