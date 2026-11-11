"""Plan-bound Groq word acquisition. No synthesis, retries or timing acceptance."""
from __future__ import annotations
import tempfile
from pathlib import Path
from . import asr_audio, providers, tolerant_v3 as tolerant, v3_words
from .core import Blocked, atomic_bytes, atomic_json, file_sha, fingerprint, local, read_json, read_private_env, sha
from .workflow import assert_unlocked, asr_journals, check_asr_replay, guarded_transport


def _config(cfg, language):
    import re
    if not isinstance(cfg,dict) or set(cfg)!={'provider','model','api_key_env','free_only'} or cfg.get('provider')!='groq_whisper' or cfg.get('model')!='whisper-large-v3':
        raise Blocked('Select groq_whisper with model whisper-large-v3')
    if not isinstance(cfg.get('api_key_env'),str) or not re.fullmatch(r'[A-Z][A-Z0-9_]*',cfg['api_key_env']):
        raise Blocked('Explicit ASR secret environment name required')
    if cfg.get('free_only') is not True:raise Blocked('Groq free-only account selection must be explicit')
    if not isinstance(language,str) or not re.fullmatch(r'auto|[a-z]{2,3}',language):raise Blocked('Explicit language or auto is required')


def _clock(fps,frame_tolerance):
    import math
    if type(fps) not in (int,float) or not math.isfinite(fps) or not 0<fps<=120 or type(frame_tolerance) is not int or frame_tolerance<0:
        raise Blocked('Valid existing alignment frame policy is required')


def _description(rec):
    return {k:v for k,v in rec.items() if k!='chunks'} | {'chunks':[{k:v for k,v in c.items() if k!='path'} for c in rec['chunks']]}


def _plan(rec,cfg,language,fps,frame_tolerance):
    desc=_description(rec)
    plan={'schema':'audioflow.groq-asr-plan.v1','alignment':cfg,'language':language,'derivative':desc,
          'external_requests':[{'operation':'word_ASR','provider':'groq_whisper','destination':'api.groq.com',
                                'model':'whisper-large-v3','maximum_requests':len(rec['chunks']),
                                'secret_env_name':cfg['api_key_env'],'data':'lossless 16 kHz mono ASR derivative only'}],
          'free_only':True,'fps':fps,'frame_tolerance':frame_tolerance,'automatic_retry':False,'production_ready':False}
    plan['consent_sha256']=fingerprint(plan)
    return plan


def plan(master,cfg,language,*,fps=30,frame_tolerance=1,prepare=asr_audio.prepare):
    _config(cfg,language); _clock(fps,frame_tolerance)
    with tempfile.TemporaryDirectory(prefix='asr-plan-') as temp:
        return _plan(prepare(master,Path(temp)/'audio'),cfg,language,fps,frame_tolerance)


def acquire(master,cfg,language,work,confirm,*,fps=30,frame_tolerance=1,send=None,prepare=asr_audio.prepare):
    """Confirm exact plan and journal each chunk before sending; no hidden retries."""
    _config(cfg,language); work=Path(work).resolve()
    secret=read_private_env(None,{cfg['api_key_env']})[cfg['api_key_env']]
    lock=assert_unlocked({'workspace':work})
    try:
        return _acquire_locked(master,cfg,language,work,confirm,secret,fps=fps,frame_tolerance=frame_tolerance,send=send,prepare=prepare)
    finally:
        lock.unlink(missing_ok=True)


