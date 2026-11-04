"""Explicit opt-in perceptual release. Never converts estimated times to measured.
A local record is integrity evidence, NOT cryptographic reviewer authentication.
Raw Remotion is not sandboxed; the guarded final command must run this validator.
"""
import hashlib,json,math
from pathlib import Path
MODE='reviewed-estimate@1'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def file(root,rel):
    if not isinstance(rel,str) or not rel or "\\" in rel or Path(rel).is_absolute() or '..' in Path(rel).parts:raise ValueError('policy path must be project-local')
    p=root/rel
    if not p.resolve().is_relative_to(root) or not p.is_file() or any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(root)):raise ValueError('policy file missing/unsafe: '+rel)
    return p

def load(p):
    def finite_float(text):
        value=float(text)
        if not math.isfinite(value):raise ValueError('nonfinite JSON')
        return value
    return json.loads(p.read_text(),parse_float=finite_float,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def selected(root):
    p=Path(root)/'render-policy.json'
    if not p.exists():return False
    d=load(p)
    if d.get('mode')=='measured-only@1':return False
    if d.get('mode')!=MODE:raise ValueError('unknown render timing policy')
    return True

def diagnostic_selection(root):
    root=Path(root).resolve()
    if not selected(root):return None
    config=load(file(root,'render-policy.json'))
    if set(config)!={'mode','record_file'}:raise ValueError('Incomplete pending policy selection')
    rel=config['record_file']
    if not isinstance(rel,str) or not rel.startswith('out/') or '\\' in rel or '..' in Path(rel).parts:raise ValueError('Policy record must be contained in out/')
    return {'mode':MODE,'status':'PENDING_REVIEW','approval':'NOT_GRANTED','publish_ready':False}

OWNER_BASIS='owner-listening-checkpoints@1'

def owner_timing_guard(root):
    # Owner-audio (ASR-derived) timing can never be rendered "directly from timing.json".
    p=root/'src/data/timing.json'
    if p.is_file() and not p.is_symlink():
        try:t=load(p)
        except (ValueError,OSError):return
        if isinstance(t,dict) and str(t.get('timing_basis','')).startswith('owner-audio/'):
            raise ValueError('owner-audio timing requires render-policy.json mode reviewed-estimate@1 with an owner listening receipt')

def owner_binding(root,e):
    rel=e.get('project_relative_host')
    if not isinstance(rel,str) or not rel or Path(rel).is_absolute() or '..' in Path(rel).parts or '\\' in rel:raise ValueError('invalid owner project binding')
    project=root
    for _ in Path(rel).parts:project=project.parent
    if (project/rel).resolve()!=root:raise ValueError('owner project/host binding changed')
    bindings=e.get('bindings')
    if not isinstance(bindings,dict) or set(bindings)!={'script','narration_script','text_lock','narration_export'}:raise ValueError('exact script/narration/Text Lock bindings required; renew old owner receipt')
    paths={}
    for name,ref in bindings.items():
        p=file(project,ref['file']);paths[name]=p
        if sha(p)!=ref['sha256']:raise ValueError('owner receipt invalid: '+name+' changed')
    master=file(project,e['master_binding']['file'])
    if sha(master)!=e['audio_sha256'] or e['master_binding']['sha256']!=e['audio_sha256']:raise ValueError('owner receipt invalid: narration_master.wav changed')
    if e.get('narration_script_sha256')!=sha(paths['narration_script']):raise ValueError('NARRATION_SCRIPT.txt hash binding mismatch')
    import importlib.util
    parser=Path(__file__).parent/'parse.py'
    spec=importlib.util.spec_from_file_location('owner_listen_parser',parser);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    spoken=P.spoken_fingerprint(P.read_script(paths['script']))
    from script_locks import text_lock
    text_lock(paths['script'],spoken)
    if spoken!=e.get('spoken_sha256'):raise ValueError('owner receipt invalid: locked spoken script changed')
    return paths,spoken

def owner_listening_lock(root,script,spoken,audio_sha256):
    root=Path(root).resolve()
    if not selected(root):return None
    config=load(file(root,'render-policy.json'));e=load(file(root,config['record_file']))
    if e.get('evidence_basis')!=OWNER_BASIS:return None  # Full HUMAN / AI-mediated path remains.
    checked=validate(root);paths,bound_spoken=owner_binding(root,e)
    if paths['script'].resolve()!=Path(script).resolve() or bound_spoken!=spoken or e['audio_sha256']!=audio_sha256:raise ValueError('final Listen Lock owner receipt does not cover consumed script/audio')
    return {**checked,'method':'OWNER_CHECKPOINTS','full_script_human_review_claimed':False,'text_lock_validated':True}

def validate_owner(root,e):
    """Owner listening route: receipt bound to master audio SHA-256 AND timing SHA-256.
    No model reviewer, reviewed video or authored-SVG profile is required: the owner listens to the
    unchanged master against the exact timing file; visual source changes do not alter that evidence."""
    if e.get('status')!='CONFIRMED':raise ValueError('owner listening blocked shots: '+', '.join(e.get('blocked_shots',[])))
    t=load(file(root,'src/data/timing.json'))
    if t.get('estimated') is not True or t.get('alignment_status')!='UNVERIFIED':raise ValueError('reviewed-estimate must retain honest timing flags')
    meta=load(file(root,'src/data/meta.json'))
    from owner_master_binding import effective_timing,validate as master_binding
    view=effective_timing(root,t)
    evidence_key=e.get('run_key')
    if evidence_key is None and (root/'src/data/owner-master-binding.json').exists():
        bound=master_binding(root,t)
        if bound['stored_timing_run_key'] is not None:raise ValueError('Unexpected missing owner receipt identity')
        evidence_key=bound['run_key']
    if evidence_key!=meta.get('run_key') or view.get('run_key')!=meta.get('run_key'):raise ValueError('policy Run Key mismatch')
    from check_motion_timeline import valid_timing
    if not valid_timing(t):raise ValueError('invalid candidate intervals')
    if e.get('timing_sha256')!=sha(file(root,'src/data/timing.json')):raise ValueError('owner receipt invalid: timing file changed since owner confirmation')
    if e.get('audio_sha256')!=sha(file(root,'public/'+t['audio']['file'])):raise ValueError('owner receipt invalid: master audio changed since owner confirmation')
    ref=e.get('checkpoints')
    if not isinstance(ref,dict) or set(ref)!={'file','sha256'} or not str(ref['file']).startswith('out/'):raise ValueError('hash-bound checkpoint list required under out/')
    cp=file(root,ref['file'])
    if sha(cp)!=ref['sha256']:raise ValueError('owner receipt invalid: checkpoint list changed')
    ids=[c['id'] for c in load(cp).get('checkpoints',[])]
    res=e.get('results')
    if not ids or not isinstance(res,dict) or set(res)!=set(ids) or any(not isinstance(r,dict) or r.get('result')!='PASS' for r in res.values()):raise ValueError('every listening checkpoint must be confirmed PASS by the owner')
    from audioflow.core import fingerprint
    if e.get('results_sha256')!=fingerprint(res):raise ValueError('owner checkpoint results binding changed')
    owner_binding(root,e)
    if e.get('owner_confirmation_source')=='web-timing-report@1':
        from audioflow.web_package import validate_report
        ref=e.get('source_report') or {};source=file(root,ref.get('file'))
        if sha(source)!=ref.get('sha256'):raise ValueError('owner source timing_report.json changed')
        if t.get('owner_package_timing_sha256')!=ref.get('owner_timing_json_sha256'):raise ValueError('owner input timing hash binding differs')
        imported=validate_report(load(source),ref['owner_timing_json_sha256'],e['audio_sha256'],[s['shot_id'] for s in t['spans']])
        if imported['status']!='CONFIRMED' or imported['results']!=res:raise ValueError('all web checkpoints must be marked OK; affected shots remain blocked')
    else:
        msg=e.get('verbatim_user_message')
        if not isinstance(msg,str) or not msg.strip():raise ValueError('verbatim owner message required')
    limits=e.get('accepted_precision_limits')
    if not isinstance(limits,list) or not limits or any(not isinstance(x,str) or not x.strip() for x in limits):raise ValueError('precision limits must be disclosed')
    return {'mode':MODE,'status':'OWNER_LISTENING_CONFIRMED_NOT_MEASURED','evidence_basis':OWNER_BASIS,'estimated':True,'exact_word_boundaries_verified':False,
            'timing_sha256':e['timing_sha256'],'audio_sha256':e['audio_sha256'],'checkpoint_count':len(ids),'publish_ready':False,
            'evidence_authenticity':'OWNER_MESSAGE_RECORDED_NOT_CRYPTOGRAPHICALLY_AUTHENTICATED'}

def validate(root):
    root=Path(root).resolve()
    if not selected(root):
        owner_timing_guard(root)
        return None
    config=load(file(root,'render-policy.json'))
    if set(config)!={'mode','record_file'}:raise ValueError('incomplete reviewed-estimate policy')
    record_path=file(root,config['record_file'])
    if record_path.relative_to(root).parts[0]!='out':raise ValueError('policy evidence must be outside source under out/')
    e=load(record_path)
    if e.get('schema')!=MODE or e.get('exact_word_boundaries_verified') is not False or e.get('publish_ready') is not False:raise ValueError('policy must disclose unverified exact boundaries and no publication approval')
    if e.get('current_source_produced_reviewed_video') is not False:raise ValueError('historical review cannot claim current render provenance')
    if e.get('evidence_basis')==OWNER_BASIS:return validate_owner(root,e)
    t=load(file(root,'src/data/timing.json'));meta=load(file(root,'src/data/meta.json'));plan=load(file(root,'src/data/motion-plan.json'))
    if t.get('estimated') is not True or t.get('alignment_status')!='UNVERIFIED':raise ValueError('reviewed-estimate must retain honest timing flags')
    if meta.get('production_profile')!='authored-explanatory-svg@1':raise ValueError('reviewed-estimate currently requires explicit imported-master SVG profile')
    if e.get('run_key')!=meta.get('run_key') or t.get('run_key')!=meta.get('run_key'):raise ValueError('policy Run Key mismatch')
    preview=load(file(root,'src/data/timing.estimated.json'))
    if any(t.get(k)!=preview.get(k) for k in ('spans','fps','audio','run_key')):raise ValueError('reviewed final timing differs from reviewed preview timing')
    from check_motion_timeline import valid_timing
    if not valid_timing(t):raise ValueError('invalid candidate intervals')
    from check_motion_approval import source_baseline
    baseline=source_baseline(root)
    if e.get('source_baseline_sha256')!=baseline['sha256']:raise ValueError('reviewed-estimate source changed; renewal required')
    for field,path in [('timing_sha256','src/data/timing.json'),('audio_sha256','public/'+t['audio']['file'])]:
        if e.get(field)!=sha(file(root,path)):raise ValueError('policy identity mismatch: '+field)
    def evidence(ref):
        if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:raise ValueError('hash-bound evidence reference required')
        p=file(root,ref['file'])
        if sha(p)!=ref['sha256']:raise ValueError('policy evidence hash changed')
        return p
    video=evidence(e['reviewed_video']);report=load(evidence(e['review_report']));raw=load(evidence(e['provider_response']))
    consent=load(evidence(e['owner_consent']));delta=load(evidence(e['source_delta']))
    message=consent.get('verbatim_user_message')
    if consent.get('scope')!='reviewed-estimate-final-render' or consent.get('publication_authorized') is not False or not isinstance(message,str) or not message.strip():raise ValueError('explicit owner policy/render consent required')
    if delta.get('current_source_baseline_sha256')!=baseline['sha256'] or delta.get('new_render_required') is not True:raise ValueError('source continuation delta missing')
    if not delta.get('preserved_content_files') or not delta.get('changed_runtime_files'):raise ValueError('explicit content preservation/runtime delta required')
    for rel,digest in delta['preserved_content_files'].items():
        if sha(file(root,rel))!=digest:raise ValueError('reviewed content changed: '+rel)
    if not isinstance(delta['changed_runtime_files'],dict):raise ValueError('runtime delta must be an object')
    from check_motion_approval import valid_sha
    for rel,change in delta['changed_runtime_files'].items():
        if rel not in baseline['files'] or not isinstance(change,dict) or set(change)!={'before','after'}:
            raise ValueError('runtime delta must name captured source with before/after hashes')
        if change['before'] is not None and not valid_sha(change['before']):raise ValueError('invalid runtime delta before hash')
        if not valid_sha(change['after']) or sha(file(root,rel))!=change['after']:raise ValueError('runtime delta after hash differs: '+rel)
    if not e.get('producer_id') or not e.get('reviewer_id') or e['producer_id']==e['reviewer_id'] or e['reviewer_id']!=raw.get('modelVersion'):raise ValueError('distinct actual model reviewer required')
    candidates=raw.get('candidates',[])
    if len(candidates)!=1 or candidates[0].get('finishReason')!='STOP':raise ValueError('incomplete provider response')
    text='\n'.join(x['text'] for x in candidates[0].get('content',{}).get('parts',[]) if 'text' in x and not x.get('thought'))
    if json.loads(text)!=report:raise ValueError('report differs from original provider response')
    if report.get('verdict')!='ACCEPT_FOR_PERCEPTUAL_AV_REVIEW' or report.get('blockers')!=[] or report.get('publish_ready') is not False:raise ValueError('media review rejected/incomplete')
    coverage=report.get('coverage',{});iv=coverage.get('interval_inspected_seconds')
    if not {'audio','video'}.issubset(coverage.get('modalities_used',[])) or not isinstance(iv,list) or len(iv)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in iv) or iv[0]!=0 or iv[1]<t['audio']['duration_seconds']-0.05:raise ValueError('full audiovisual coverage required')
    for k in ('visual_relevance','quantity_completeness','spoken_sync','reading','explanatory_motion'):
        if report.get('checks',{}).get(k)!='PASS':raise ValueError('media meaning check unresolved: '+k)
    expected={key+'/'+q['id']:q for key,w in plan['windows'].items() for q in w['quantity_cues']}
    cues=report.get('cue_checks',[])
    if len(cues)!=len(expected) or len({q.get('key') for q in cues})!=len(cues) or {q.get('key') for q in cues}!=set(expected):raise ValueError('cue coverage incomplete/duplicate')
    for q in cues:
        if any(q.get(k)!='PASS' for k in ('perceived_sync','quantity_agreement','reading')):raise ValueError('cue review unresolved: '+q['key'])
        iv=q.get('approximate_heard_interval_seconds');a=expected[q['key']]['spoken_anchor_seconds']
        if not isinstance(iv,list) or len(iv)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in iv) or not 0<=iv[0]<=a<iv[1]<=t['audio']['duration_seconds']+0.05:raise ValueError('candidate cue outside heard interval: '+q['key'])
        if not q.get('actually_heard_quantity_or_phrase') or not q.get('actually_visible_display'):raise ValueError('actual cue observations required')
    spans=load(file(root,'src/data/spans.json'))['spans'];checks=report.get('span_checks',[])
    ids={s['shot_id'] for s in spans}
    if len(checks)!=len(ids) or {s.get('id') for s in checks}!=ids:raise ValueError('full unique source span review required')
    if any(s.get('audible_text_presence')!='COMPLETE' or s.get('candidate_interval_support')!='SUPPORTED' for s in checks):raise ValueError('span presence/interval review unresolved')
    boundary=report.get('chapter_boundary_checks',{})
    if boundary.get('cut_duplicate_or_skip_detected') is not False or boundary.get('systematic_drift_detected') is not False:raise ValueError('cuts/drift unresolved')
    # Unresolved exact-precision limits are not misrepresented as measured alignment.
    limits=report.get('unresolved')
    if not isinstance(limits,list) or any(not isinstance(x,str) or not x.strip() for x in limits) or limits!=e.get('accepted_precision_limits'):raise ValueError('unresolved findings not explicitly disclosed/accepted')
    return {'mode':MODE,'status':'PERCEPTUALLY_REVIEWED_NOT_MEASURED','estimated':True,'exact_word_boundaries_verified':False,'reviewed_video_sha256':sha(video),'approval_sha256':sha(record_path),'source_baseline_sha256':baseline['sha256'],'cue_count':len(cues),'span_count':len(checks),'publish_ready':False,'evidence_authenticity':'PROVIDER_RECORD_RETAINED_NOT_CRYPTOGRAPHICALLY_AUTHENTICATED'}
