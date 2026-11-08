"""Bounded official YouTube comment pages using the existing research transport."""
from front_common import *
from datetime import UTC, datetime, timedelta
import uuid

PLAN = 'FRONT/COMMENTS_PLAN.json'
ATTEMPTS = 'FRONT/COMMENT_ATTEMPTS.json'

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

def run(root, confirm, session=None):
 import runlog
 from front_safety import require_consent
 root=Path(root).absolute();c=project(root);doc=load(safe(root,PLAN));body={k:v for k,v in doc.items() if k!='consent_sha256'}
 if doc.get('schema')=='timeledger.comments-plan.v2':
  return _run_paged(root,c,doc,confirm,session)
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
  require(confirm in msg and re.search(r'(?:تأیید|تایید|approve)',msg,re.I) and re.search(r'(?<![\w۰-۹])(?:1|۱|یک|one)(?![\w۰-۹])',msg,re.I) and not re.search(r'(?:عدم|نمی|نمیکنم|مخالف|رد|\bnot\b|\bno\b)',msg,re.I),'Actual owner approval must explicitly include the plan hash and one request; never infer acceptance')
  require(grant['quota_units']>=doc['quota_units']>0,'Owner quota grant does not cover the comment request')
  gh=sha(encode(grant));path=safe(root,ATTEMPTS,False);history=load(path) if path.exists() else {'schema':'timeledger.comment-attempts.v1','attempts':[]}
  require(history.get('schema')=='timeledger.comment-attempts.v1' and isinstance(history.get('attempts'),list),'Invalid comment attempt history')
  require(not any(x.get('plan_sha256')==confirm or x.get('grant_sha256')==gh for x in history['attempts']),'Plan or grant already used; never auto-retry')
  rounds=safe(root,'FRONT/RESEARCH_ROUNDS.json',False)
  if rounds.exists():require(not any(x.get('grant_sha256')==gh for x in load(rounds).get('rounds',[])),'Research grant already used')
  history['attempts'].append({'plan_sha256':confirm,'grant_sha256':gh,'status':'IN_PROGRESS','request_count':1})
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

