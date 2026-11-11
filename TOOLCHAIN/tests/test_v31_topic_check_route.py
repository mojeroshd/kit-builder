"""Receipt-bound topic-check: synthetic fixtures only, no provider calls."""
import sys,unittest,runpy
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import test_v31_gate_receipts as G

class TopicCheckRoute(unittest.TestCase):
 setUp=G.TopicPlanning.setUp
 accepted=G.TopicPlanning.accepted
 def inputs(self):
  import yaml
  cfg=self.f.research_config();d=yaml.safe_load(cfg.read_text());d['runtime']['max_retries']=0;d['language']['enable_caption_language']=False;cfg.write_text(yaml.safe_dump(d))
  topics=self.root/'topics.csv';topics.write_text('topic,query,match\nSynthetic,Synthetic topic,Synthetic\n')
  return cfg,topics,self.root/'topic-evidence'
 def test_plan_bound_to_receipt_inputs_epoch_and_no_network(self):
  import v31_topic_check as T
  r=self.accepted();cfg,topics,out=self.inputs()
  with patch('subprocess.run',side_effect=AssertionError('Network or subprocess forbidden')):
   p=T.plan(self.root,r['receipt_sha256'],cfg,topics,out)
  self.assertEqual(p['network_calls'],0);self.assertEqual(p['estimate']['search_calls'],3)
  import front_cli as CLI
  args=CLI.parser().parse_args(['research','v31-topic-check-plan',str(self.root),'--config',str(cfg),'--topics',str(topics),'--output',str(out),'--topic-receipt',r['receipt_sha256']])
  cli=CLI.dispatch(args);self.assertEqual(cli['plan_sha256'],p['plan_sha256']);self.assertEqual(cli['checkpoint']['stage'],'research')
  for target in (topics,cfg,self.root/'.front-runtime/EPOCH.json'):
   raw=target.read_bytes();target.write_bytes(raw+b' ')
   try:
    with self.subTest(target=target.name),self.assertRaises((ValueError,OSError)):T.require_plan(self.root,r['receipt_sha256'],p['plan_sha256'])
   finally:target.write_bytes(raw)
 def test_unbound_and_caption_or_retry_refused(self):
  import v31_topic_check as T, yaml
  r=self.accepted();cfg,topics,out=self.inputs()
  with self.assertRaises((ValueError,OSError)):T.require_plan(self.root,r['receipt_sha256'],'0'*64)
  for key in ('retries','captions','caps','estimate'):
   raw=cfg.read_bytes();d=yaml.safe_load(raw)
   if key=='retries':d['runtime']['max_retries']=1
   elif key=='captions':d['language']['enable_caption_language']=True
   elif key=='caps':d['quota']['search_daily_limit']=101
   else:d['quota']['search_daily_limit']=6
   cfg.write_text(yaml.safe_dump(d))
   try:
    with self.subTest(key=key),self.assertRaises(ValueError):T.plan(self.root,r['receipt_sha256'],cfg,topics,out)
   finally:cfg.write_bytes(raw)
 def test_dispatch_rechecks_and_refuses_unrelated_endpoints(self):
  import v31_topic_check as T,front_research as R
  from front_common import sha,encode
  r=self.accepted();cfg,topics,out=self.inputs();p=T.plan(self.root,r['receipt_sha256'],cfg,topics,out);calls=[]
  from yt_outlier.api import YouTubeAPI
  def native(*a,**kw):calls.append(a[1]);return {}
  def execute(*a,**kw):
   YouTubeAPI.request(None,'search',{})
   for endpoint in ('comments','commentThreads','captions','playlistItems'):
    with self.assertRaises(ValueError):YouTubeAPI.request(None,endpoint,{})
   topics.write_bytes(topics.read_bytes()+b' ')
   with self.assertRaises(ValueError):YouTubeAPI.request(None,'videos',{})
  launcher=ROOT/'SYSTEM/scripts/python/v31_research_dispatch.py'
  with patch.object(YouTubeAPI,'request',side_effect=native),patch.object(runpy,'run_module',side_effect=execute),patch.object(sys,'argv',[str(launcher),str(self.root),'--topic-check',r['receipt_sha256'],p['plan_sha256']]):
   runpy.run_path(str(launcher),run_name='__test__')
  self.assertEqual(calls,['search'])
 def test_one_dispatch_uses_project_cwd_and_never_retries(self):
  import v31_topic_check as T,subprocess,os
  r=self.accepted();cfg,topics,out=self.inputs();p=T.plan(self.root,r['receipt_sha256'],cfg,topics,out);calls=[]
  def fake(args,**kw):
   calls.append((args,kw));out.mkdir();(out/'manifest.json').write_text('{"observed_at":"synthetic"}')
   return subprocess.CompletedProcess(args,0,'TEST ONLY','')
  with patch.dict(os.environ,{'TEST_ONLY_YOUTUBE_KEY':'SYNTHETIC'}),patch.object(T.subprocess,'run',side_effect=fake):
   result=T.run(self.root,r['receipt_sha256'],p['plan_sha256'])
   with self.assertRaises((ValueError,OSError)):T.run(self.root,r['receipt_sha256'],p['plan_sha256'])
  self.assertEqual(result['status'],'COMPLETE');self.assertEqual(len(calls),1);self.assertEqual(calls[0][1]['cwd'],str(self.root));self.assertIn('--topic-check',calls[0][0])
 def test_failed_run_keeps_attempt_and_blocks_retry(self):
  import v31_topic_check as T,subprocess,os
  r=self.accepted();cfg,topics,out=self.inputs();p=T.plan(self.root,r['receipt_sha256'],cfg,topics,out);calls=[]
  def fake(args,**kw):calls.append(1);return subprocess.CompletedProcess(args,1,'','SYNTHETIC quota error')
  with patch.dict(os.environ,{'TEST_ONLY_YOUTUBE_KEY':'SYNTHETIC'}),patch.object(T.subprocess,'run',side_effect=fake):
   with self.assertRaisesRegex(ValueError,'SYNTHETIC quota error'):T.run(self.root,r['receipt_sha256'],p['plan_sha256'])
   with self.assertRaisesRegex(ValueError,'already attempted'):T.run(self.root,r['receipt_sha256'],p['plan_sha256'])
  self.assertEqual(calls,[1])
 def test_plan_needs_immutable_planner_record(self):
  import v31_topic_check as T
  r=self.accepted();cfg,topics,out=self.inputs();p=T.plan(self.root,r['receipt_sha256'],cfg,topics,out)
  recorded=self.root/'FRONT/v31-topic-check-plans'/p['plan_sha256']/'plan.json';recorded.write_bytes(recorded.read_bytes()+b' ')
  with self.assertRaisesRegex(ValueError,'not recorded'):T.require_plan(self.root,r['receipt_sha256'],p['plan_sha256'])
 def test_keyword_candidate_requires_recorded_primary_subject_review(self):
  sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src'))
  from yt_outlier import topic_check as TC
  from datetime import datetime,timezone
  class Fake:
   def search(self,**kw):return {'items':[{'id':{'videoId':'synthetic01'}},{'id':{'videoId':'synthetic02'}}]} if kw['order']=='viewCount' else {'items':[]}
   def videos(self,ids):return {'items':[{'id':i,'snippet':{'title':title,'description':description,'channelId':i,'channelTitle':i,'publishedAt':'2025-01-01T00:00:00Z','defaultAudioLanguage':'en'},'statistics':{'viewCount':'300000'},'contentDetails':{'duration':'PT12M'}} for i,title,description in [('synthetic01','Current housing crisis','Current housing today compared with 2008 crisis.'),('synthetic02','2008 housing crisis','A history of the 2008 mortgage crash.')]]}
   def channels(self,ids):return {'items':[{'id':i,'statistics':{'subscriberCount':'5000'}} for i in ids]}
  topic={'topic':'2008 crisis','query':'2008 housing','match':'2008;housing|mortgage','exclude':'','_match':TC.compile_groups('2008;housing|mortgage'),'_exclude':[]}
  r=TC.run(Fake(),{'search':{'region_code':'US','relevance_language':'en'}},[topic],now=datetime(2026,1,1,tzinfo=timezone.utc))
  self.assertEqual(r['summary'][0]['verdict'],'INSUFFICIENT');self.assertEqual(r['summary'][0]['alltime_on_topic'],0)
  candidates=[x for x in r['videos'] if x.get('candidate')]
  decisions=[{'topic':x['topic'],'video_id':x['video_id'],'metadata_sha256':TC.review_metadata_sha(x),'on_topic':x['video_id']=='synthetic02','reason':'Historical 2008 crash' if x['video_id']=='synthetic02' else 'Current market only, 2008 is a comparison'} for x in candidates]
  final=TC.finalize_reviews(r,decisions);self.assertEqual(final['summary'][0]['alltime_on_topic'],1)
  self.assertFalse(next(x for x in final['videos'] if x['video_id']=='synthetic01')['eligible'])
  with self.assertRaises(ValueError):TC.finalize_reviews(r,decisions[:-1])
  decisions[0]['metadata_sha256']='0'*64
  with self.assertRaises(ValueError):TC.finalize_reviews(r,decisions)
if __name__=='__main__':unittest.main()
