"""Hash-bound offline recovery of a preserved, already-received ASR response.

Release inventory must come from the authenticated private-release reader. No
provider transport is imported or called by this module.
"""
from __future__ import annotations
import datetime, json, re, zipfile
from pathlib import Path
from .core import Blocked, sha, file_sha


def _time(value):
    try:
        d=datetime.datetime.fromisoformat(value.replace('Z','+00:00'))
        if d.tzinfo is None:raise ValueError()
        return d.astimezone(datetime.timezone.utc)
    except (AttributeError,TypeError,ValueError):
        raise Blocked('Unambiguous UTC checkpoint upload and attempt times required') from None


def verify_response(raw,side,attempt,identity,member,assets,attempt_end):
    if not isinstance(raw,bytes) or not raw:raise Blocked('Preserved response bytes required')
    if attempt.get('http_status')!=200:raise Blocked('Successful original ASR response required')
    if side is not None and (not isinstance(side,dict) or side.get('schema')!='audioflow.asr-response.v1' or side.get('identity')!=identity or side.get('attempt_number')!=attempt.get('number') or side.get('http_status')!=200 or side.get('response_bytes')!=len(raw) or side.get('response_sha256')!=sha(raw)):
        raise Blocked('Response sidecar, attempt or identity mismatch')
    if not re.fullmatch(r'PROJECT/FRONT/auto-work/asr-responses/[0-9a-f]{64}/attempt-[0-9]{6}\.body',member):
        raise Blocked('Invalid checkpoint response member')
    recorded=attempt.get('response_sha256')
    if recorded is not None and recorded!=sha(raw):raise Blocked('Journal response hash mismatch')
    start=_time(attempt_end);matches=[];seen=set()
    for a in assets:
        name=a.get('name');timestamp=_time(a.get('created_at'))
        if timestamp<=start:continue
        if not isinstance(name,str) or name in seen:raise Blocked('Duplicate checkpoint asset name')
        seen.add(name);digest=a.get('digest');p=Path(a['path'])
        if not isinstance(digest,str) or not re.fullmatch(r'sha256:[0-9a-f]{64}',digest) or file_sha(p)!=digest[7:]:raise Blocked('Private release asset digest mismatch')
        try:
            with zipfile.ZipFile(p) as z:
                names=z.namelist()
                if len(names)!=len(set(names)) or z.testzip() is not None:raise Blocked('Invalid checkpoint ZIP')
                if member not in names:continue
                body=z.read(member)
                if body!=raw:raise Blocked('Later checkpoint contains different response bytes')
                meta=member[:-5]+'.json'
                if side is not None and meta in names and json.loads(z.read(meta))==side:
                    matches.append((timestamp,name,digest[7:]))
        except (zipfile.BadZipFile,ValueError,UnicodeError,KeyError,OSError) as e:
            if isinstance(e,Blocked):raise
            raise Blocked('Cannot verify checkpoint response') from e
    if recorded is not None:return {'source':'journal','response_sha256':sha(raw)}
    if side is None or not matches:raise Blocked('No digest-verified post-attempt checkpoint contains the response and sidecar')
    _,name,digest=min(matches)
    return {'source':'checkpoint','response_sha256':sha(raw),'checkpoint':{'name':name,'sha256':digest,'uploaded_at':next(a['created_at'] for a in assets if a['name']==name)}}


