"""Bounded official YouTube comment pages using the existing research transport."""
from front_common import *
from datetime import UTC, datetime, timedelta
import uuid

PLAN = 'FRONT/COMMENTS_PLAN.json'
ATTEMPTS = 'FRONT/COMMENT_ATTEMPTS.json'
MANIFEST = 'FRONT/COMMENTS_MANIFEST.json'


def legacy_consent_sentence(digest, count):
 """One accepted example, not a grant; the existing verifier permits variants."""
 require(isinstance(digest,str) and re.fullmatch(r'[0-9a-f]{64}',digest),'Invalid comment plan hash')
 if count is None:return 'I approve comment manifest '+digest+'.'
 require(type(count) is int and 1<=count<=50,'Invalid comment request cap')
 return 'I approve comment plan '+digest+' for '+str(count)+' request(s).'

def accepts_legacy_approval(msg, digest, count):
 if digest not in msg or not re.search(r'(?:تأیید|تایید|approve)',msg,re.I) or re.search(r'(?:عدم|نمی|نمیکنم|مخالف|رد|\bnot\b|\bno\b)',msg,re.I):return False
 if count is None:return True
 if count==1:return bool(re.search(r'(?<![\w۰-۹])(?:1|۱|یک|one)(?![\w۰-۹])',msg,re.I))
 value=str(count);persian=value.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
 return bool(re.search(r'(?<![\w۰-۹])(?:'+value+'|'+persian+r')(?![\w۰-۹])',msg) or (value=='50' and 'پنجاه' in msg))

def _location(root, name):
 root=Path(root).absolute();p=Path(name);p=p if p.is_absolute() else root/p
 p=p.absolute();require(p.is_relative_to(root),'Research paths must be inside project')
 rel=p.relative_to(root).as_posix();safe(root,rel,False);return rel

def _config(root, config):
 from front_research import tool
 dest,digest=tool()
 from yt_outlier.config import load_config
 path=Path(config).absolute();root=Path(root).absolute()
 require(path.is_relative_to(root),'Keep config inside project')
 rel=path.relative_to(root).as_posix();raw=safe(root,rel).read_bytes();cfg=load_config(path)
 require(cfg['runtime']['max_retries']==0,'Set runtime.max_retries to 0 before planning')
 require(not cfg['language']['enable_caption_language'],'Caption acquisition must be disabled')
 db=_location(root,cfg['database_path']);exports=_location(root,cfg['export']['directory'])
 return cfg,rel,sha(raw),digest,db,exports

def plan(root, config, video_id, max_requests=1):
 c=project(root)
 require(re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id) is not None,'An exact YouTube video ID is required')
 require(type(max_requests) is int and 1<=max_requests<=50,'Comment request cap must be 1–50')
 cfg,rel,ch,tool_hash,db,exports=_config(root,config)
 research=load(safe(root,'FRONT/RESEARCH_PLAN.json'))
 require(research.get('schema')=='timeledger.research-plan.v1' and (research.get('config'),research.get('config_sha256'),research.get('tool_sha256'))==(rel,ch,tool_hash),'Use the currently planned native research config and quota database')
 from yt_outlier.quota import endpoint_cost
 cost=endpoint_cost(cfg,'commentThreads.list')
 nonce=uuid.uuid4().hex
 if max_requests>1:
  reply_cost=endpoint_cost(cfg,'comments.list')
  doc={'schema':'timeledger.comments-plan.v2','project_id':c['authorization_origin']['project_id'],
       'config':rel,'config_sha256':ch,'tool_sha256':tool_hash,'database':db,'export_directory':exports,
       'api_profile':cfg['api_profile'],'video_id':video_id,'endpoints':['commentThreads.list','comments.list'],
       'thread_params':{'part':'snippet','videoId':video_id,'maxResults':100,'order':'relevance','textFormat':'plainText'},
       'reply_params':{'part':'snippet','maxResults':100,'textFormat':'plainText'},
       'request_cap':max_requests,'quota_units':max_requests*max(cost,reply_cost),
       'endpoint_costs':{'commentThreads.list':cost,'comments.list':reply_cost},
       'retries':0,'nonce':nonce,'output':exports+'/comment_check_'+nonce,'retention_days':30,
       'scope':'official YouTube Data API v3; free tier only; thread and reply pages; stop at last page, request cap, or first error'}
  doc['consent_sha256']=sha(encode(doc));atomic(safe(root,PLAN,False),encode(doc));return doc
 doc={'schema':'timeledger.comments-plan.v1','project_id':c['authorization_origin']['project_id'],
      'config':rel,'config_sha256':ch,'tool_sha256':tool_hash,'database':db,'export_directory':exports,
      'api_profile':cfg['api_profile'],'video_id':video_id,'endpoint':'commentThreads.list',
      'params':{'part':'snippet','videoId':video_id,'maxResults':100,'order':'relevance','textFormat':'plainText'},
      'request_count':1,'quota_units':cost,'retries':0,'nonce':nonce,
      'output':exports+'/comment_check_'+nonce,'retention_days':30,
      'scope':'one first page, no replies or pagination; official YouTube Data API v3; free tier only'}
 doc['consent_sha256']=sha(encode(doc));atomic(safe(root,PLAN,False),encode(doc));return doc

