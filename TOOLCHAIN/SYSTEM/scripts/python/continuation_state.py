"""Bounded operational checkpoint inventory. No approvals, provider calls or recovery actions."""
import json,hashlib,re
from checkpoint_safety import screen_bytes
from pathlib import Path

def acquisition_state(root,c,payload,safe,private):
    root=Path(root);files={};missing=[];workspaces=[]
    def put(p):
        rel=p.relative_to(root).as_posix();safe(root,rel)
        if not p.is_file() or private(rel):raise ValueError('Unsafe operational checkpoint input: '+rel)
        raw=p.read_bytes()
        screen_bytes(rel,raw)
        files[rel]=hashlib.sha256(raw).hexdigest();payload['PROJECT/'+rel]=raw
    candidates=set(c.get('inputs',[]))|{'audio.project.json'}
    for rel in sorted(candidates):
        cfgpath=safe(root,rel,False)
        if not cfgpath.is_file() or cfgpath.suffix.lower()!='.json':continue
        try:cfg=json.loads(cfgpath.read_text())
        except (ValueError,UnicodeError):continue
        if not isinstance(cfg,dict) or cfg.get('schema_version')!='audioflow.project.v1':continue
        put(cfgpath);base=cfgpath.parent.relative_to(root)
        def resolve(name):return safe(root,(base/name).as_posix(),False)
        # Configuration paths are contained; credentials/model trees are never inferred as payload.
        work=resolve(cfg.get('workspace','.audioflow'))
        if work==cfgpath.parent or cfgpath.is_relative_to(work):raise ValueError('Invalid acquisition workspace')
        source=resolve(cfg['spans_file'])
        if source.is_file():put(source)
        else:missing.append(source.relative_to(root).as_posix())
        item={'config':rel,'workspace':work.relative_to(root).as_posix(),'unresolved_attempts':[],
              'lock_meaning':'NO_PROCESS_LIVENESS_CLAIM','external_model_and_runtime':'NOT_BUNDLED'}
        chosen=set()
        for folder in ('request-attempts','tts-cache','asr-cache','proposals','restore-clearances'):
            p=work/folder
            if p.is_symlink():raise ValueError('Symlink in acquisition workspace')
            if p.exists():
                for q in p.rglob('*'):
                    if q.is_symlink():raise ValueError('Symlink in acquisition checkpoint')
                    if q.is_file():
                        relq=q.relative_to(root).as_posix();safe(root,relq)
                        # Screen common private files/JSON even when not selected for export.
                        if private(relq):screen_bytes(relq,b'')
                        if q.suffix.lower()=='.json':screen_bytes(relq,q.read_bytes())
                        parts=q.relative_to(p).parts
                        selected=False
                        if folder=='request-attempts':
                            if len(parts)==1 and q.suffix=='.json':
                                journal=json.loads(q.read_bytes())
                                if not isinstance(journal,dict) or journal.get('schema')!='audioflow.attempt.v1' or not all(k in journal for k in ('binding','operation','status','attempts')):
                                    raise ValueError('Unrecognized request journal; preserve and reconcile explicitly: '+relq)
                                selected=True
                            else:raise ValueError('Unrecognized request-attempt artifact; cannot silently discard replay state: '+relq)
                        elif folder=='tts-cache':selected=len(parts)==2 and bool(re.fullmatch(r'[0-9]{6}\.(wav|json)',parts[1]))
                        elif folder=='asr-cache':selected=len(parts)==1 and q.suffix=='.json'
                        elif folder=='proposals':selected=len(parts)==2 and parts[1] in ('result.json','timing.proposed.json','words.proposed.json','cues.proposed.json','comparison.proposed.json')
                        elif folder=='restore-clearances':selected=len(parts)==1 and q.suffix=='.json'
                        if selected:chosen.add(q)
        for n in ('audio-lock.json','stitch-record.json','latest.json','resume-required.json'):
            p=work/n
            if p.exists():chosen.add(p)
        lock=work/'audio-lock.json'
        if lock.is_file():
            data=json.loads(lock.read_text());master=resolve((Path(cfg.get('workspace','.audioflow'))/data['file']).as_posix())
            if not master.is_file():raise ValueError('Frozen master missing from acquisition checkpoint')
            if hashlib.sha256(master.read_bytes()).hexdigest()!=data.get('audio_sha256'):raise ValueError('Frozen master changed before checkpoint')
            chosen.add(master)
        for q in sorted(chosen):
            put(q)
            if q.parent==work/'request-attempts':
                data=json.loads(q.read_text())
                if data.get('status') not in ('CACHED',):item['unresolved_attempts'].append(q.relative_to(root).as_posix())
        runlock=work/'run.lock'
        if runlock.exists():
            safe(root,runlock.relative_to(root).as_posix());raw=runlock.read_bytes()
            files[runlock.relative_to(root).as_posix()]=hashlib.sha256(raw).hexdigest()
            marker=work/'resume-required.json';key='PROJECT/'+marker.relative_to(root).as_posix()
            # Never transplant a foreign PID lock as evidence that a process is live.
            if key not in payload:
                payload[key]=(json.dumps({'schema':'audioflow.restore-required.v1','prior_run_lock_sha256':hashlib.sha256(raw).hexdigest(),
                    'process_liveness':'UNKNOWN_ON_RESTORED_HOST','retry_authorized':False,
                    'required_action':'Verify local quiescence and acknowledge exact marker; unresolved request journals still require their own explicit reconciliation'},sort_keys=True)+'\n').encode()
            item['restored_lock']='resume-required.json; no live PID adopted'
        # Unknown files are not silently claimed as a complete operational inventory.
        excluded=[]
        if work.is_dir():
            for q in work.rglob('*'):
                if q.is_symlink():raise ValueError('Symlink in acquisition workspace')
                if q.is_file() and q not in chosen and q!=runlock:excluded.append(q.relative_to(root).as_posix())
        item['excluded_files']=sorted(excluded);workspaces.append(item)
    return {'schema':'ledger.acquisition-checkpoint.v1','source_files':files,'workspaces':workspaces,'missing_inputs':missing,
            'authorization':'NO_NEW_GRANTS','external_owner_state':'MUST_BE_SUPPLIED_AND_RECONCILED_SEPARATELY'}