def adopt(*,master,cfg,language,work,expected_master_sha256,expected_plan_sha256,journal,expected_journal_sha256,assets,attempt_end,fps=30,frame_tolerance=1,prepare=None,output=None):
    """Adopt one unresolved response into the normal ASR cache, without transport.

    assets is a complete authenticated release inventory of downloaded checkpoint
    assets. Production callers must obtain it from the private release, not an
    operator-supplied list. The caller verifies the original audio-plan witness.
    """
    import tempfile
    from . import asr_audio, groq_acquisition as G, tolerant_v3, v3_words
    from .core import atomic_bytes, atomic_json, fingerprint, local, read_json
    from .workflow import asr_journals, assert_unlocked
    work=Path(work).resolve();master=Path(master);journal=Path(journal)
    G._config(cfg,language);G._clock(fps,frame_tolerance)
    lock=assert_unlocked({'workspace':work})
    try:
        if journal.parent.resolve()!=local(work,'request-attempts') or journal.is_symlink() or file_sha(journal)!=expected_journal_sha256:raise Blocked('Exact current attempt journal required')
        row=read_json(journal)
        if row.get('schema')!='audioflow.attempt.v1' or row.get('operation')!='word_ASR' or row.get('status')!='RECONCILIATION_REQUIRED':raise Blocked('Only an unresolved ASR attempt can be adopted')
        attempts=row.get('attempts')
        if not isinstance(attempts,list) or not attempts:raise Blocked('Missing original attempt')
        attempt=attempts[-1]
        if not isinstance(attempt,dict) or attempt.get('number')!=len(attempts) or attempt.get('status')!='RECONCILIATION_REQUIRED':raise Blocked('Invalid unresolved attempt')
        if file_sha(master)!=expected_master_sha256:raise Blocked('Master audio hash mismatch')
        with tempfile.TemporaryDirectory(prefix='asr-offline-') as tmp:
            rec=(prepare or asr_audio.prepare)(master,Path(tmp)/'audio')
            if rec.get('master_sha256')!=expected_master_sha256:raise Blocked('Prepared audio hash mismatch')
            plan=G._plan(rec,cfg,language,fps,frame_tolerance)
            if plan['consent_sha256']!=expected_plan_sha256:raise Blocked('Original ASR plan mismatch')
            acquisition=fingerprint({'operation':'word_ASR','audio_sha256':rec['master_sha256']})
            identities=[]
            for c in rec['chunks']:
                identities.append({'acquisition':acquisition,'semantics':fingerprint({'provider':'groq_whisper','model':cfg['model'],'language':language,'master_sha256':rec['master_sha256'],'derivative_sha256':rec['derivative_sha256'],'chunk':{k:v for k,v in c.items() if k!='path'}})})
            ident=row.get('logical_identity')
            for other_path,other_row in asr_journals(work):
                other_id=other_row.get('logical_identity')
                if other_path!=journal and other_row['status']!='CACHED' and (other_id is None or other_id.get('acquisition')==acquisition):raise Blocked('Another unresolved ASR journal exists for this master')
            if identities.count(ident)!=1:raise Blocked('Journal audio or request plan differs')
            i=identities.index(ident);binding=fingerprint({'identity':ident,'api_key_env':cfg['api_key_env']})
            if row.get('binding')!=binding or attempt.get('dispatch_binding')!=binding:raise Blocked('Journal request binding differs')
            stem='asr-responses/'+ident['semantics']+'/attempt-%06d'%attempt['number']
            body=local(work,stem+'.body');meta=local(work,stem+'.json');raw=body.read_bytes();side=read_json(meta) if meta.exists() else None
            member='PROJECT/FRONT/auto-work/'+stem+'.body'
            provenance=verify_response(raw,side,attempt,ident,member,assets,attempt_end)
            try:
                doc=json.loads(raw,parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
                words=doc['words']
                if not isinstance(words,list) or not words:raise ValueError()
                words=[{'word':w['word'],'start':w['start'],'end':w['end']} for w in words]
            except (ValueError,KeyError,TypeError):raise Blocked('ASR response has no valid word timestamps') from None
            results={i:words}
            for j,other in enumerate(identities):
                if j==i:continue
                saved=read_json(local(work,'asr-chunks/'+other['semantics']+'.json'))
                if saved.get('identity')!=other or saved.get('words_sha256')!=fingerprint(saved.get('words')):raise Blocked('Other ASR chunk cache missing or mismatched; no request sent')
                results[j]=saved['words']
            merged=[]
            for j,c in enumerate(rec['chunks']):
                decisions=[];errors=[]
                eligible,_,_=v3_words.exclude_impossible(results[j],rec['samples']/rec['sample_rate'],fps,frame_tolerance,c['offset_seconds'],(c['end_sample']-c['start_sample'])/rec['sample_rate'])
                tolerant_v3.validate_words(eligible,(c['end_sample']-c['start_sample'])/rec['sample_rate'],fps,frame_tolerance,decisions,errors)
                if errors:raise Blocked('Invalid ASR word timestamps; no retry')
                merged.extend({'word':w['word'],'start':w['start']+c['offset_seconds'],'end':w['end']+c['offset_seconds']} for w in results[j])
            eligible,_,_=v3_words.exclude_impossible(merged,rec['samples']/rec['sample_rate'],fps,frame_tolerance)
            errors=[];tolerant_v3.validate_words(eligible,rec['samples']/rec['sample_rate'],fps,frame_tolerance,[],errors)
            if errors:raise Blocked('Merged ASR words fail tolerant clock validation')
            if file_sha(master)!=expected_master_sha256 or body.read_bytes()!=raw or file_sha(journal)!=expected_journal_sha256:raise Blocked('Inputs changed during reconciliation')
            result={'schema':'audioflow.groq-words.v1','audio_sha256':rec['master_sha256'],'asr_derivative':G._description(rec),'plan_sha256':plan['consent_sha256'],'provider':'groq_whisper','model':'whisper-large-v3','words':merged,'alignment_status':'UNVERIFIED','production_ready':False}
            if output is not None:
                out=Path(output);encoded=(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
                if out.exists():
                    if out.is_symlink() or out.read_bytes()!=encoded:raise Blocked('Existing words conflict')
                else:atomic_bytes(out,encoded,replace=False)
            cache=local(work,'asr-chunks/'+ident['semantics']+'.json')
            value={'identity':ident,'words':words,'words_sha256':fingerprint(words)}
            if cache.exists():
                if read_json(cache)!=value:raise Blocked('Existing ASR cache conflicts')
            else:atomic_json(cache,value,replace=False)
            row.setdefault('reconciliations',[]).append({'attempt':attempt['number'],'decision':'PRESERVED_RESPONSE','prior_sha256':expected_journal_sha256,'asr_plan_sha256':expected_plan_sha256,'audio_sha256':expected_master_sha256,'provenance':provenance,'provider_requests':0})
            row['status']='CACHED';attempt['status']='CACHED';attempt['reconciliation']='PRESERVED_RESPONSE';atomic_json(journal,row)
            return result
    finally:lock.unlink(missing_ok=True)
