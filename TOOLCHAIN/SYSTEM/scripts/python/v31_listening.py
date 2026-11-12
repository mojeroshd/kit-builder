"""Listening review and deterministic v3.1 handoff bound to reviewed bytes."""
from pathlib import Path, PurePosixPath
import re
from front_common import encode, load, project, publish_dir, require, safe, sha, atomic
from v31_gate_receipts import private_project, require_shot_receipt

POSITIVE={'approve','approved','تایید','تأیید','تایید میکنم','تأیید می‌کنم','تایید می‌کنم','تأیید میکنم'}
def positive(message):return isinstance(message,str) and message.casefold().strip().rstrip('.!！。').strip() in POSITIVE

def _producer_hashes():
    from front_common import ROOT
    names=['v31_listening.py','v31_gate_receipts.py','front_common.py','front_audio.py','audioflow/owner_audio.py','front_handoff_v2.py','front_handoff_v31_export.py','v3_word_assembly.py','handoff_v31_evidence.py','front_handoff_v31.py','front_text.py','script_locks.py','adaptive_duration.py','handoff_contract.py','directing_inputs.py','production/parse.py','audioflow/spoken.py','audioflow/tolerant.py','audioflow/tolerant_v3.py']
    paths=[ROOT/'SYSTEM/scripts/python'/n for n in names]+sorted((ROOT/'SYSTEM/contracts/handoff-v2').glob('*'))
    return {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths if p.is_file()}

def prepare(root):
    from v3_word_assembly import project_bounded_word_starts
    import front_safety
    root=private_project(root);front_safety.require_consent(root);c=project(root);text=require_shot_receipt(root)
    require(positive(text['owner_message']),'Positive Text Lock approval required')
    state=load(safe(root,'STATE.json'));require(state.get('state')=='LISTENING_REVIEW_PENDING','Listening review must be pending')
    ex=load(safe(root,'AUDIO_HANDOFF/NARRATION_EXPORT.json'));script=ex['script_file'];lockrel=str(PurePosixPath(script).with_suffix('.text-lock.json'));lock=load(safe(root,lockrel));host=c['host']
    rels={'PROJECT.json','AUDIO_HANDOFF/NARRATION_EXPORT.json','AUDIO_HANDOFF/NARRATION_SCRIPT.txt','AUDIO_HANDOFF/spans.json','AUDIO_HANDOFF/NARRATION_SHOTS.json',script,lockrel,str(PurePosixPath(script).with_suffix('.duration-plan.json')),str(PurePosixPath(script).parent/lock['audit']['file']),c['front_draft']['directory']+'/spec.json',c['front_handoff_ledger']['file'],'DRAFT_SCRIPT_v2.md','audio/owner/narration_master.wav','audio/owner/timing.json','audio/AUDIO_INTAKE_RECEIPT.json','audio/LISTENING_CHECKPOINTS.json',host+'/src/data/timing.json',host+'/src/data/words.json',host+'/public/audio/narration.wav'}
    rels.update(state['evidence'])
    inputs={rel:sha(safe(root,rel).read_bytes()) for rel in sorted(rels)}
    report=load(safe(root,'audio/ALIGNMENT_REPORT.json'));fps=load(safe(root,host+'/src/data/timing.json'))['fps']
    _,gaps=project_bounded_word_starts(report['in_audio_words'],fps)
    doc={'schema':'timeledger.v31-listening-review.v1','project_id':c['authorization_origin']['project_id'],'run_key':c['run_key'],
         'epoch_sha256':sha(safe(root,'.front-runtime/EPOCH.json').read_bytes()),'pending_state_sha256':sha(safe(root,'STATE.json').read_bytes()),
         'text_receipt_sha256':sha(encode(text)),'inputs':inputs,'producer_sha256':_producer_hashes(),
         'listening_checkpoints':load(safe(root,'audio/LISTENING_CHECKPOINTS.json')),
         'word_projection_gaps':gaps,'fps':fps,'ledger':c['front_handoff_ledger']['file'],
         'actions':['accept-all-listening-checkpoints','apply-disclosed-word-projections-for-handoff-only','private-v31-handoff-export'],
         'limits':'Estimated timing, not exact measured word boundaries; no render or publication.'}
    raw=encode(doc);digest=sha(raw);folder='FRONT/v31-listening-reviews/'+digest
    publish_dir(root/folder,{'packet.json':raw});return {'packet':folder+'/packet.json','packet_sha256':digest}

def _packet(root,digest,*,pending):
    require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid listening packet hash')
    path=safe(root,'FRONT/v31-listening-reviews/'+digest+'/packet.json');raw=path.read_bytes();require(sha(raw)==digest,'Listening packet changed');d=load(path);c=project(root)
    require(d['schema']=='timeledger.v31-listening-review.v1' and (d['project_id'],d['run_key'])==(c['authorization_origin']['project_id'],c['run_key']) and d['actions']==['accept-all-listening-checkpoints','apply-disclosed-word-projections-for-handoff-only','private-v31-handoff-export'],'Listening packet scope or identity changed')
    require(sha(encode(require_shot_receipt(root)))==d['text_receipt_sha256'],'Text receipt changed')
    for rel,digest in d['inputs'].items():require(sha(safe(root,rel).read_bytes())==digest,'Listening input changed: '+rel)
    require(_producer_hashes()==d['producer_sha256'],'Handoff producer changed')
    if pending:require(sha(safe(root,'STATE.json').read_bytes())==d['pending_state_sha256'] and sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())==d['epoch_sha256'],'Pending state or epoch changed')
    return d