def review_request(phase,keys,scope,identity,silent=False):
    from silent_comprehension import review_requirements
    requirements=review_requirements(scope,keys) if silent and scope else None
    data={'schema':'ledger.packet-review-request.v1','phase':phase,'scope':scope,
          'input_identity':identity,'actual_window_ids':keys,'silent_requirements':requirements,
          'review_status':'NOT_RUN','render_authorized':False,'publication_authorized':False}
    data['receipt_scope']={'source':'source-quantity-visual-plan','opening':'owner-opening-sample-acceptance','whole-candidate':'full-candidate-audiovisual-review'}.get(phase)
    data['receipt_fields']=['scope','result','inputs','limitations','publication_authorized'] if scope else []
    if phase in ('source','whole-candidate'):data['receipt_fields']+=['reviewer_id','producer_id']
    if phase=='source':data['receipt_fields']+=['raw_input_hashes','covered_input_hashes','visual_direction_review','silent_comprehension_review']
    if phase=='opening':data['receipt_fields']+=['visual_direction_review','silent_comprehension_review']
    if phase=='whole-candidate':data['receipt_fields']+=['silent_comprehension_review']
    text='''# Current phase-specific review / continuation request
Read PROJECT/PROJECT.json, PROJECT/CONTINUE_HERE.md and REVIEW/REQUEST.json.
This packet grants NO API, synthesis, render, retry, owner acceptance or publication authority.
Inspect only actual supplied evidence. Filenames, structural tests and declared motion do not prove listening, beauty, silent understanding or historical truth. If media is absent or playback unavailable, record NOT RUN; never invent observations or reviewers.
For SOURCE: inspect the whole current treatment/source, including brand, meaningful action and silent inference; report source-prediction, never playback. Preserve exact raw/normalized bindings required by the consumer.
For OPENING: review only the existing frame-zero <=60s sample and the immutable execution's checked windows. Do not claim unseen future scenes. Use the same actual owner decision, not an additional approval ceremony.
For WHOLE-CANDIDATE: review the existing complete native1920x1080 file, with audio and also muted. The independent full_candidate_av_review scope is full-candidate-audiovisual-review; bind actual source/media/immutable execution identities, actual reviewer_id distinct from producer_id, limitations, findings and publication_authorized:false. Whole-candidate silent observer_id must equal that actual reviewer_id.
Follow silent_requirements in REQUEST.json: source prediction is different from muted-playback-existing-file. Record actual observed takeaways and unresolved confusions, not generic PASS or narration copied as captions. Existing gates reject unresolved confusion; this request does not prefill a passing receipt.
One opening sample, then one complete candidate; review the same existing files. NO full540 preview, separate muted encode, routine corrective-render ladder or unchanged second encode is authorized. Report a concrete defect and the smallest fix for the operator's bounded revision decision. Do not execute a correction yourself.
For CHECKPOINT: missing host/media/timing is pending work, not failed viewing and not permission to manufacture placeholders. Follow the actual next action and missing/external input list. Owner/session/head/module records must be supplied and validated separately; no prior grant is transferred.
'''
    return data,text
