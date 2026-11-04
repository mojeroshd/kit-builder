"""TEST ONLY synthetic state and text audits. Never imported by production code.
No production trust provisioning, genuine owner consent or media acceptance.
"""
import atexit,base64,hashlib,json,os,re,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
import artifact_security as A,owner_state as O,script_locks as L
_STATE=None

def text_locked(script):
    """Current structural B-lock fixture; only unrelated research is mocked.
    Actual parser, adaptive plan validation, content hashes and text-lock consumer run.
    Synthetic declarations never establish genuine review or channel research.
    """
    import adaptive_duration as D
    P=D.parser()
    script=Path(script);parsed=P.read_script(script);spoken=P.spoken_fingerprint(parsed)
    script.write_text(re.sub(r'^Spoken SHA-256:[^\r\n]*','Spoken SHA-256: '+spoken,script.read_text(),count=1,flags=re.M|re.I))
    rows=[{'beat_id':b['id'],'spoken_words':sum(P.count_words(c['text']) for c in b['chunks']),'question':'Synthetic fixture question','new_understanding':'Synthetic fixture mechanism','loss_if_removed':'The synthetic tested link would disappear','nonoverlap_hold_seconds':0,'hold_purpose':''} for b in parsed.beats]
    seconds=sum(row['spoken_words'] for row in rows)/138*60
    plan={'schema':D.SCHEMA,'policy':D.POLICY,'script_content_sha256':L.content_sha(script),'spoken_sha256':spoken,'audience_promise':'SYNTHETIC fixture only','causal_answer':'SYNTHETIC mechanism','evidence_boundary':'No historical truth claimed','runtime_reason':'Synthetic unit fixture, not an episode runtime decision','scope_split_decision':'Synthetic single mechanism','limitations':'SYNTHETIC TEST ONLY; no editorial acceptance','position':'shorter' if seconds<540 else 'longer' if seconds>600 else 'reference','pacing':{'wpm_min':138,'wpm_max':138,'basis':'SYNTHETIC assumption, not measured speech','time_stretch':False,'padding':False},'sections':rows,'ending_seconds':0,'ending_purpose':'','editorial_checks':{'compression_loss':'Synthetic test only','redundancy_removed':'No prose quality claim','visual_vs_spoken':'No actual visuals reviewed'}}
    D.plan_path(script).write_bytes(A.canonical(plan));duration=D.validate(script)
    d={'scope':'checkpoint-B-text-audit','result':'PASS','producer_id':'TEST-ONLY-producer','reviewer_id':'TEST-ONLY-independent-reviewer','spoken_sha256':spoken,'script_content_sha256':L.content_sha(script),'duration_plan_sha256':duration['plan_sha256'],'limitations':'SYNTHETIC REGRESSION FIXTURE, not a real independent audit','publication_authorized':False}
    p=script.parent/'test-only-text-audit.json';p.write_bytes(A.canonical(d))
    with patch('research_stage.require_for_script',return_value={'scope':'SYNTHETIC isolated prerequisite; not research acceptance'}):L.text_lock(script,spoken,p.name)
    return spoken

def test_state():
    """Explicit test-only public trust bootstrap; actual Ed25519 check still executes.
    All files live in a disposable TEST-ONLY tmp tree, never /etc or production state.
    """
    global _STATE
    if _STATE is not None:return _STATE
    tmp=tempfile.TemporaryDirectory(prefix='tal-TEST-ONLY-state-');root=Path(tmp.name)
    private=root/'TEST-ONLY-private.pem';public=root/'TEST-ONLY-public.pem'
    subprocess.run(['/usr/bin/openssl','genpkey','-algorithm','Ed25519','-out',str(private)],check=True,capture_output=True)
    subprocess.run(['/usr/bin/openssl','pkey','-in',str(private),'-pubout','-out',str(public)],check=True,capture_output=True)
    event={'seq':1,'previous_sha256':'0'*64,'kind':'migration','api_calls_delta':0,'cumulative_api_calls':0,'data':{'limitations':'SYNTHETIC TEST STATE: NO CALLS, APPROVAL OR MEDIA ACCEPTANCE'}}
    (root/'state').mkdir();state=root/'state/OWNER_STATE.jsonl';state.write_bytes(A.canonical(event)+b'\n');digest=hashlib.sha256(A.canonical(event)).hexdigest()
    payload={'schema':'ledger.owner-state-head.v1','head_sha256':digest,'events':1,'cumulative_api_calls':0,'nonce':'f'*64}
    message=root/'TEST-ONLY-message';message.write_bytes(A.canonical(payload));sig=root/'TEST-ONLY-signature'
    subprocess.run(['/usr/bin/openssl','pkeyutl','-sign','-inkey',str(private),'-rawin','-in',str(message),'-out',str(sig)],check=True,capture_output=True)
    head=root/'TEST-ONLY-head.json';head.write_bytes(A.canonical({'payload':payload,'signature':base64.b64encode(sig.read_bytes()).decode()}))
    patches=[patch.object(A,'trusted_public_key',return_value=public),patch.object(O,'current_state_head',return_value=head.read_bytes()),patch.dict(os.environ,{'LEDGER_OWNER_STATE':str(state),'LEDGER_OWNER_STATE_HEAD':str(head)})]
    for p in patches:p.start()
    def cleanup():
        for p in reversed(patches):p.stop()
        tmp.cleanup()
    atexit.register(cleanup);_STATE=digest
    return digest

