"""Independent reviewed v3.1 shot witness; no provider calls or approvals."""
from pathlib import Path
from front_common import encode, project, publish_dir, safe, sha


def private_project(root):
    from front_common import require
    path=Path(root).absolute()
    require(path==path.resolve(), 'Canonical project path required')
    require(not any((p/'.git').exists() for p in (path,*path.parents)), 'Private receipts must remain outside Git checkouts')
    return path


def _shot_content(rows, visual):
    """Pre-alignment identity only; timed shots remain independently hash-bound."""
    from front_handoff_v2 import visual_intents
    from front_common import require
    from front_text import parser
    P=parser();intents=visual_intents(rows,visual);counters={};shots=[]
    for row,intent in zip(rows,intents):
        require(len(P.sentences(row['text']))==1,'Each shot must contain exactly one sentence')
        require(intent!='none','Every shot needs an explicit visual_intent')
        beat=row['beat'];counters[beat]=counters.get(beat,0)+1
        shots.append({'shot_id':f'B{beat}_C{counters[beat]}',
                      'narration':P.spoken_stream(row['text']),'visual_intent':intent})
    return {'schema':'timeledger.v31-text-lock-shots.v1','shots':shots}


def number_readings(rows):
    """Propose, but never apply, deterministic spoken forms for owner review."""
    from audioflow.spoken import convert, VERSION
    sentences=[]
    for row in rows:
        result=convert(row['text'])
        if result['readings'] or result['unknown']:
            sentences.append({'sentence_id':row['sentence_id'], 'text':row['text'],
                              'readings':result['readings'], 'unknown':result['unknown']})
    return {'schema':'timeledger.number-readings-proposal.v1', 'status':'PROPOSED_NOT_APPLIED',
            'converter':VERSION, 'limitations':'Mechanical suggestions only; owner must review context and unresolved forms.',
            'sentences':sentences}


def prepare_shot_review(root):
    """Add the exact pre-alignment shots to the owner packet before review."""
    from front_common import atomic,load,require
    from front_text import current,validate_packet
    root=private_project(root);p,folder,spec,_,rows=current(root)
    existing=p.get('front_review',{}).get('file')
    if existing:
        old=load(safe(root,existing))
        require(old.get('bindings',{}).get('directory')!=folder,'Current draft was already reviewed; create a new revision')
    require(not safe(root,folder+'/script.text-lock.json',False).exists(),'Draft already locked')
    packet_path=safe(root,folder+'/OWNER_REVIEW_PACKET.json');packet=load(packet_path)
    validate_packet(packet,p['front_draft'],spec['producer_id'])
    visual=safe(root,'DRAFT_SCRIPT_v2.md').read_bytes();shots=_shot_content(rows,visual)
    # Focused review must not carry an unseen prior visual choice.
    packet.pop('delta',None)
    packet['notes']='Review the full narration, every sentence visual_intent and source/rubric. Approval also covers free-tier synthesis and ASR under code caps; no paid services, retry, artwork, export approval or publication. No automatic PASS.'
    packet['v31_actions']=['text-lock','free-tier-synthesis','free-tier-asr']
    packet['v31_review_epoch_sha256']=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
    packet['v31_shots']=shots
    packet['v31_number_readings']=number_readings(rows)
    packet['v31_shots_sha256']=sha(encode(shots))
    packet['v31_visual_draft_sha256']=sha(visual)
    atomic(packet_path,encode(packet))
    return {'status':'READY_FOR_OWNER_REVIEW','packet':str(packet_path.relative_to(root)),
            'shots_sha256':packet['v31_shots_sha256'],'shots':len(shots['shots'])}


def verify_shot_packet(root):
    """Verify the actual reviewed packet and current content before locking."""
    from front_common import load,require
    from front_text import current,verify_review
    root=private_project(root);p,folder,_,_,rows=current(root)
    review=verify_review(root,p)
    require('carry' not in review and 'delta' not in review,'A fresh full shot review is required')
    packet=load(safe(root,folder+'/OWNER_REVIEW_PACKET.json'))
    visual=safe(root,'DRAFT_SCRIPT_v2.md').read_bytes();shots=_shot_content(rows,visual)
    if 'v31_number_readings' in packet:
        require(packet['v31_number_readings']==number_readings(rows),'Number reading proposal changed after review')
    require(packet.get('v31_actions')==['text-lock','free-tier-synthesis','free-tier-asr']
            and isinstance(packet.get('v31_review_epoch_sha256'),str)
            and len(packet['v31_review_epoch_sha256'])==64, 'Reviewed audio scope or epoch missing')
    require(packet.get('v31_shots')==shots and packet.get('v31_shots_sha256')==sha(encode(shots))
            and packet.get('v31_visual_draft_sha256')==sha(visual),'Shot content changed after owner review')
    return p,review,visual,shots


def verify_shot_review(root):
    """Revalidate the real reviewed packet, Text Lock and current shot content."""
    from audioflow.owner_audio import _verify_text_lock
    root=private_project(root);p,review,visual,shots=verify_shot_packet(root)
    script=safe(root,p['authoritative']['script']['file']);lock=_verify_text_lock(script)
    from front_common import load
    packet=load(safe(root,p['front_draft']['directory']+'/OWNER_REVIEW_PACKET.json'))
    return {'schema':'timeledger.v31-text-shot-receipt.v1','project_id':p['authorization_origin']['project_id'],
            'run_key':p['run_key'],'review_sha256':p['front_review']['sha256'],
            'review_epoch_sha256':packet['v31_review_epoch_sha256'],
            'text_lock_sha256':lock['text_lock_sha256'],'script_sha256':sha(script.read_bytes()),
            'shots_sha256':sha(encode(shots)),'visual_draft_sha256':sha(visual),
            'owner_message':review['answer']['owner_message'],'intent_ref':review['answer']['intent_ref']}


def record_shot_review(root):
    """Persist a distinct receipt derived from the reviewed packet and Text Lock."""
    root=private_project(root);record=verify_shot_review(root);raw=encode(record)
    folder='FRONT/v31-text-approval-'+sha(raw)
    publish_dir(root/folder,{'receipt.json':raw})
    return {'file':folder+'/receipt.json','sha256':sha(raw),'shots_sha256':record['shots_sha256']}


def require_shot_receipt(root):
    from front_common import require
    root=private_project(root);record=verify_shot_review(root);raw=encode(record)
    path=safe(root,'FRONT/v31-text-approval-'+sha(raw)+'/receipt.json')
    require(path.read_bytes()==raw,'V3 Text Lock shot receipt changed')
    return record