def _paged_scope(root,c,doc,context=None):
 require(doc.get('schema')=='timeledger.comments-plan.v2' and sha(encode({k:v for k,v in doc.items() if k!='consent_sha256'}))==doc.get('consent_sha256'),'Invalid paged plan hash')
 require(doc['project_id']==c['authorization_origin']['project_id'] and type(doc['request_cap']) is int and 2<=doc['request_cap']<=50 and doc['retries']==0,'Comment plan scope mismatch')
 cfg,rel,ch,tool_hash,dbpath,exports=context or _config(root,safe(root,doc['config']))
 from yt_outlier.quota import endpoint_cost
 costs={'commentThreads.list':endpoint_cost(cfg,'commentThreads.list'),'comments.list':endpoint_cost(cfg,'comments.list')}
 require((rel,ch,tool_hash,dbpath,exports,cfg['api_profile'],costs,doc['request_cap']*max(costs.values()))==(doc['config'],doc['config_sha256'],doc['tool_sha256'],doc['database'],doc['export_directory'],doc['api_profile'],doc['endpoint_costs'],doc['quota_units']),'Comment configuration changed; make a new plan')
 require(doc['endpoints']==['commentThreads.list','comments.list'] and re.fullmatch(r'[A-Za-z0-9_-]{11}',doc['video_id']),'Comment endpoints or video changed')
 require(doc['thread_params']=={'part':'snippet','videoId':doc['video_id'],'maxResults':100,'order':'relevance','textFormat':'plainText'} and doc['reply_params']=={'part':'snippet','maxResults':100,'textFormat':'plainText'},'Comment parameters changed')
 require(doc['retention_days']==30 and doc['output']==exports+'/comment_check_'+doc['nonce'],'Comment output scope changed')
 return cfg,rel,ch,tool_hash,dbpath,exports,costs

