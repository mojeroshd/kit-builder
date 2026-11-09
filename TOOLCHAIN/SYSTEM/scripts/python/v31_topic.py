"""Topic-choice witness for offline research and comment planning."""
from front_common import encode, load, project, publish_dir, require, safe, sha
from v31_gate_receipts import private_project
import re


def prepare(root, topic, brief, limitations):
    root=private_project(root); c=project(root)
    paths={'topic':topic,'research_brief':brief,'limitations':limitations}
    require(len(set(paths.values()))==3,'Three distinct topic-review inputs required')
    inputs={}
    for role,path in paths.items():
        raw=safe(root,path).read_bytes(); text=raw.decode('utf-8')
        require(bool(text.strip()),'Topic-review input cannot be empty: '+role)
        inputs[role]={'path':path,'sha256':sha(raw),'content':text}
    doc={'schema':'timeledger.v31-topic-review.v1','project_id':c['authorization_origin']['project_id'],
         'run_key':c['run_key'],'epoch_sha256':sha(safe(root,'.front-runtime/EPOCH.json').read_bytes()),
         'inputs':inputs,'actions':['topic-choice','offline-research-plan','offline-comment-plan'],
         'limits':'Offline planning only; no provider calls, paid services or publication.'}
    raw=encode(doc); digest=sha(raw);folder='FRONT/v31-topic-reviews/'+digest
    publish_dir(root/folder,{'packet.json':raw})
    return {'packet':folder+'/packet.json','packet_sha256':digest}


def _packet(root,digest):
    require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid topic packet hash')
    raw=safe(root,'FRONT/v31-topic-reviews/'+digest+'/packet.json').read_bytes()
    require(sha(raw)==digest,'Topic packet changed'); d=load(safe(root,'FRONT/v31-topic-reviews/'+digest+'/packet.json'))
    c=project(root)
    require(d['schema']=='timeledger.v31-topic-review.v1' and d['project_id']==c['authorization_origin']['project_id'] and d['run_key']==c['run_key'] and d['actions']==['topic-choice','offline-research-plan','offline-comment-plan'],'Topic review scope or identity changed')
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
    return {'receipt':folder+'/receipt.json','receipt_sha256':digest}


def fresh_consent_sentence(digest):
    return 'I approve offline research and comment planning for topic receipt '+digest+'.'


def verify_topic_receipt(root,digest):
    root=private_project(root);require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'Invalid topic receipt hash')
    path=safe(root,'FRONT/v31-topic-receipts/'+digest+'/receipt.json');raw=path.read_bytes()
    require(sha(raw)==digest,'Topic receipt changed');receipt=load(path)
    require(set(receipt)=={'schema','packet_sha256','owner_message','intent_ref'} and receipt['schema']=='timeledger.v31-topic-receipt.v1','Invalid topic receipt')
    require(isinstance(receipt['owner_message'],str) and receipt['owner_message'].casefold().strip().rstrip('.!！。').strip() in {'approve','approved','تایید','تأیید','تایید میکنم','تأیید می‌کنم','تایید می‌کنم','تأیید میکنم'} and isinstance(receipt['intent_ref'],str) and bool(receipt['intent_ref'].strip()),'Explicit positive topic choice and reference required')
    packet=_packet(root,receipt['packet_sha256'])
    return root,receipt,packet


def require_topic(root,digest):
    import front_safety
    root,receipt,packet=verify_topic_receipt(root,digest);grant=front_safety.require_consent(root)
    epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
    if epoch==packet['epoch_sha256']:
        require(grant['owner_message']==receipt['owner_message'] and grant['intent_ref']==receipt['intent_ref'],'Current topic-choice grant required')
    else:require(grant['owner_message']==fresh_consent_sentence(digest),'Fresh scoped topic planning consent required after restore')
    return {'receipt_sha256':digest,'packet_sha256':receipt['packet_sha256'],'epoch_sha256':epoch,'consent_sha256':sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())}


def _bound_plan(root,digest,kind,make,path):
    before=require_topic(root,digest); result=make(); raw=safe(root,path).read_bytes()
    require(require_topic(root,digest)==before,'Topic or consent changed during planning')
    record={'schema':'timeledger.v31-topic-plan.v1','kind':kind,**before,'plan_file':path,'plan_sha256':sha(raw)}
    publish_dir(root/'FRONT/v31-topic-plans'/sha(encode(record)),{'plan.json':encode(record)})
    return {'topic_receipt_sha256':digest,'plan_sha256':record['plan_sha256'],'plan':result}


def research_consent_sentence(digest,plan_hash):
    return 'I approve bounded official research for topic receipt '+digest+' and research plan '+plan_hash+', within code caps and without automatic retry.'


def require_research_run(root,digest):
    """Check topic inputs, action-specific actual consent, and plan before dispatch."""
    import front_safety
    root,receipt,packet=verify_topic_receipt(root,digest)
    epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
    plan_hash=sha(safe(root,'FRONT/RESEARCH_PLAN.json').read_bytes())
    grant=front_safety.require_consent(root)
    require(grant['owner_message']==research_consent_sentence(digest,plan_hash),'Explicit research execution consent for exact topic receipt and plan required')
    context={'receipt_sha256':digest,'packet_sha256':receipt['packet_sha256'],'epoch_sha256':epoch,'consent_sha256':sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())}
    records=[]
    for path in (root/'FRONT/v31-topic-plans').glob('*/plan.json'):
        raw=path.read_bytes();require(path.parent.name==sha(raw),'Topic-plan record changed')
        doc=load(path)
        if doc.get('kind')=='research' and doc.get('receipt_sha256')==digest and doc.get('epoch_sha256')==context['epoch_sha256'] and doc.get('plan_sha256')==plan_hash and doc.get('plan_file')=='FRONT/RESEARCH_PLAN.json':records.append(doc)
    require(bool(records),'Current research plan is not bound to this topic receipt and epoch')
    return context

def research_plan(root,digest,config):
    import front_research
    return _bound_plan(private_project(root),digest,'research',lambda:front_research.plan(root,config),'FRONT/RESEARCH_PLAN.json')


def comments_plan(root,digest,config,video_id,max_requests=1):
    import front_comments
    return _bound_plan(private_project(root),digest,'comments',lambda:front_comments.plan(root,config,video_id,max_requests),'FRONT/COMMENTS_PLAN.json')