def confirm(root,packet_sha256,message,intent_ref):
    import front_safety,front_audio
    root=private_project(root);front_safety.require_consent(root);p=_packet(root,packet_sha256,pending=True)
    require(positive(message) and isinstance(intent_ref,str) and bool(intent_ref.strip()),'Positive actual listening message and reference required')
    result=front_audio.confirm(root,message=message,all_pass=True);require(result['status']=='CONFIRMED','Listening acceptance failed')
    _packet(root,packet_sha256,pending=False)
    host=project(root)['host'];names=['STATE.json',host+'/out/owner-listening/RECORD.json',host+'/out/owner-listening/LISTENING_CHECKPOINTS.json',host+'/out/owner-listening/timing_report.imported.json']
    derived={n:sha(safe(root,n).read_bytes()) for n in names}
    doc={'schema':'timeledger.v31-listening-receipt.v1','packet_sha256':packet_sha256,'owner_message':message,'intent_ref':intent_ref,'derived':derived}
    raw=encode(doc);digest=sha(raw);folder='FRONT/v31-listening-receipts/'+digest
    publish_dir(root/folder,{'receipt.json':raw})
    return {'receipt':folder+'/receipt.json','receipt_sha256':digest}

def fresh_consent_sentence(digest):return 'I approve private v3.1 handoff export for listening receipt '+digest+'.'

def _verified_receipt(root,digest):
    root=private_project(root);require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid listening receipt hash')
    path=safe(root,'FRONT/v31-listening-receipts/'+digest+'/receipt.json');raw=path.read_bytes();require(sha(raw)==digest,'Listening receipt changed');r=load(path)
    require(r['schema']=='timeledger.v31-listening-receipt.v1' and positive(r['owner_message']) and bool(r['intent_ref'].strip()),'Invalid listening approval')
    require(set(r)=={'schema','packet_sha256','owner_message','intent_ref','derived'},'Invalid listening receipt fields')
    p=_packet(root,r['packet_sha256'],pending=False)
    host=project(root)['host'];expected={'STATE.json',host+'/out/owner-listening/RECORD.json',host+'/out/owner-listening/LISTENING_CHECKPOINTS.json',host+'/out/owner-listening/timing_report.imported.json'}
    require(isinstance(r['derived'],dict) and set(r['derived'])==expected,'Incomplete listening confirmation evidence')
    native=load(safe(root,host+'/out/owner-listening/RECORD.json'))
    require(native.get('status')=='CONFIRMED' and native.get('verbatim_user_message')==r['owner_message'],'Listening record and owner message differ')
    for rel,h in r['derived'].items():require(sha(safe(root,rel).read_bytes())==h,'Listening confirmation changed: '+rel)
    return root,path,p,r

def consent_packet(root,digest):
    root,path,p,r=_verified_receipt(root,digest)
    return {'schema':'timeledger.v31-fresh-consent-packet.v1','scope':'handoff',
            'receipt_sha256':digest,'reviewed_packet':p,'accepted_sentence':fresh_consent_sentence(digest),
            'notice':'Request only; no owner response or authorization is created.'}

def require_export(root,digest,rs=None,bindings=None):
    import front_safety
    root,path,p,r=_verified_receipt(root,digest)
    grant=front_safety.require_consent(root);epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
    if epoch!=p['epoch_sha256']:require(grant['owner_message']==fresh_consent_sentence(digest),'Fresh scoped listening-export consent required after restore; accepted sentence: '+fresh_consent_sentence(digest))
    if rs is not None:
        allowed=set(p['inputs'])|set(r['derived'])
        if p['word_projection_gaps']:allowed|={'.front-runtime/EPOCH.json','.front-runtime/HANDOFF_WORD_ADJUSTMENT.json',str(path.relative_to(root))}
        require(set(rs.files)<=allowed,'Handoff uses inputs absent from listening review')
    return p,r

def export(root,digest,out):
    from front_handoff_v31_export import export as native_export
    root=private_project(root);p,r=require_export(root,digest)
    if p['word_projection_gaps']:
        epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes());receipt='FRONT/v31-listening-receipts/'+digest+'/receipt.json';c=project(root)
        doc={'schema':'timeledger.handoff-word-adjustment.v1','project_id':c['authorization_origin']['project_id'],'run_key':c['run_key'],'epoch_sha256':epoch,'alignment_sha256':p['inputs']['audio/ALIGNMENT_REPORT.json'],'master_sha256':p['inputs']['audio/owner/narration_master.wav'],'fps':p['fps'],'approval_file':receipt,'approval_sha256':sha(safe(root,receipt).read_bytes()),'intent_ref':r['intent_ref']}
        target=safe(root,'.front-runtime/HANDOFF_WORD_ADJUSTMENT.json',False)
        require(not target.exists() or load(target)==doc,'Existing word adjustment grant conflicts')
        if not target.exists():atomic(target,encode(doc))
    return native_export(root,out,p['ledger'],listening_receipt=digest)