def manifest(root,index,total_requests):
 """Create an offline, epoch-bound manifest of exact saved v2 plans."""
 root=Path(root).absolute();c=project(root);index=Path(index).absolute()
 require(index.is_relative_to(root),'Keep manifest index inside the project')
 rows=load(safe(root,index.relative_to(root).as_posix()))
 require(isinstance(rows,list) and 1<=len(rows)<=100,'Manifest needs 1–100 plan snapshots')
 plans=[];seen_video=set();seen_plan=set();seen_path=set();seen_output=set();context=None;costs=None
 for row in rows:
  require(isinstance(row,dict) and isinstance(row.get('path'),str),'Invalid manifest index entry')
  path=row['path'];raw=safe(root,path).read_bytes();doc=decode(raw)
  require(sha(raw)==row.get('plan_file_sha256') and doc.get('consent_sha256')==row.get('plan_hash') and doc.get('video_id')==row.get('video_id'),'Manifest snapshot index mismatch')
  scope=_paged_scope(root,c,doc,context);context=scope[:6];costs=scope[6]
  require(doc['video_id'] not in seen_video and doc['consent_sha256'] not in seen_plan and path not in seen_path and doc['output'] not in seen_output,'Duplicate manifest plan, video, path or output')
  require(not safe(root,doc['output'],False).exists(),'Manifest output already exists')
  seen_video.add(doc['video_id']);seen_plan.add(doc['consent_sha256']);seen_path.add(path);seen_output.add(doc['output'])
  plans.append({'video_id':doc['video_id'],'plan_sha256':doc['consent_sha256'],'plan_file_sha256':sha(raw),'path':path,'request_cap':doc['request_cap']})
 attempts=safe(root,ATTEMPTS,False)
 if attempts.exists():require(not any(x.get('plan_sha256') in seen_plan for x in load(attempts).get('attempts',[])),'Manifest includes an already attempted plan')
 require(type(total_requests) is int and 1<=total_requests<=sum(x['request_cap'] for x in plans),'Invalid manifest total request cap')
 cfg,rel,ch,tool_hash,dbpath,exports=context
 research=load(safe(root,'FRONT/RESEARCH_PLAN.json'))
 require(research.get('schema')=='timeledger.research-plan.v1' and (research.get('config'),research.get('config_sha256'),research.get('tool_sha256'))==(rel,ch,tool_hash),'Use the currently planned native research config and quota database')
 epoch=sha(safe(root,'.front-runtime/EPOCH.json').read_bytes())
 doc={'schema':'timeledger.comments-consent-manifest.v1','project_id':c['authorization_origin']['project_id'],'epoch_sha256':epoch,'route_sha256':sha(Path(__file__).read_bytes()),'config':rel,'config_sha256':ch,'tool_sha256':tool_hash,'database':dbpath,'api_profile':cfg['api_profile'],'endpoint_costs':costs,'plans':plans,'total_request_cap':total_requests,'quota_units':total_requests*max(costs.values()),'scope':'official free-tier comment thread and reply pages only; stop all on first error; no retries'}
 raw=encode(doc);atomic(safe(root,MANIFEST,False),raw)
 return {'manifest_sha256':sha(raw),'manifest_path':MANIFEST,'plan_count':len(plans),'total_request_cap':total_requests,'quota_units':doc['quota_units'],'plans':plans}

def _manifest_scope(root,c,expected,active):
 raw=safe(root,MANIFEST).read_bytes();require(sha(raw)==expected,'Exact unchanged manifest hash required');m=decode(raw)
 require(m.get('schema')=='timeledger.comments-consent-manifest.v1' and m.get('project_id')==c['authorization_origin']['project_id'],'Manifest project mismatch')
 require(m.get('epoch_sha256')==sha(safe(root,'.front-runtime/EPOCH.json').read_bytes()),'Manifest epoch changed; make a fresh manifest')
 require(m.get('route_sha256')==sha(Path(__file__).read_bytes()),'Manifest comment route changed; make a fresh manifest')
 plans=m.get('plans');require(isinstance(plans,list) and 1<=len(plans)<=100,'Invalid manifest plans')
 seen_video=set();seen_plan=set();seen_path=set();seen_output=set();context=None;costs=None;matched=None
 for entry in plans:
  require(isinstance(entry,dict) and set(entry)=={'video_id','plan_sha256','plan_file_sha256','path','request_cap'},'Invalid manifest entry')
  snapshot=safe(root,entry['path']).read_bytes();require(sha(snapshot)==entry['plan_file_sha256'],'Manifest plan snapshot changed')
  doc=decode(snapshot);scope=_paged_scope(root,c,doc,context);context=scope[:6];costs=scope[6]
  require((doc['video_id'],doc['consent_sha256'],doc['request_cap'])==(entry['video_id'],entry['plan_sha256'],entry['request_cap']),'Manifest plan entry changed')
  require(doc['video_id'] not in seen_video and doc['consent_sha256'] not in seen_plan and entry['path'] not in seen_path and doc['output'] not in seen_output,'Duplicate manifest plan, video, path or output')
  seen_video.add(doc['video_id']);seen_plan.add(doc['consent_sha256']);seen_path.add(entry['path']);seen_output.add(doc['output'])
  if doc['consent_sha256']==active.get('consent_sha256'):
   require(snapshot==safe(root,PLAN).read_bytes(),'Active manifest plan snapshot changed');matched=entry
 require(matched is not None,'Active plan is not listed in manifest')
 cfg,rel,ch,tool_hash,dbpath,exports=context
 require((m['config'],m['config_sha256'],m['tool_sha256'],m['database'],m['api_profile'],m['endpoint_costs'])==(rel,ch,tool_hash,dbpath,cfg['api_profile'],costs),'Manifest configuration changed')
 total=m.get('total_request_cap');require(type(total) is int and 1<=total<=sum(x['request_cap'] for x in plans) and m.get('quota_units')==total*max(costs.values()),'Invalid manifest total cap')
 return m

