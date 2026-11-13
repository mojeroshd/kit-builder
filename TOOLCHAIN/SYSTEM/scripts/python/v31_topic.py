"""Topic-choice witness for bounded official research and comment work."""
from front_common import atomic, encode, load, project, publish_dir, require, safe, sha
from v31_gate_receipts import private_project
import re
from pathlib import Path


def uses_v31(root):
    root=Path(root).absolute()
    return project(root).get('front_gate_model')=='v31' or (root/'FRONT/v31-topic-reviews').exists() or (root/'FRONT/v31-topic-receipts').exists()


def prepare(root, topic, brief, limitations):
    root=private_project(root); c=project(root)
    paths={'topic':topic,'research_brief':brief,'limitations':limitations}
    require(len(set(paths.values()))==3,'Three distinct topic-review inputs required')
    inputs={}
    for role,path in paths.items():
        raw=safe(root,path).read_bytes(); text=raw.decode('utf-8')
        require(bool(text.strip()),'Topic-review input cannot be empty: '+role)
        inputs[role]={'path':path,'sha256':sha(raw),'content':text}
    doc={'schema':'timeledger.v31-topic-review.v2','project_id':c['authorization_origin']['project_id'],
         'run_key':c['run_key'],'epoch_sha256':sha(safe(root,'.front-runtime/EPOCH.json').read_bytes()),
         'inputs':inputs,'actions':['topic-choice','offline-research-plan','offline-comment-plan','official-free-tier-research','official-free-tier-comments'],
         'limits':'Official free-tier research and comments within code caps; no automatic retry, paid services or publication.'}
    raw=encode(doc); digest=sha(raw);folder='FRONT/v31-topic-reviews/'+digest
    publish_dir(root/folder,{'packet.json':raw})
    return {'packet':folder+'/packet.json','packet_sha256':digest}


def _packet(root,digest):
    require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid topic packet hash')
    raw=safe(root,'FRONT/v31-topic-reviews/'+digest+'/packet.json').read_bytes()
    require(sha(raw)==digest,'Topic packet changed'); d=load(safe(root,'FRONT/v31-topic-reviews/'+digest+'/packet.json'))
    c=project(root)
    require((d['schema'],d['actions']) in [('timeledger.v31-topic-review.v1',['topic-choice','offline-research-plan','offline-comment-plan']),('timeledger.v31-topic-review.v2',['topic-choice','offline-research-plan','offline-comment-plan','official-free-tier-research','official-free-tier-comments'])] and d['project_id']==c['authorization_origin']['project_id'] and d['run_key']==c['run_key'],'Topic review scope or identity changed')
    limits={'timeledger.v31-topic-review.v1':'Offline planning only; no provider calls, paid services or publication.', 'timeledger.v31-topic-review.v2':'Official free-tier research and comments within code caps; no automatic retry, paid services or publication.'}
    require(d.get('limits')==limits[d['schema']],'Topic review scope text changed')
    require(set(d['inputs'])=={'topic','research_brief','limitations'},'Incomplete topic review')
    for row in d['inputs'].values():
        current=safe(root,row['path']).read_bytes()
        require(sha(current)==row['sha256'] and current.decode('utf-8')==row['content'],'Topic review input changed')
    return d


def accept(root,packet_sha256,message,intent_ref):
    root=private_project(root);packet=_packet(root,packet_sha256)
    require(packet['epoch_sha256']==sha(safe(root,'.front-runtime/EPOCH.json').read_bytes()),'Topic review must be accepted in its prepared epoch')
    require(isinstance(message,str) and message.casefold().strip().rstrip('.!！。').strip() in {'approve','approved','تایید','تأیید','تایید میکنم','تأیید می‌کنم','تایید می‌کنم','تأیید میکنم'},'Explicit positive topic choice required')
    require(isinstance(intent_ref,str) and bool(intent_ref.strip()),'Actual owner message reference required')
    doc={'schema':'timeledger.v31-topic-receipt.v1','packet_sha256':packet_sha256,'owner_message':message,'intent_ref':intent_ref}
    raw=encode(doc);digest=sha(raw);folder='FRONT/v31-topic-receipts/'+digest
    publish_dir(root/folder,{'receipt.json':raw})
    atomic(root/'FRONT/v31-topic-active.json',encode({'receipt_sha256':digest,'packet_sha256':packet_sha256}))
    return {'receipt':folder+'/receipt.json','receipt_sha256':digest}


def fresh_planning_sentence(digest):
    return 'I approve offline research and comment planning for topic receipt '+digest+'.'


def fresh_consent_sentence(digest):
    return 'I approve free-tier official research and comment planning and execution for topic receipt '+digest+', within code caps and without automatic retry.'


