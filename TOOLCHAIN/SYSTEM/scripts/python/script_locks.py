"""Text and listening locks are separate, current-artifact-bound state transitions."""
import hashlib,json,re
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def content_sha(p):
    raw=Path(p).read_text()
    raw=re.sub(r'^(Spoken SHA-256|Listen-pass done):[^\r\n]*',r'\1: <lock-metadata>',raw,flags=re.M|re.I)
    return hashlib.sha256(raw.encode()).hexdigest()
def local(root,name):
    if not isinstance(name,str) or not name or '\\' in name or Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError('Lock evidence must be local')
    p=Path(root)/name
    if not p.resolve().is_relative_to(Path(root).resolve()) or any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(root)) or not p.is_file():raise ValueError('Missing/unsafe lock evidence: '+name)
    return p

def text_lock(script,spoken,audit=None):
    # Stage gate (owner decision, 2026-11-19): a state-managed episode may
    # not lock text before its competitor comparison is recorded and intact.
    from episode_state import enforce_near
    enforce_near([Path(script)],'text_lock')
    from front_text import require_lock
    require_lock(script)
    script=Path(script);target=script.with_suffix('.text-lock.json')
    if audit is not None:
        from research_stage import require_for_script
        require_for_script(script)
        p=local(script.parent,audit);d=json.loads(p.read_text())
        if d.get('scope')!='checkpoint-B-text-audit' or d.get('result')!='PASS' or not d.get('reviewer_id') or not d.get('producer_id') or d['reviewer_id']==d['producer_id'] or not d.get('limitations') or d.get('publication_authorized') is not False:raise ValueError('Independent Checkpoint B text audit required')
        if d.get('spoken_sha256')!=spoken or d.get('script_content_sha256')!=content_sha(script):raise ValueError('Checkpoint B audit is stale')
        from adaptive_duration import validate as duration_plan
        duration=duration_plan(script)
        if d.get('duration_plan_sha256')!=duration['plan_sha256']:raise ValueError('Checkpoint B must review and bind the actual adaptive duration plan')
        state={'duration_plan_sha256':duration['plan_sha256'],'state':'TEXT_LOCKED','spoken_sha256':spoken,'script_content_sha256':content_sha(script),'audit':{'file':audit,'sha256':sha(p)}}
        from project_workflow import atomic,js
        atomic(target,js(state))
    state=json.loads(target.read_text());p=local(script.parent,state['audit']['file'])
    if state.get('state')!='TEXT_LOCKED' or state.get('spoken_sha256')!=spoken or state.get('script_content_sha256')!=content_sha(script) or sha(p)!=state['audit']['sha256']:raise ValueError('Text Lock is stale; renew independent text audit')
    d=json.loads(p.read_text())
    if d.get('scope')!='checkpoint-B-text-audit' or d.get('result')!='PASS' or not d.get('reviewer_id') or not d.get('producer_id') or d['reviewer_id']==d['producer_id'] or d.get('publication_authorized') is not False or not d.get('limitations'):raise ValueError('Independent current text audit required')
    if d.get('spoken_sha256')!=spoken or d.get('script_content_sha256')!=content_sha(script):raise ValueError('Text audit no longer matches script')
    if 'duration_plan_sha256' in state:
        from adaptive_duration import validate as duration_plan
        if duration_plan(script)['plan_sha256']!=state['duration_plan_sha256'] or d.get('duration_plan_sha256')!=state['duration_plan_sha256']:raise ValueError('Adaptive duration plan changed; renew actual B review before dependent work')
    return state

def listen_lock(script,spoken,receipt=None,audio_sha256=None):
    script=Path(script);text_lock(script,spoken)
    target=script.with_suffix('.listen-lock.json')
    if target.is_symlink():raise ValueError('Listen Lock must not be a symlink')
    marker=re.findall(r'^Listen-pass done:([^\r\n]*)$',script.read_text(),re.M|re.I)
    headerless=not marker
    if headerless:
        # A newly inserted metadata line would invalidate immutable B/plan hashes.
        # Resolve an explicitly supplied, fully validated receipt instead; on reads
        # the versioned lock is only a locator, never a substitute for validation.
        if receipt is not None:
            name=receipt
        else:
            saved=json.loads(target.read_text())
            if not isinstance(saved,dict) or saved.get('evidence_binding')!='explicit-receipt@1':
                raise ValueError('Missing explicit-receipt Listen Lock binding')
            ref=saved.get('receipt')
            if not isinstance(ref,dict):raise ValueError('Missing Listen Lock receipt reference')
            name=ref.get('file')
    else:
        if len(marker)!=1 or not marker[0].strip():
            raise ValueError('Listen-pass done must reference one specific evidence record')
        name=marker[0].strip()
    evidence=local(script.parent,name)
    if receipt is not None and local(script.parent,receipt).resolve()!=evidence.resolve():raise ValueError('Listen marker and supplied evidence differ')
    d=json.loads(evidence.read_text())
    if d.get('method')=='AI-mediated audio review':
        from review_evidence import validate_prelisten
        checked=validate_prelisten(script,evidence)
        audio=d['audio']['sha256']
    else:
        if d.get('schema')!='time-and-ledger.listen.v1' or d.get('method')!='HUMAN' or d.get('scope')!='full_script' or d.get('result')!='PASS' or d.get('coverage_complete') is not True or not d.get('reviewer_id') or not d.get('limitations') or d.get('script_sha256')!=sha(script):raise ValueError('Valid full human listening evidence required')
        if not isinstance(d.get('findings'),list) or any(f.get('severity')!='OPTIONAL' and f.get('resolved') is not True for f in d['findings']):raise ValueError('Unresolved listening findings')
        ref=d.get('audio',{});p=local(evidence.parent,ref.get('path'))
        if sha(p)!=ref.get('sha256'):raise ValueError('Listening audio changed')
        audio=ref['sha256'];checked={'method':'HUMAN','audio_sha256':audio,'authenticity':'DECLARED_NOT_AUTHENTICATED'}
    if audio_sha256 is not None and audio!=audio_sha256:raise ValueError('Listen Lock does not cover the consumed master')
    state={'state':'LISTEN_LOCKED','spoken_sha256':spoken,'script_sha256':sha(script),'receipt':{'file':name,'sha256':sha(evidence)},'audio_sha256':audio}
    if headerless:state['evidence_binding']='explicit-receipt@1'
    if receipt is not None:
        from project_workflow import atomic,js
        atomic(target,js(state))
    elif json.loads(target.read_text())!=state:raise ValueError('Listen Lock is stale; inspect current master')
    return checked

def short_plan(script,spoken):
    p=Path(script).with_suffix('.short-plan.json')
    if not p.exists():return False
    d=json.loads(p.read_text())
    if d.get('mode')!='planned-short@1' or d.get('spoken_sha256')!=spoken or d.get('script_content_sha256')!=content_sha(script) or type(d.get('planned_seconds')) not in (int,float) or not 600<=d['planned_seconds']<900:raise ValueError('Invalid/stale bounded short-episode planning selection')
    if d.get('result')!='PASS' or not d.get('reviewer_id') or not d.get('producer_id') or d['reviewer_id']==d['producer_id']:raise ValueError('Independent short-script planning review required')
    for key in ('completeness','payoff','pacing'):
        r=d.get(key,{})
        if r.get('result')!='PASS' or not isinstance(r.get('basis'),str) or len(r['basis'].split())<3:raise ValueError('Short planning requires actual '+key+' review')
    return True