def run(root, confirm, session=None, manifest_hash=None, topic_receipt=None):
 import runlog
 from front_safety import require_consent
 root=Path(root).absolute();c=project(root);doc=load(safe(root,PLAN));body={k:v for k,v in doc.items() if k!='consent_sha256'}
 from v31_topic import uses_v31
 v31=uses_v31(root)
 if v31:
  require(bool(topic_receipt),'--topic-receipt required for v3.1 comment execution')
  require(manifest_hash is None,'V3.1 comments use individually topic-bound plans')
  from v31_topic import require_bound_run
  require_bound_run(root,topic_receipt,'comments')
 if doc.get('schema')=='timeledger.comments-plan.v2':
  return _run_paged(root,c,doc,confirm,session,manifest_hash,topic_receipt)
 require(manifest_hash is None,'Manifest approval applies only to paged plans')
 require(doc.get('schema')=='timeledger.comments-plan.v1' and sha(encode(body))==confirm==doc.get('consent_sha256'),'Exact unchanged comment plan hash required')
 require(doc['project_id']==c['authorization_origin']['project_id'] and doc['request_count']==1 and doc['retries']==0,'Comment plan scope mismatch')
 cfg,rel,ch,tool_hash,dbpath,exports=_config(root,safe(root,doc['config']))
 from yt_outlier.quota import endpoint_cost
 require((rel,ch,tool_hash,dbpath,exports,cfg['api_profile'],endpoint_cost(cfg,'commentThreads.list'))==(doc['config'],doc['config_sha256'],doc['tool_sha256'],doc['database'],doc['export_directory'],doc['api_profile'],doc['quota_units']),'Comment configuration changed; make a new plan')
 require(doc['params']=={'part':'snippet','videoId':doc['video_id'],'maxResults':100,'order':'relevance','textFormat':'plainText'} and re.fullmatch(r'[A-Za-z0-9_-]{11}',doc['video_id']),'Comment parameters changed')
 require(doc['retention_days']==30 and doc['output']==exports+'/comment_check_'+doc['nonce'],'Comment output scope changed')
 output=safe(root,doc['output'],False);require(not output.exists(),'Output exists; do not repeat a collection')
 with runlog.project_lock(root):
  grant=require_consent(root)
  msg=grant.get('owner_message','')
  if v31:
   require_bound_run(root,topic_receipt,'comments')
   from v31_quota import check_caps
   check_caps(cfg);require(doc['quota_units']>0,'Invalid comment quota reservation')
   gh=sha(encode(grant))
  else:
   require(accepts_legacy_approval(msg,confirm,1),'Actual owner approval must explicitly include the plan hash and one request; never infer acceptance')
   require(grant['quota_units']>=doc['quota_units']>0,'Owner quota grant does not cover the comment request')
   gh=sha(encode(grant))
  path=safe(root,ATTEMPTS,False);history=load(path) if path.exists() else {'schema':'timeledger.comment-attempts.v1','attempts':[]}
  require(history.get('schema')=='timeledger.comment-attempts.v1' and isinstance(history.get('attempts'),list),'Invalid comment attempt history')
  require(not any(x.get('plan_sha256')==confirm or (not v31 and x.get('grant_sha256')==gh) for x in history['attempts']),'Plan or grant already used; never auto-retry')
  rounds=safe(root,'FRONT/RESEARCH_ROUNDS.json',False)
  if rounds.exists() and not v31:require(not any(x.get('grant_sha256')==gh for x in load(rounds).get('rounds',[])),'Research grant already used')
  if v31:require(not any(x.get('topic_receipt_sha256')==topic_receipt and x.get('video_id')==doc['video_id'] and x.get('status')!='COMPLETE' for x in history['attempts']),'Previous comment attempt failed or is incomplete; no automatic retry')
  history['attempts'].append({'plan_sha256':confirm,'grant_sha256':gh,'status':'IN_PROGRESS','request_count':1,**({'topic_receipt_sha256':topic_receipt,'video_id':doc['video_id']} if v31 else {})})
  atomic(path,encode(history))
 from dotenv import load_dotenv
 load_dotenv(safe(root,doc['config']).parent/'.env',override=False)
 from yt_outlier.db import Database
 from yt_outlier.api import YouTubeAPI
 db=Database(str(safe(root,dbpath,False)));db.init()
 db.acquire_lock(cfg['api_profile'],None,int(cfg['storage']['stale_lock_minutes']))
 try:
  api=YouTubeAPI(db,cfg,session)
  with db.connect() as con:before=con.execute('SELECT COALESCE(MAX(id),0) FROM provider_http_status').fetchone()[0]
  if v31:
   require_bound_run(root,topic_receipt,'comments')
   cfg2,rel2,ch2,tool2,db2,exp2=_config(root,safe(root,doc['config']))
   require((rel2,ch2,tool2,db2,exp2,cfg2['api_profile'],endpoint_cost(cfg2,'commentThreads.list'))==(doc['config'],doc['config_sha256'],doc['tool_sha256'],doc['database'],doc['export_directory'],doc['api_profile'],doc['quota_units']),'Comment configuration changed before provider request')
  data=api.request('commentThreads',doc['params'],use_cache=False)
  with db.connect() as con:
   receipt=con.execute('SELECT http_status,observed_at FROM provider_http_status WHERE id>? AND api_profile=? AND endpoint=? ORDER BY id', (before,cfg['api_profile'],'commentThreads.list')).fetchall()
  require(len(receipt)==1 and api.stats['api_requests']==1,'Expected exactly one recorded response')
  require(isinstance(data,dict) and isinstance(data.get('items'),list),'Comment response lacks an items list; not evidence')
  observed=datetime.fromisoformat(receipt[0]['observed_at']);raw=encode(data)
  manifest={'schema':'timeledger.comments-evidence.v1','origin':'native_collection','source_method':'YouTube Data API v3 commentThreads.list',
    'video_id':doc['video_id'],'request_count':1,'quota_units':doc['quota_units'],'http_status':receipt[0]['http_status'],
    'observed_at':observed.isoformat(),'expires_at':(observed+timedelta(days=30)).isoformat(),
    'retention_days':30,'response_sha256':sha(raw),'plan_sha256':confirm,'grant_sha256':gh,
    'sample':'first relevance-ordered page, top-level comments only; not a complete census',
    'next_page_available':bool(data.get('nextPageToken')),'replies_collected':False,'comment_count':len(data['items'])}
  publish_dir(output,{'comments.json':raw,'manifest.json':encode(manifest)})
 finally:db.release_lock()
 with runlog.project_lock(root):
  history=load(safe(root,ATTEMPTS));entry=next(x for x in history['attempts'] if x['plan_sha256']==confirm)
  entry.update(status='COMPLETE',output=doc['output'],response_sha256=manifest['response_sha256']);atomic(safe(root,ATTEMPTS),encode(history))
 return {'status':'COLLECTED' if manifest['comment_count'] else 'NO_COMMENT_EVIDENCE','output':doc['output'],'manifest':manifest}