def verify_topic_receipt(root,digest):
    root=private_project(root);require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid topic receipt hash')
    path=safe(root,'FRONT/v31-topic-receipts/'+digest+'/receipt.json');raw=path.read_bytes()
    require(sha(raw)==digest,'Topic receipt changed');receipt=load(path)
    require(set(receipt)=={'schema','packet_sha256','owner_message','intent_ref'} and receipt['schema']=='timeledger.v31-topic-receipt.v1','Invalid topic receipt')
    require(isinstance(receipt['owner_message'],str) and receipt['owner_message'].casefold().strip().rstrip('.!！。').strip() in {'approve','approved','تایید','تأیید','تایید میکنم','تأیید می‌کنم','تایید می‌کنم','تأیید میکنم'} and isinstance(receipt['intent_ref'],str) and bool(receipt['intent_ref'].strip()),'Explicit positive topic choice and reference required')
    active=load(safe(root,'FRONT/v31-topic-active.json'))
    require(active=={'receipt_sha256':digest,'packet_sha256':receipt['packet_sha256']},'Topic choice superseded or active receipt changed')
    packet=_packet(root,receipt['packet_sha256'])
    return root,receipt,packet


def consent_packet(root,digest):
    root,receipt,packet=verify_topic_receipt(root,digest)
    sentence=fresh_planning_sentence(digest) if packet['schema']=='timeledger.v31-topic-review.v1' else fresh_consent_sentence(digest)
    return {'schema':'timeledger.v31-fresh-consent-packet.v1','scope':'topic',
            'receipt_sha256':digest,'reviewed_packet':packet,'accepted_sentence':sentence,
            'notice':'Request only; no owner response or authorization is created.'}


def require_topic(root,digest):
    import front_safety
    root,receipt,packet=verify_topic_receipt(root,digest)
    epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
    expected=fresh_planning_sentence(digest) if packet['schema']=='timeledger.v31-topic-review.v1' else fresh_consent_sentence(digest)
    try:grant=front_safety.require_consent(root)
    except ValueError as error:
        stops={'Missing file: .front-runtime/CONSENT.json','Fresh bounded owner consent required after restore/rebuild','Restore-check-only consent does not authorize operations','Dry-run-only consent does not authorize operations'}
        if epoch!=packet['epoch_sha256'] and str(error) in stops:
            raise ValueError(str(error)+'; accepted sentence: '+expected) from error
        raise
    if epoch==packet['epoch_sha256']:
        require(grant['owner_message']==receipt['owner_message'] and grant['intent_ref']==receipt['intent_ref'],'Current topic-choice grant required')
    else:
        require(grant['owner_message']==expected,'Fresh scoped topic consent required after restore; accepted sentence: '+expected)
    return {'receipt_sha256':digest,'packet_sha256':receipt['packet_sha256'],'epoch_sha256':epoch,'consent_sha256':sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())}


def _bound_plan(root,digest,kind,make,path):
    before=require_topic(root,digest); result=make(); raw=safe(root,path).read_bytes()
    require(require_topic(root,digest)==before,'Topic or consent changed during planning')
    record={'schema':'timeledger.v31-topic-plan.v1','kind':kind,**before,'plan_file':path,'plan_sha256':sha(raw)}
    publish_dir(root/'FRONT/v31-topic-plans'/sha(encode(record)),{'plan.json':encode(record)})
    return {'topic_receipt_sha256':digest,'plan_sha256':record['plan_sha256'],'plan':result}


def require_bound_run(root,digest,kind):
    """Recheck the actual choice, epoch, exact plan and approved action scope."""
    context=require_topic(root,digest)
    root,receipt,packet=verify_topic_receipt(root,digest)
    require(project(root).get('front_gate_model')=='v31','V3.1 project marker changed')
    require(packet['schema']=='timeledger.v31-topic-review.v2', 'Planning-only topic approval cannot authorize execution; obtain a new topic review')
    path={'research':'FRONT/RESEARCH_PLAN.json','comments':'FRONT/COMMENTS_PLAN.json'}[kind]
    plan_hash=sha(safe(root,path).read_bytes());records=[]
    for p in (root/'FRONT/v31-topic-plans').glob('*/plan.json'):
        raw=p.read_bytes();require(p.parent.name==sha(raw),'Topic-plan record changed');doc=load(p)
        if doc.get('kind')==kind and all(doc.get(k)==v for k,v in context.items()) and doc.get('plan_sha256')==plan_hash and doc.get('plan_file')==path:records.append(doc)
    require(bool(records),'Current plan is not bound to this topic receipt and epoch')
    return context


def require_research_run(root,digest):
    return require_bound_run(root,digest,'research')

def research_plan(root,digest,config):
    import front_research
    return _bound_plan(private_project(root),digest,'research',lambda:front_research.plan(root,config),'FRONT/RESEARCH_PLAN.json')


def comments_plan(root,digest,config,video_id,max_requests=1):
    import front_comments
    return _bound_plan(private_project(root),digest,'comments',lambda:front_comments.plan(root,config,video_id,max_requests),'FRONT/COMMENTS_PLAN.json')