from contextlib import contextmanager
@contextmanager
def media_commands(responses=None,repeat=None,side_effect=None):
    """Mock only media probe/decode; real static scanners/signature checks stay active."""
    real=subprocess.run;items=iter(responses or []);effects=iter(side_effect) if side_effect is not None and not callable(side_effect) else None
    def dispatch(command,*a,**k):
        if Path(str(command[0])).name in ('ffprobe','ffmpeg'):
            if effects is not None:
                value=next(effects)
                if isinstance(value,BaseException):raise value
                return value
            if side_effect is not None:return side_effect(command,*a,**k)
            return repeat if repeat is not None else next(items)
        return real(command,*a,**k)
    with patch.object(subprocess,'run',side_effect=dispatch) as mocked:yield mocked

@contextmanager
def native_gate_result(returncode=0,side_effect=None):
    """Only mock the check.py child; static import scans remain real and fail closed."""
    from types import SimpleNamespace
    from unittest.mock import Mock
    real=subprocess.run;selected=Mock(side_effect=side_effect,return_value=SimpleNamespace(returncode=returncode))
    def dispatch(command,*a,**k):
        if any(Path(str(x)).name=='check.py' for x in command[:2]):return selected(command,*a,**k)
        return real(command,*a,**k)
    with patch.object(subprocess,'run',side_effect=dispatch):yield selected

@contextmanager
def synthetic_recovery_authorization(root,launch):
    """Disposable TEST ONLY Ed25519 proof; never production trust or consent."""
    import production_guard as G
    with tempfile.TemporaryDirectory(prefix='TEST-ONLY-render-recovery-') as td:
        t=Path(td);private=t/'TEST-ONLY-private.pem';public=t/'TEST-ONLY-public.pem'
        subprocess.run(['/usr/bin/openssl','genpkey','-algorithm','Ed25519','-out',str(private)],check=True,capture_output=True)
        subprocess.run(['/usr/bin/openssl','pkey','-in',str(private),'-pubout','-out',str(public)],check=True,capture_output=True)
        payload={**G.recovery_payload(root,launch),'nonce':'e'*64};message=t/'message';message.write_bytes(A.canonical(payload));sig=t/'sig'
        subprocess.run(['/usr/bin/openssl','pkeyutl','-sign','-inkey',str(private),'-rawin','-in',str(message),'-out',str(sig)],check=True,capture_output=True)
        proof=t/'TEST-ONLY-recovery.json';proof.write_bytes(A.canonical({'payload':payload,'signature':base64.b64encode(sig.read_bytes()).decode()}))
        with patch.object(A,'trusted_public_key',return_value=public):yield proof

def synthetic_terminal_receipts(host,gate,alias):
    """TEST ONLY terminal protocol fixture, not a render or media/owner acceptance.
    Real producer commit/abort transitions have separate real-process regressions.
    """
    host=Path(host);e=gate['execution'];identity=e.setdefault('execution_id','a'*32)
    journal='out/.render-promotion-'+identity+'.json';attempt='out/render-receipts/'+identity+'.json'
    e.update({'completion_protocol':'ledger.render-terminal.v1','promotion_journal':journal,'launch_sha256':'0'*64,
              'output_bytes':(host/e['output_file']).stat().st_size})
    raw=(json.dumps(gate,indent=2,allow_nan=False)+'\n').encode()
    for rel in (attempt,alias):
        p=host/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    j={'schema':'ledger.render-promotion.v2','execution_id':identity,'state':'COMMITTED','launch_sha256':'0'*64,
       'output':e['output_file'],'candidate_sha256':e['output_sha256'],'output_bytes':e['output_bytes'],
       'receipt_files':{'attempt':attempt,'alias':alias},'receipt_sha256':hashlib.sha256(raw).hexdigest()}
    (host/journal).write_text(json.dumps(j,indent=2)+'\n')
    return raw