def _acquire_locked(master,cfg,language,work,confirm,secret,*,fps=30,frame_tolerance=1,send=None,prepare=asr_audio.prepare):
    _config(cfg,language); _clock(fps,frame_tolerance); master=Path(master); work=Path(work).resolve()
    with tempfile.TemporaryDirectory(prefix='asr-run-') as temp:
        rec=prepare(master,Path(temp)/'audio'); approved=_plan(rec,cfg,language,fps,frame_tolerance)
        if confirm!=approved['consent_sha256']:raise Blocked('Explicit current ASR plan consent hash required; no request sent')
        acquired=fingerprint({'operation':'word_ASR','audio_sha256':rec['master_sha256']})
        semantics=[]
        for chunk in rec['chunks']:
            semantics.append(fingerprint({'provider':'groq_whisper','model':cfg['model'],'language':language,
               'master_sha256':rec['master_sha256'],'derivative_sha256':rec['derivative_sha256'],
               'chunk':{k:v for k,v in chunk.items() if k!='path'}}))
        order=list(range(len(semantics)))
        retry=[]
        for _,row in asr_journals(work):
            ident=row.get('logical_identity')
            if ident is None:
                if row['status']!='CACHED':raise Blocked('RECONCILIATION_REQUIRED: legacy ASR attempt has no logical identity')
            elif ident['acquisition']==acquired:
                if row['status']=='RECONCILIATION_REQUIRED':raise Blocked('RECONCILIATION_REQUIRED: unresolved ASR acquisition for this frozen master')
                if row['status']=='RETRY_AUTHORIZED':
                    if ident['semantics'] not in semantics:raise Blocked('RECONCILIATION_REQUIRED: restore original ASR semantics to consume authorized retry')
                    retry.append(semantics.index(ident['semantics']))
        if len(retry)>1:raise Blocked('Multiple authorized ASR retries require explicit reconciliation')
        if retry:order.remove(retry[0]);order.insert(0,retry[0])
        results={}
        for i in order:
            if file_sha(master)!=rec['master_sha256']:raise Blocked('Master changed before ASR dispatch')
            c=rec['chunks'][i]; identity={'acquisition':acquired,'semantics':semantics[i]}
            binding=fingerprint({'identity':identity,'api_key_env':cfg['api_key_env']})
            check_asr_replay(work,identity,binding)
            cache=local(work,'asr-chunks/'+semantics[i]+'.json')
            if cache.exists():
                saved=read_json(cache)
                if saved.get('identity')!=identity or saved.get('words_sha256')!=fingerprint(saved.get('words')):raise Blocked('ASR chunk cache binding mismatch')
                words=saved['words']
            else:
                def capture_response(raw,attempt):
                    if not isinstance(raw,bytes):raise Blocked('ASR raw response must be bytes')
                    if secret.encode() in raw:raise Blocked('Sensitive ASR response withheld; no retry')
                    stem='asr-responses/'+semantics[i]+'/attempt-%06d'%attempt['number']
                    body=local(work,stem+'.body');meta=local(work,stem+'.json')
                    atomic_bytes(body,raw,replace=False)
                    atomic_json(meta,{'schema':'audioflow.asr-response.v1','identity':identity,
                        'attempt_number':attempt['number'],'http_status':attempt['http_status'],
                        'response_sha256':sha(raw),'response_bytes':len(raw)},replace=False)
                transport,commit=guarded_transport(work,binding,'word_ASR',send or providers.request,logical_identity=identity,capture_response=capture_response)
                words=providers.groq_words(c['path'],cfg,language,secret,transport,master_sha256=rec['master_sha256'],derivative_sha256=c['sha256'])
                decisions=[];errors=[]
                eligible,_,_=v3_words.exclude_impossible(words,rec['samples']/rec['sample_rate'],fps,frame_tolerance,c['offset_seconds'],(c['end_sample']-c['start_sample'])/rec['sample_rate'])
                tolerant.validate_words(eligible,(c['end_sample']-c['start_sample'])/rec['sample_rate'],fps,frame_tolerance,decisions,errors)
                if errors:raise Blocked('Invalid ASR word timestamps; no retry or estimated fallback')
                atomic_json(cache,{'identity':identity,'words':words,'words_sha256':fingerprint(words)},replace=False)
                commit()
            results[i]=words
        merged=[]
        for i,c in enumerate(rec['chunks']):
            for w in results[i]:merged.append({'word':w['word'],'start':w['start']+c['offset_seconds'],'end':w['end']+c['offset_seconds']})
        decisions=[];errors=[]
        eligible,_,_=v3_words.exclude_impossible(merged,rec['samples']/rec['sample_rate'],fps,frame_tolerance)
        tolerant.validate_words(eligible,rec['samples']/rec['sample_rate'],fps,frame_tolerance,decisions,errors)
        if errors:raise Blocked('Merged ASR words fail tolerant clock validation')
        if file_sha(master)!=rec['master_sha256']:raise Blocked('Master changed during ASR acquisition')
        return {'schema':'audioflow.groq-words.v1','audio_sha256':rec['master_sha256'],
                'asr_derivative':_description(rec),'plan_sha256':approved['consent_sha256'],
                'provider':'groq_whisper','model':'whisper-large-v3','words':merged,
                'alignment_status':'UNVERIFIED','production_ready':False}