def _run_paged(root,c,doc,confirm,session,manifest_hash,topic_receipt=None):
 """Collect individual pages under a single plan-bound cap, never retrying."""
 from collections import deque
 import runlog
 from front_safety import require_consent
 body={k:v for k,v in doc.items() if k!='consent_sha256'}
 require(sha(encode(body))==confirm==doc.get('consent_sha256'),'Exact unchanged comment plan hash required')
 cfg,rel,ch,tool_hash,dbpath,exports,costs=_paged_scope(root,c,doc)
 output=safe(root,doc['output'],False);require(not output.exists(),'Output exists; do not repeat a collection')
 with runlog.project_lock(root):
  from v31_topic import uses_v31
  grant=require_consent(root);msg=grant.get('owner_message','');v31=uses_v31(root)
  if v31:
   from v31_topic import require_bound_run
   from v31_quota import check_caps
   require_bound_run(root,topic_receipt,'comments');check_caps(cfg)
  gh=sha(encode(grant));path=safe(root,ATTEMPTS,False);history=load(path) if path.exists() else {'schema':'timeledger.comment-attempts.v1','attempts':[]}
  require(history.get('schema')=='timeledger.comment-attempts.v1' and isinstance(history.get('attempts'),list),'Invalid comment attempt history')
  require(not any(x.get('plan_sha256')==confirm for x in history['attempts']),'Plan already used; never auto-retry')
  allowed=doc['request_cap']
  if v31:
   require(doc['quota_units']>0,'Invalid comment quota reservation')
   require(not any(x.get('topic_receipt_sha256')==topic_receipt and x.get('video_id')==doc['video_id'] and x.get('status')!='COMPLETE' for x in history['attempts']),'Previous comment attempt failed or is incomplete; no automatic retry')
  elif manifest_hash is None:
   require(accepts_legacy_approval(msg,confirm,doc['request_cap']),'Actual owner approval must explicitly include the plan hash and request cap; never infer acceptance')
   require(grant['quota_units']>=doc['quota_units']>0,'Owner quota grant does not cover the comment request cap')
   require(not any(x.get('grant_sha256')==gh for x in history['attempts']),'Grant already used; never auto-retry')
  else:
   m=_manifest_scope(root,c,manifest_hash,doc)
   require(accepts_legacy_approval(msg,manifest_hash,None),'Actual owner manifest approval must include its exact hash')
   require(grant['quota_units']>=m['quota_units']>0,'Owner grant does not cover manifest quota')
   previous=[x for x in history['attempts'] if x.get('manifest_sha256')==manifest_hash]
   require(all(x.get('status')=='COMPLETE' for x in previous),'Manifest has failed or incomplete attempt; stop')
   require(not any(x.get('grant_sha256')==gh and x.get('manifest_sha256')!=manifest_hash for x in history['attempts']),'Grant already used outside this manifest')
   require(all(type(x.get('request_count')) is int and 0<=x['request_count']<=x['request_cap'] for x in previous),'Invalid manifest request accounting')
   remaining=m['total_request_cap']-sum(x['request_count'] for x in previous)
   require(remaining>0,'Manifest total request cap reached');allowed=min(doc['request_cap'],remaining)
  rounds=safe(root,'FRONT/RESEARCH_ROUNDS.json',False)
  if rounds.exists() and not v31:require(not any(x.get('grant_sha256')==gh for x in load(rounds).get('rounds',[])),'Research grant already used')
  history['attempts'].append({'plan_sha256':confirm,'grant_sha256':gh,'status':'IN_PROGRESS','request_cap':doc['request_cap'],'manifest_sha256':manifest_hash,'effective_request_cap':allowed,**({'topic_receipt_sha256':topic_receipt,'video_id':doc['video_id']} if v31 else {})})
  atomic(path,encode(history))
 from dotenv import load_dotenv
 load_dotenv(safe(root,doc['config']).parent/'.env',override=False)
 from yt_outlier.db import Database
 from yt_outlier.api import YouTubeAPI, redact_secrets
 db=Database(str(safe(root,dbpath,False)));db.init();db.acquire_lock(cfg['api_profile'],None,int(cfg['storage']['stale_lock_minutes']))
 pages=[];spent=0;reason='error';failure=None
 try:
  api=YouTubeAPI(db,cfg,session)
  with db.connect() as con:before=con.execute('SELECT COALESCE(MAX(id),0) FROM provider_http_status').fetchone()[0]
  pending=deque([('commentThreads',dict(doc['thread_params']))]);seen=set()
  try:
   while pending and api.stats['api_requests']<allowed:
    endpoint,params=pending.popleft()
    key=(endpoint,params.get('parentId'),params.get('pageToken'))
    require(key not in seen,'Repeated page token; stop without retry');seen.add(key)
    prior=api.stats['api_requests']
    try:
     if v31:require_bound_run(root,topic_receipt,'comments');_paged_scope(root,c,doc)
     data=api.request(endpoint,params,use_cache=False)
    finally:spent+=(api.stats['api_requests']-prior)*costs[endpoint+'.list']
    pages.append({'endpoint':endpoint+'.list','params':params,'response':data})
    require(isinstance(data,dict) and isinstance(data.get('items'),list),'Comment response lacks an items list; not evidence')
    next_token=data.get('nextPageToken');require(next_token is None or (isinstance(next_token,str) and next_token),'Invalid next page token')
    if endpoint=='commentThreads':
     additions=[]
     for item in data['items']:
      require(isinstance(item,dict) and isinstance(item.get('snippet'),dict),'Comment thread lacks snippet')
      snippet=item['snippet'];n=snippet.get('totalReplyCount')
      require(type(n) is int and n>=0,'Comment thread lacks valid reply count')
      if n:
       parent=snippet.get('topLevelComment',{}).get('id')
       require(isinstance(parent,str) and parent,'Comment thread lacks top-level comment ID')
       additions.append(('comments',{**doc['reply_params'],'parentId':parent}))
     if next_token:additions.append(('commentThreads',{**doc['thread_params'],'pageToken':next_token}))
     pending.extendleft(reversed(additions))
    elif next_token:
     pending.appendleft(('comments',{**params,'pageToken':next_token}))
   reason=('manifest_cap' if allowed<doc['request_cap'] else 'request_cap') if pending else 'last_page'
  except Exception as exc:
   failure=exc
  with db.connect() as con:
   receipts=con.execute('SELECT endpoint,http_status,observed_at FROM provider_http_status WHERE id>? AND api_profile=? ORDER BY id',(before,cfg['api_profile'])).fetchall()
  require(len(receipts)<=api.stats['api_requests']<=allowed,'Unexpected recorded comment request count')
  observed=datetime.fromisoformat(receipts[0]['observed_at']) if receipts else datetime.now(UTC)
  raw=encode({'pages':pages})
  manifest={'schema':'timeledger.comments-evidence.v2','origin':'native_collection','source_method':'YouTube Data API v3 commentThreads.list and comments.list',
    'video_id':doc['video_id'],'request_count':api.stats['api_requests'],'request_cap':doc['request_cap'],'quota_units':spent,
    'http_statuses':[r['http_status'] for r in receipts],'observed_at':observed.isoformat(),'expires_at':(observed+timedelta(days=30)).isoformat(),
    'retention_days':30,'response_sha256':sha(raw),'plan_sha256':confirm,'grant_sha256':gh,'stop_reason':reason,
    'comment_count':sum(len(p['response'].get('items',[])) for p in pages if isinstance(p['response'].get('items'),list)),
    'sample':'bounded pages; replies prioritized per thread; not a complete census','consent_manifest_sha256':manifest_hash}
  if failure:manifest['error']=redact_secrets(str(failure))
  publish_dir(output,{'comments.json':raw,'manifest.json':encode(manifest)})
 finally:db.release_lock()
 with runlog.project_lock(root):
  history=load(safe(root,ATTEMPTS));entry=next(x for x in history['attempts'] if x['plan_sha256']==confirm)
  entry.update(status='FAILED' if failure else 'COMPLETE',output=doc['output'],response_sha256=manifest['response_sha256'],request_count=manifest['request_count'],quota_units=manifest['quota_units']);atomic(safe(root,ATTEMPTS),encode(history))
 if failure:raise failure
 return {'status':'COLLECTED' if manifest['comment_count'] else 'NO_COMMENT_EVIDENCE','output':doc['output'],'manifest':manifest}