def _run_paged(root,c,doc,confirm,session):
 """Collect individual pages under a single plan-bound cap, never retrying."""
 from collections import deque
 import runlog
 from front_safety import require_consent
 body={k:v for k,v in doc.items() if k!='consent_sha256'}
 require(sha(encode(body))==confirm==doc.get('consent_sha256'),'Exact unchanged comment plan hash required')
 require(doc['project_id']==c['authorization_origin']['project_id'] and type(doc['request_cap']) is int and 2<=doc['request_cap']<=50 and doc['retries']==0,'Comment plan scope mismatch')
 cfg,rel,ch,tool_hash,dbpath,exports=_config(root,safe(root,doc['config']))
 from yt_outlier.quota import endpoint_cost
 costs={'commentThreads.list':endpoint_cost(cfg,'commentThreads.list'),'comments.list':endpoint_cost(cfg,'comments.list')}
 require((rel,ch,tool_hash,dbpath,exports,cfg['api_profile'],costs,doc['request_cap']*max(costs.values()))==(doc['config'],doc['config_sha256'],doc['tool_sha256'],doc['database'],doc['export_directory'],doc['api_profile'],doc['endpoint_costs'],doc['quota_units']),'Comment configuration changed; make a new plan')
 require(doc['endpoints']==['commentThreads.list','comments.list'] and re.fullmatch(r'[A-Za-z0-9_-]{11}',doc['video_id']),'Comment endpoints or video changed')
 require(doc['thread_params']=={'part':'snippet','videoId':doc['video_id'],'maxResults':100,'order':'relevance','textFormat':'plainText'} and doc['reply_params']=={'part':'snippet','maxResults':100,'textFormat':'plainText'},'Comment parameters changed')
 require(doc['retention_days']==30 and doc['output']==exports+'/comment_check_'+doc['nonce'],'Comment output scope changed')
 output=safe(root,doc['output'],False);require(not output.exists(),'Output exists; do not repeat a collection')
 with runlog.project_lock(root):
  grant=require_consent(root);msg=grant.get('owner_message','')
  count=str(doc['request_cap']);persian=count.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
  require(confirm in msg and re.search(r'(?:تأیید|تایید|approve)',msg,re.I) and (re.search(r'(?<![\w۰-۹])(?:'+count+'|'+persian+r')(?![\w۰-۹])',msg) or (count=='50' and 'پنجاه' in msg)) and not re.search(r'(?:عدم|نمی|نمیکنم|مخالف|رد|\bnot\b|\bno\b)',msg,re.I),'Actual owner approval must explicitly include the plan hash and request cap; never infer acceptance')
  require(grant['quota_units']>=doc['quota_units']>0,'Owner quota grant does not cover the comment request cap')
  gh=sha(encode(grant));path=safe(root,ATTEMPTS,False);history=load(path) if path.exists() else {'schema':'timeledger.comment-attempts.v1','attempts':[]}
  require(history.get('schema')=='timeledger.comment-attempts.v1' and isinstance(history.get('attempts'),list),'Invalid comment attempt history')
  require(not any(x.get('plan_sha256')==confirm or x.get('grant_sha256')==gh for x in history['attempts']),'Plan or grant already used; never auto-retry')
  rounds=safe(root,'FRONT/RESEARCH_ROUNDS.json',False)
  if rounds.exists():require(not any(x.get('grant_sha256')==gh for x in load(rounds).get('rounds',[])),'Research grant already used')
  history['attempts'].append({'plan_sha256':confirm,'grant_sha256':gh,'status':'IN_PROGRESS','request_cap':doc['request_cap']})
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
   while pending and api.stats['api_requests']<doc['request_cap']:
    endpoint,params=pending.popleft()
    key=(endpoint,params.get('parentId'),params.get('pageToken'))
    require(key not in seen,'Repeated page token; stop without retry');seen.add(key)
    prior=api.stats['api_requests']
    try:data=api.request(endpoint,params,use_cache=False)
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
   reason='request_cap' if pending else 'last_page'
  except Exception as exc:
   failure=exc
  with db.connect() as con:
   receipts=con.execute('SELECT endpoint,http_status,observed_at FROM provider_http_status WHERE id>? AND api_profile=? ORDER BY id',(before,cfg['api_profile'])).fetchall()
  require(len(receipts)<=api.stats['api_requests']<=doc['request_cap'],'Unexpected recorded comment request count')
  observed=datetime.fromisoformat(receipts[0]['observed_at']) if receipts else datetime.now(UTC)
  raw=encode({'pages':pages})
  manifest={'schema':'timeledger.comments-evidence.v2','origin':'native_collection','source_method':'YouTube Data API v3 commentThreads.list and comments.list',
    'video_id':doc['video_id'],'request_count':api.stats['api_requests'],'request_cap':doc['request_cap'],'quota_units':spent,
    'http_statuses':[r['http_status'] for r in receipts],'observed_at':observed.isoformat(),'expires_at':(observed+timedelta(days=30)).isoformat(),
    'retention_days':30,'response_sha256':sha(raw),'plan_sha256':confirm,'grant_sha256':gh,'stop_reason':reason,
    'comment_count':sum(len(p['response'].get('items',[])) for p in pages if isinstance(p['response'].get('items'),list)),
    'sample':'bounded pages; replies prioritized per thread; not a complete census'}
  if failure:manifest['error']=redact_secrets(str(failure))
  publish_dir(output,{'comments.json':raw,'manifest.json':encode(manifest)})
 finally:db.release_lock()
 with runlog.project_lock(root):
  history=load(safe(root,ATTEMPTS));entry=next(x for x in history['attempts'] if x['plan_sha256']==confirm)
  entry.update(status='FAILED' if failure else 'COMPLETE',output=doc['output'],response_sha256=manifest['response_sha256']);atomic(safe(root,ATTEMPTS),encode(history))
 if failure:raise failure
 return {'status':'COLLECTED' if manifest['comment_count'] else 'NO_COMMENT_EVIDENCE','output':doc['output'],'manifest':manifest}
